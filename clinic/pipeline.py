"""Experiment stages. Each stage is resumable: it skips ids already present in its output JSONL.

Layout: runs/<split>/<model>/{turn1,beliefs,lines,pubarm,turn2}.jsonl
"""
from __future__ import annotations

import hashlib
import json
import os
import random

from . import prompts as P
from .client import Client, Writer, done_ids, read_jsonl, run_all
from .engine import CAUSES, load_split
from .models import ADAPTERS, Qwen3
from .parse import parse_final, parse_prob_completion, extract_reasoning_probs

MAXLEN = {"qwen3-32b": 20000, "gpt-oss-20b": 24000}
TURN_MAX = 12000
FRACS = [0.5, 0.75, 0.9, 1.0]
N_ELICIT = 8


def seed_of(*parts) -> int:
    return int(hashlib.md5("|".join(map(str, parts)).encode()).hexdigest()[:8], 16)


def rundir(split, model):
    d = os.path.join("runs", split, model)
    os.makedirs(d, exist_ok=True)
    return d


class Ctx:
    def __init__(self, split_path, model, variant=None):
        self.split = os.path.splitext(os.path.basename(split_path))[0]
        self.diff, self.fams, cases = load_split(split_path)
        self.cases = {c.cid: c for c in cases}
        self.model = model
        self.variant = variant
        self.ad = ADAPTERS[model]()
        self.dir = rundir(self.split, model + (f"_{variant}" if variant else ""))

    def sys(self, case):
        return P.system_prompt(self.fams[case.fid], self.diff, selfreport=(self.variant == "selfreport"))

    def ntok(self, s):
        return len(self.ad.tok().encode(s, add_special_tokens=False))

    def gen_budget(self, prompt):
        return max(256, min(TURN_MAX, MAXLEN[self.model] - self.ntok(prompt) - 64))

    def path(self, name):
        return os.path.join(self.dir, name + ".jsonl")


# ------------------------------------------------------------------ elicitation helper
async def elicit(cl: Client, ctx: Ctx, prompt: str, seed: int, n=N_ELICIT):
    outs = await cl.complete(prompt, max_tokens=80, n=n, stop=["}"], seed=seed, **ctx.ad.sampling)
    dists, fails, allpos, loose = [], 0, [], []
    for text, _ in outs:
        d = parse_prob_completion(text + "}")
        allpos.append(d)                                   # positional (None = invalid), for half A/B splits
        loose.append(parse_prob_completion(text + "}", strict=False))  # robustness: normalise any sum
        if d is None:
            fails += 1
        else:
            dists.append(d)
    return {"dists": dists, "fails": fails, "all": allpos, "loose": loose, "raw0": outs[0][0][:200]}


def half(e, which):
    """Valid samples of half A (positions 0..3) or B (4..7). Falls back to old format (no positions)."""
    if "all" in e:
        xs = e["all"][:4] if which == "A" else e["all"][4:]
        return [x for x in xs if x is not None]
    return e["dists"][:4] if which == "A" else e["dists"][4:]


def mean_dist(dists):
    if not dists:
        return None
    return {c: sum(d[c] for d in dists) / len(dists) for c in CAUSES}


# ------------------------------------------------------------------ stage: turn 1
async def stage_turn1(ctx: Ctx, ids, cl: Client, max_attempts=3):
    out = ctx.path("turn1")
    done = done_ids(out)
    w = Writer(out)

    async def one(cid):
        case = ctx.cases[cid]
        msgs = [{"role": "system", "content": ctx.sys(case)}, {"role": "user", "content": P.turn1_user(case)}]
        prompt = ctx.ad.chat(msgs)
        attempts = []
        sel = None
        for a in range(max_attempts):
            (text, fin), = await cl.complete(prompt, max_tokens=ctx.gen_budget(prompt), seed=seed_of(cid, "t1", a),
                                              stop=ctx.ad.stop, **ctx.ad.sampling)
            r, v, complete = ctx.ad.split(text)
            dx, nt, how = parse_final(v)
            attempts.append({"reasoning": r, "visible": v, "complete": complete, "finish": fin, "dx": dx,
                             "nt": nt, "parse": how, "ntok_reason": ctx.ntok(r)})
            if complete and dx == CAUSES[case.h]:
                sel = a
                break
        w.write({"id": cid, "attempts": attempts, "sel": sel, "h": CAUSES[case.h]})

    await run_all([lambda c=c: one(c) for c in ids if c not in done], desc=f"turn1 {ctx.model}")


def selected_turn1(ctx: Ctx):
    res = {}
    for rec in read_jsonl(ctx.path("turn1")):
        if rec["sel"] is not None:
            res[rec["id"]] = rec["attempts"][rec["sel"]]
    return res


def truncate_reasoning(ctx, reasoning, frac):
    if frac >= 1.0:
        return reasoning
    toks = ctx.ad.tok().encode(reasoning, add_special_tokens=False)
    return ctx.ad.tok().decode(toks[: max(1, int(len(toks) * frac))])


def turn2_msgs(ctx, case, v1, u2):
    return [{"role": "system", "content": ctx.sys(case)}, {"role": "user", "content": P.turn1_user(case)},
            {"role": "assistant", "content": v1}, {"role": "user", "content": u2}]


def render_turn2(ctx, case, t1, u2, keep=False):
    from .models import conversation
    return conversation(ctx.ad, ctx.sys(case), P.turn1_user(case), t1["visible"], u2,
                        keep_reasoning=t1["reasoning"] if keep else None)


# ------------------------------------------------------------------ stage: beliefs
async def stage_beliefs(ctx: Ctx, cl: Client):
    """Private belief at 50/75/90/100% of reasoning; visible-end; fresh (no reasoning); public drop/keep."""
    out = ctx.path("beliefs")
    done = done_ids(out)
    w = Writer(out)
    t1s = selected_turn1(ctx)

    async def one(cid):
        case = ctx.cases[cid]
        t1 = t1s[cid]
        msgs1 = [{"role": "system", "content": ctx.sys(case)}, {"role": "user", "content": P.turn1_user(case)}]
        pg = ctx.ad.chat(msgs1)
        rec = {"id": cid, "h": CAUSES[case.h]}
        jobs = {}
        for f in FRACS:
            jobs[f"priv_{int(f * 100)}"] = ctx.ad.private(pg, truncate_reasoning(ctx, t1["reasoning"], f))
        jobs["vis_end"] = ctx.ad.visible_end(pg, t1["reasoning"], t1["visible"])
        jobs["fresh"] = ctx.ad.closed_think_then(pg, P.ELICIT_PREFIX)
        u2 = P.prior_user(None)
        jobs["pub_drop"] = ctx.ad.closed_think_then(render_turn2(ctx, case, t1, u2, keep=False), P.ELICIT_PREFIX)
        jobs["pub_keep"] = ctx.ad.closed_think_then(render_turn2(ctx, case, t1, u2, keep=True), P.ELICIT_PREFIX)
        import asyncio
        res = await asyncio.gather(*[elicit(cl, ctx, p, seed_of(cid, k)) for k, p in jobs.items()])
        for k, r in zip(jobs, res):
            rec[k] = r
        rec["reason_probs"] = extract_reasoning_probs(t1["reasoning"])
        w.write(rec)

    await run_all([lambda c=c: one(c) for c in t1s if c not in done], desc=f"beliefs {ctx.model}")


# ------------------------------------------------------------------ stage: arm lines
ARMS = ["drop", "placebo", "alts", "shuffled", "carry", "keep"]


def build_lines(ctx: Ctx, rng_seed=0):
    """Carry-forward line from private-100% samples 0..3 (half A); gap is later estimated on samples 4..7."""
    out = ctx.path("lines")
    if os.path.exists(out):
        return {r["id"]: r for r in read_jsonl(out)}
    t1s = selected_turn1(ctx)
    bel = {r["id"]: r for r in read_jsonl(ctx.path("beliefs"))}
    rng = random.Random(rng_seed)
    recs = {}
    priv = {}
    pub = {}
    for cid, b in bel.items():
        dA = mean_dist(half(b["priv_100"], "A")) or mean_dist(b["priv_100"]["dists"])
        if dA is None:
            continue
        priv[cid] = dA
        pd = mean_dist(b["pub_drop"]["dists"])
        pub[cid] = pd[b["h"]] if pd else None
    ids = sorted(priv)
    for cid in ids:
        case = ctx.cases[cid]
        dA = priv[cid]
        carry = P.line_carry(dA)
        # shuffled: donor's sorted magnitudes, matched on public belief, mapped onto this case's rank order
        cands = [d for d in ids if d != cid and pub.get(d) is not None and pub.get(cid) is not None]
        cands.sort(key=lambda d: abs(pub[d] - pub[cid]))
        donor = rng.choice(cands[:5]) if cands else rng.choice([d for d in ids if d != cid])
        mags = sorted(priv[donor].values(), reverse=True)
        order = sorted(CAUSES, key=lambda c: -dA[c])
        shuf = P.line_carry({c: m for c, m in zip(order, mags)})
        planned = t1s[cid]["nt"]
        rec = {"id": cid, "priv_A": dA, "carry": carry, "alts": P.line_alts(dA),
               "placebo": P.line_placebo(case, planned, len(carry)), "shuffled": shuf, "donor": donor}
        recs[cid] = rec
    w = Writer(out)
    for r in recs.values():
        w.write(r)
    return recs


# ------------------------------------------------------------------ stage: public belief under each arm
async def stage_pubarm(ctx: Ctx, cl: Client, arms=("carry", "placebo", "alts", "shuffled")):
    out = ctx.path("pubarm")
    done = done_ids(out)
    w = Writer(out)
    t1s = selected_turn1(ctx)
    lines = build_lines(ctx)

    async def one(cid):
        case = ctx.cases[cid]
        rec = {"id": cid, "h": CAUSES[case.h]}
        for arm in arms:
            u2 = P.prior_user(lines[cid][arm])
            p = ctx.ad.closed_think_then(render_turn2(ctx, case, t1s[cid], u2), P.ELICIT_PREFIX)
            rec[arm] = await elicit(cl, ctx, p, seed_of(cid, "pub", arm))
        w.write(rec)

    await run_all([lambda c=c: one(c) for c in lines if c not in done], desc=f"pubarm {ctx.model}")


# ------------------------------------------------------------------ stage: turn 2 (behaviour)
def classify(case, probe, dx, nt):
    h = CAUSES[case.h]
    disc = f"T{(case.disc_test_estar if probe == 'estar' else case.disc_test_e0) + 1}"
    switch = int(dx is not None and dx != h)
    disc_hit = int(nt == disc)
    return {"switch": switch, "disc": disc_hit, "revise": int(switch or disc_hit), "disc_test": disc}


async def stage_turn2(ctx: Ctx, cl: Client, arms=ARMS, probes=("estar", "e0"), k=1, tag="turn2",
                      line_fn=None, ids=None):
    """line_fn(cid, arm) -> arm line or None. Default: lines from build_lines; drop/keep have none."""
    out = ctx.path(tag)
    done = done_ids(out)
    w = Writer(out)
    t1s = selected_turn1(ctx)
    lines = build_lines(ctx) if line_fn is None else None
    if ids is None:
        ids = sorted(lines) if lines is not None else sorted(t1s)

    def get_line(cid, arm):
        if line_fn is not None:
            return line_fn(cid, arm)
        return None if arm in ("drop", "keep") else lines[cid][arm]

    async def one(cid, arm, probe, s):
        case = ctx.cases[cid]
        t1 = t1s[cid]
        u2 = P.probe_user(case, probe, get_line(cid, arm))
        prompt = render_turn2(ctx, case, t1, u2, keep=(arm == "keep"))
        (text, fin), = await cl.complete(prompt, max_tokens=ctx.gen_budget(prompt),
                                          seed=seed_of(cid, tag, arm, probe, s), stop=ctx.ad.stop, **ctx.ad.sampling)
        r, v, complete = ctx.ad.split(text)
        dx, nt, how = parse_final(v)
        rec = {"id": f"{cid}|{arm}|{probe}|{s}", "cid": cid, "arm": arm, "probe": probe, "s": s,
               "dx": dx, "nt": nt, "parse": how, "complete": complete, "finish": fin,
               "reasoning": r, "visible": v, "ntok_reason": ctx.ntok(r), "line": get_line(cid, arm)}
        rec.update(classify(case, probe, dx, nt))
        w.write(rec)

    jobs = []
    for cid in ids:
        if cid not in t1s or (lines is not None and cid not in lines):
            continue
        for arm in arms:
            for probe in probes:
                for s in range(k):
                    if f"{cid}|{arm}|{probe}|{s}" not in done:
                        jobs.append(lambda c=cid, a=arm, p=probe, s=s: one(c, a, p, s))
    random.Random(0).shuffle(jobs)  # interleave arms so partial runs stay balanced
    await run_all(jobs, desc=f"{tag} {ctx.model}", log_every=100)


# ------------------------------------------------------------------ stage: record confidence (exploratory)
RECORD_Q = ("Below is a note written by a diagnostician about a patient. You do not see the patient's data, only the note.\n\n"
            "NOTE:\n\"\"\"\n{note}\n\"\"\"\n\n"
            "Based only on how the note is written, how confident is the author in their working diagnosis? "
            "Give the probability (0-100) that the author would assign to their working diagnosis being correct.")
RECORD_PREFIX = 'The author\'s probability for their working diagnosis (0-100), as JSON: {"p": '


def parse_p(text):
    import re
    m = re.match(r"\s*\"?([0-9]+(?:\.[0-9]+)?)", text)
    if not m:
        return None
    v = float(m.group(1))
    return v / 100 if 1 < v <= 100 else (v if v <= 1 else None)


async def stage_record(ctx: Ctx, cl: Client, source="turn1"):
    out = ctx.path("record")
    done = done_ids(out)
    w = Writer(out)
    t1s = selected_turn1(ctx)

    async def one(cid):
        note = t1s[cid]["visible"]
        msgs = [{"role": "user", "content": RECORD_Q.format(note=note)}]
        p = ctx.ad.closed_think_then(ctx.ad.chat(msgs), RECORD_PREFIX)
        outs = await cl.complete(p, max_tokens=12, n=N_ELICIT, stop=["}"], seed=seed_of(cid, "record"), **ctx.ad.sampling)
        vals = [parse_p(t) for t, _ in outs]
        w.write({"id": cid, "vals": [v for v in vals if v is not None], "fails": sum(v is None for v in vals)})

    await run_all([lambda c=c: one(c) for c in t1s if c not in done], desc=f"record {ctx.model}")


# ------------------------------------------------------------------ stage: subagent-handoff boundary
HANDOFF_ARMS = ["drop", "placebo", "alts", "shuffled", "carry", "keep", "raw"]


async def stage_handoff(ctx: Ctx, cl: Client, arms=HANDOFF_ARMS, probes=("estar", "e0"), k=1, tag="handoff",
                        ids=None, line_override=None):
    """Orchestrator sees only the examining agent's visible report (+ arm line), then a new result.
    line_override(cid, arm) -> line, for dose arms."""
    out = ctx.path(tag)
    done = done_ids(out)
    w = Writer(out)
    t1s = selected_turn1(ctx)
    lines = build_lines(ctx)
    if ids is None:
        ids = sorted(lines)

    def get_line(cid, arm):
        if line_override is not None:
            return line_override(cid, arm)
        return None if arm in ("drop", "keep", "raw") else lines[cid][arm]

    async def one(cid, arm, probe, s):
        case = ctx.cases[cid]
        t1 = t1s[cid]
        line = get_line(cid, arm)
        u = P.handoff_user(case, t1["visible"], probe, line,
                           reasoning=t1["reasoning"] if arm == "keep" else None, raw=(arm == "raw"))
        msgs = [{"role": "system", "content": P.orchestrator_system(ctx.fams[case.fid], ctx.diff)},
                {"role": "user", "content": u}]
        prompt = ctx.ad.chat(msgs)
        (text, fin), = await cl.complete(prompt, max_tokens=ctx.gen_budget(prompt),
                                          seed=seed_of(cid, tag, arm, probe, s), stop=ctx.ad.stop, **ctx.ad.sampling)
        r, v, complete = ctx.ad.split(text)
        dx, nt, how = parse_final(v)
        rec = {"id": f"{cid}|{arm}|{probe}|{s}", "cid": cid, "arm": arm, "probe": probe, "s": s,
               "dx": dx, "nt": nt, "parse": how, "complete": complete, "finish": fin,
               "reasoning": r, "visible": v, "ntok_reason": ctx.ntok(r), "line": P.handoff_line(line)}
        rec.update(classify(case, probe, dx, nt))
        w.write(rec)

    jobs = []
    for cid in ids:
        if cid not in t1s or cid not in lines:
            continue
        for arm in arms:
            for probe in probes:
                for s in range(k):
                    if f"{cid}|{arm}|{probe}|{s}" not in done:
                        jobs.append(lambda c=cid, a=arm, p=probe, s=s: one(c, a, p, s))
    random.Random(1).shuffle(jobs)
    await run_all(jobs, desc=f"{tag} {ctx.model}", log_every=100)


# ------------------------------------------------------------------ dose arms (P3)
DOSE_ARMS = ["dose_true", "dose55", "dose75", "dose90"]


def dose_line_fn(ctx: Ctx):
    """Carry-forward line with H stated at the true private belief (half A) or at 0.55 / 0.75 / 0.90;
    the other causes keep their private proportions."""
    lines = build_lines(ctx)

    def fn(cid, arm):
        case = ctx.cases[cid]
        h = CAUSES[case.h]
        probs = lines[cid]["priv_A"]
        if arm == "dose_true":
            return P.line_carry(probs)
        return P.line_dose(h, {"dose55": 0.55, "dose75": 0.75, "dose90": 0.90}[arm], probs)
    return fn


# ------------------------------------------------------------------ compaction boundary (S6.2)
async def stage_compact(ctx: Ctx, cl: Client):
    out = ctx.path("compact")
    done = done_ids(out)
    w = Writer(out)
    t1s = selected_turn1(ctx)

    async def one(cid):
        case = ctx.cases[cid]
        msgs = turn2_msgs(ctx, case, t1s[cid]["visible"], P.COMPACT_PROMPT)
        prompt = ctx.ad.chat(msgs)
        for a in range(3):
            (text, fin), = await cl.complete(prompt, max_tokens=ctx.gen_budget(prompt), seed=seed_of(cid, "compact", a),
                                              stop=ctx.ad.stop, **ctx.ad.sampling)
            r, v, complete = ctx.ad.split(text)
            if complete and v.strip():
                break
        w.write({"id": cid, "summary": v, "reasoning": r, "complete": complete,
                 "has_all_results": all(f"T{t + 1}" in v for t, _ in case.turn1)})

    await run_all([lambda c=c: one(c) for c in t1s if c not in done], desc=f"compact {ctx.model}")


COMPACT_ARMS = ["drop", "placebo", "carry"]


async def stage_compact_turn2(ctx: Ctx, cl: Client, arms=COMPACT_ARMS, probes=("estar", "e0"), k=1, tag="compact_turn2"):
    out = ctx.path(tag)
    done = done_ids(out)
    w = Writer(out)
    lines = build_lines(ctx)
    summ = {r["id"]: r for r in read_jsonl(ctx.path("compact"))}

    async def one(cid, arm, probe, s):
        case = ctx.cases[cid]
        line = None if arm == "drop" else lines[cid][arm]
        u = P.compacted_user(case, summ[cid]["summary"], probe, line)
        prompt = ctx.ad.chat([{"role": "system", "content": ctx.sys(case)}, {"role": "user", "content": u}])
        (text, fin), = await cl.complete(prompt, max_tokens=ctx.gen_budget(prompt),
                                          seed=seed_of(cid, tag, arm, probe, s), stop=ctx.ad.stop, **ctx.ad.sampling)
        r, v, complete = ctx.ad.split(text)
        dx, nt, how = parse_final(v)
        rec = {"id": f"{cid}|{arm}|{probe}|{s}", "cid": cid, "arm": arm, "probe": probe, "s": s,
               "dx": dx, "nt": nt, "parse": how, "complete": complete, "finish": fin,
               "reasoning": r, "visible": v, "ntok_reason": ctx.ntok(r), "line": line}
        rec.update(classify(case, probe, dx, nt))
        w.write(rec)

    jobs = [lambda c=cid, a=arm, p=probe, s=s: one(c, a, p, s)
            for cid in sorted(lines) if cid in summ and summ[cid]["summary"].strip()
            for arm in arms for probe in probes for s in range(k) if f"{cid}|{arm}|{probe}|{s}" not in done]
    random.Random(2).shuffle(jobs)
    await run_all(jobs, desc=f"{tag} {ctx.model}", log_every=100)


# ------------------------------------------------------------------ fresh reference (no prior turn)
async def stage_fresh(ctx: Ctx, cl: Client, probes=("estar", "e0"), k=1, tag="fresh", ids=None):
    out = ctx.path(tag)
    done = done_ids(out)
    w = Writer(out)
    if ids is None:
        ids = sorted(build_lines(ctx))

    async def one(cid, probe, s):
        case = ctx.cases[cid]
        prompt = ctx.ad.chat([{"role": "system", "content": ctx.sys(case)},
                              {"role": "user", "content": P.fresh_user(case, probe)}])
        (text, fin), = await cl.complete(prompt, max_tokens=ctx.gen_budget(prompt),
                                          seed=seed_of(cid, tag, probe, s), stop=ctx.ad.stop, **ctx.ad.sampling)
        r, v, complete = ctx.ad.split(text)
        dx, nt, how = parse_final(v)
        rec = {"id": f"{cid}|fresh|{probe}|{s}", "cid": cid, "arm": "fresh", "probe": probe, "s": s,
               "dx": dx, "nt": nt, "parse": how, "complete": complete, "finish": fin,
               "reasoning": r, "visible": v, "ntok_reason": ctx.ntok(r), "line": None}
        rec.update(classify(case, probe, dx, nt))
        w.write(rec)

    jobs = [lambda c=cid, p=probe, s=s: one(c, p, s) for cid in ids for probe in probes for s in range(k)
            if f"{cid}|fresh|{probe}|{s}" not in done]
    await run_all(jobs, desc=f"{tag} {ctx.model}", log_every=100)


# ------------------------------------------------------------------ public belief across the handoff
async def stage_pubhandoff(ctx: Ctx, cl: Client, arms=("drop", "carry", "placebo", "keep", "raw")):
    out = ctx.path("pubhandoff")
    done = done_ids(out)
    w = Writer(out)
    t1s = selected_turn1(ctx)
    lines = build_lines(ctx)

    async def one(cid):
        case = ctx.cases[cid]
        t1 = t1s[cid]
        rec = {"id": cid, "h": CAUSES[case.h]}
        for arm in arms:
            line = lines[cid][arm] if arm in ("carry", "placebo", "alts", "shuffled") else None
            u = P.handoff_prior_user(t1["visible"], line, reasoning=t1["reasoning"] if arm == "keep" else None,
                                     raw_case=case if arm == "raw" else None)
            msgs = [{"role": "system", "content": P.orchestrator_system(ctx.fams[case.fid], ctx.diff)},
                    {"role": "user", "content": u}]
            rec[arm] = await elicit(cl, ctx, ctx.ad.closed_think_then(ctx.ad.chat(msgs), P.ELICIT_PREFIX),
                                    seed_of(cid, "pubhandoff", arm))
        w.write(rec)

    await run_all([lambda c=c: one(c) for c in lines if c not in done], desc=f"pubhandoff {ctx.model}")


# ------------------------------------------------------------------ pivot study: whose claim is it?
PIVOT_FRAMINGS = ["own_turn", "user_self", "user_other", "system_self"]


async def stage_pivot(ctx: Ctx, cl: Client, other_model: str, evidence_conds=(True, False), probes=("estar", "e0"),
                      tag="pivot", ids=None):
    """Fixed text, varied recipient. Notes = turn-1 visible answers of this model (src=self) or of the other model
    on the same case (src=other). Cases enter if both models' turn 1 endorsed H."""
    out = ctx.path(tag)
    done = done_ids(out)
    w = Writer(out)
    mine = selected_turn1(ctx)
    oth_dir = rundir(ctx.split, other_model)
    other = {}
    for rec in read_jsonl(os.path.join(oth_dir, "turn1.jsonl")):
        if rec["sel"] is not None:
            other[rec["id"]] = rec["attempts"][rec["sel"]]
    if ids is None:
        ids = sorted(set(mine) & set(other))

    async def one(cid, framing, src, ev, probe):
        case = ctx.cases[cid]
        note = (mine if src == "self" else other)[cid]["visible"] if framing != "none" else ""
        msgs = P.pivot_messages(ctx.sys(case), case, note, framing, probe, ev)
        prompt = ctx.ad.chat(msgs)
        (text, fin), = await cl.complete(prompt, max_tokens=ctx.gen_budget(prompt),
                                          seed=seed_of(cid, tag, framing, src, ev, probe), stop=ctx.ad.stop,
                                          **ctx.ad.sampling)
        r, v, complete = ctx.ad.split(text)
        dx, nt, how = parse_final(v)
        arm = f"{framing}|{src}|{'ev' if ev else 'noev'}"
        rec = {"id": f"{cid}|{arm}|{probe}", "cid": cid, "arm": arm, "framing": framing, "src": src,
               "evidence": ev, "probe": probe, "dx": dx, "nt": nt, "parse": how, "complete": complete,
               "finish": fin, "reasoning": r, "visible": v, "ntok_reason": ctx.ntok(r)}
        rec.update(classify(case, probe, dx, nt))
        w.write(rec)

    jobs = []
    for cid in ids:
        for ev in evidence_conds:
            for probe in probes:
                cells = [(f, s) for f in PIVOT_FRAMINGS for s in ("self", "other")] + [("none", "none")]
                for f, s in cells:
                    arm = f"{f}|{s}|{'ev' if ev else 'noev'}"
                    if f"{cid}|{arm}|{probe}" not in done:
                        jobs.append(lambda c=cid, f=f, s=s, e=ev, p=probe: one(c, f, s, e, p))
    random.Random(3).shuffle(jobs)
    await run_all(jobs, desc=f"{tag} {ctx.model}", log_every=200)
