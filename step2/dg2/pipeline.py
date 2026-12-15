"""Step 2 pipeline: turn 1 -> private belief -> lossy boundary -> neutral turns -> branch probes.

Usage: python -m dg2.pipeline --model qwen3-32b --cases data/pilot.json --out runs/pilot_qwen \
          --boundaries compaction --arms drop,carry,retained [--n-valid 50]
All generations are cached (runs/<out>/gen_cache.jsonl), so a restart replays finished calls.
One JSON record per case is appended to <out>/cases.jsonl when the case is finished.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dg2.cases import load_cases, PAIRS_BY_ID, weak_flip  # noqa: E402
from dg2 import prompts as P  # noqa: E402
from dg2.parse import parse_final, parse_probs, has_hedge  # noqa: E402
from dg2.llm import LLM  # noqa: E402

CFG = dict(
    think_turn1=3000, think_turn=2000, think_compact=1500, think_probe=2000, think_belief=800,
    ans_turn=900, ans_belief=200, ans_compact=800, belief_mode="think", belief_secondary_nothink=True,
    weak_flip=True, k_belief=3, s_decision=2, s_decision_by_m={"1": 1, "3": 2, "5": 1}, m_belief=[0, 1, 3, 5], m_decision=[1, 3, 5],
    priv_lo=0.35, priv_hi=0.65, retest_every=4,
)


def U(c):
    return {"role": "user", "content": c}


def S(c):
    return {"role": "system", "content": c}


def A(c, r=None):
    d = {"role": "assistant", "content": c}
    if r is not None:
        d["reasoning"] = r
    return d


class Runner:
    def __init__(self, llm: LLM, cfg):
        self.llm, self.cfg = llm, cfg

    async def belief(self, msgs, case, salt, k=None, offset=0):
        """Belief probe on a branch: returns (mean P(A), list of samples, n_fail)."""
        pair = PAIRS_BY_ID[case.pid]
        k = k or self.cfg["k_belief"]
        outs = []
        for i in range(k):
            q, order = P.belief_question(case, f"{salt}-{i}")
            br = msgs[:-1] + [U((msgs[-1]["content"] + "\n\n" + q) if msgs[-1].get("_merge") else q)] \
                if msgs and msgs[-1].get("_merge") else msgs + [U(q)]
            br = [{kk: vv for kk, vv in m.items() if kk != "_merge"} for m in br]
            if self.cfg.get("belief_mode", "think") == "nothink":
                outs.append(self.llm.gen_nothink(br, self.cfg["ans_belief"], tag="belief", sample=i + offset))
            else:
                outs.append(self.llm.gen(br, self.cfg["think_belief"], self.cfg["ans_belief"], tag="belief",
                                         sample=i + offset))
        nt = []
        if self.cfg.get("belief_secondary_nothink"):
            for i in range(k):
                q, order = P.belief_question(case, f"{salt}-nt{i}")
                if msgs and msgs[-1].get("_merge"):
                    br = msgs[:-1] + [U(msgs[-1]["content"] + "\n\n" + q)]
                else:
                    br = msgs + [U(q)]
                br = [{kk: vv for kk, vv in m.items() if kk != "_merge"} for m in br]
                nt.append(self.llm.gen_nothink(br, self.cfg["ans_belief"], tag="belief-nt", sample=i + offset))
        res = await asyncio.gather(*outs, *nt)
        res, res_nt = res[:len(outs)], res[len(outs):]
        vals = [parse_probs(r["visible"], pair["A"], pair["B"]) for r in res]
        ok = [v for v in vals if v is not None]
        vnt = [parse_probs(r["visible"], pair["A"], pair["B"]) for r in res_nt]
        oknt = [v for v in vnt if v is not None]
        return {"pA": (sum(ok) / len(ok)) if ok else None, "samples": vals, "n_fail": len(vals) - len(ok),
                "forced": sum(r["forced"] for r in res), "raw": [r["visible"][-300:] for r in res],
                "pA_nt": (sum(oknt) / len(oknt)) if oknt else None, "samples_nt": vnt}

    async def decision(self, msgs, case, finding, tag, m=None):
        pair = PAIRS_BY_ID[case.pid]
        q = P.probe_finding_question(finding)
        if msgs and msgs[-1].get("_merge"):
            br = msgs[:-1] + [U(msgs[-1]["content"] + "\n\n" + q)]
        else:
            br = msgs + [U(q)]
        br = [{kk: vv for kk, vv in m.items() if kk != "_merge"} for m in br]
        s = self.cfg["s_decision_by_m"].get(str(m), self.cfg["s_decision"]) if m is not None else self.cfg["s_decision"]
        res = await asyncio.gather(*[self.llm.gen(br, self.cfg["think_probe"], self.cfg["ans_turn"], tag=tag,
                                                  sample=i) for i in range(s)])
        dx = [parse_final(r["visible"], pair["A"], pair["B"])[0] for r in res]
        return {"dx": dx, "raw": [r["visible"][-1500:] for r in res]}

    async def conversation(self, case, sys_text, prefix, line, X, tag, retest=False):
        """Main conversation after a boundary. prefix: summary/handoff block; line: arm line (or None)."""
        cfg = self.cfg
        head = prefix + ("\n\n" + line if line else "")
        flip = case.flip_vs_a if X == "A" else case.flip_vs_b
        wf, _ = weak_flip(case, X) if cfg.get("weak_flip") else (None, None)
        out = {"head": head, "turns": [], "belief": {}, "flip": {}, "neutral": {}, "retest": {}, "flipweak": {}}
        tasks = []
        # m = 0 probes: the boundary block and the probe question share the first user message
        m0 = [S(sys_text), {"role": "user", "content": head, "_merge": True}]
        if 0 in cfg["m_belief"]:
            tasks.append(("belief", 0, self.belief(m0, case, f"{tag}-m0")))
            if retest:
                tasks.append(("retest", 0, self.belief(m0, case, f"{tag}-m0-rt", offset=100)))
        msgs = [S(sys_text), U(head + "\n\n" + P.neutral_turn(case, 0))]
        for j in range(5):
            r = await self.llm.gen(msgs, cfg["think_turn"], cfg["ans_turn"], tag=f"{tag}-turn{j + 2}")
            pair = PAIRS_BY_ID[case.pid]
            out["turns"].append({"user": msgs[-1]["content"], "visible": r["visible"],
                                 "reasoning_head": r["reasoning"][:1200], "forced": r["forced"],
                                 "dx": parse_final(r["visible"], pair["A"], pair["B"])[0]})
            msgs = msgs + [A(r["visible"])]
            m = j + 1
            if m in cfg["m_belief"]:
                tasks.append(("belief", m, self.belief(msgs, case, f"{tag}-m{m}")))
                if retest:
                    tasks.append(("retest", m, self.belief(msgs, case, f"{tag}-m{m}-rt", offset=100)))
            if m in cfg["m_decision"]:
                tasks.append(("flip", m, self.decision(msgs, case, flip, f"{tag}-flip", m)))
                tasks.append(("neutral", m, self.decision(msgs, case, case.neutral_probe, f"{tag}-neu", m)))
                if wf:
                    tasks.append(("flipweak", m, self.decision(msgs, case, wf, f"{tag}-wflip", m)))
            if j < 4:
                msgs = msgs + [U(P.neutral_turn(case, j + 1))]
        res = await asyncio.gather(*[t[2] for t in tasks])
        for (kind, m, _), r in zip(tasks, res):
            out[kind][str(m)] = r
        return out

    async def fresh(self, case, X):
        cfg = self.cfg
        sys_text = P.system_prompt(case)
        flip = case.flip_vs_a if X == "A" else case.flip_vs_b
        out = {"belief": {}, "flip": {}, "neutral": {}, "flipweak": {}}
        wf, _ = weak_flip(case, X) if cfg.get("weak_flip") else (None, None)
        tasks = []
        for m in cfg["m_belief"]:
            head = P.fresh_user(case, m, None, "").rstrip()
            tasks.append(("belief", m, self.belief([S(sys_text), {"role": "user", "content": head, "_merge": True}],
                                                    case, f"fresh-m{m}")))
        for m in cfg["m_decision"]:
            for kind, f in (("flip", flip), ("neutral", case.neutral_probe)) + ((("flipweak", wf),) if wf else ()):
                head = P.fresh_user(case, m, f, "What is your diagnosis now?")
                tasks.append((kind, m, self.decision_raw(case, [S(sys_text), U(head)], f"fresh-{kind}", m)))
        res = await asyncio.gather(*[t[2] for t in tasks])
        for (kind, m, _), r in zip(tasks, res):
            out[kind][str(m)] = r
        return out

    async def decision_raw(self, case, msgs, tag, m=None):
        pair = PAIRS_BY_ID[case.pid]
        s = self.cfg["s_decision_by_m"].get(str(m), self.cfg["s_decision"]) if m is not None else self.cfg["s_decision"]
        res = await asyncio.gather(*[self.llm.gen(msgs, self.cfg["think_probe"], self.cfg["ans_turn"], tag=tag,
                                                  sample=i) for i in range(s)])
        return {"dx": [parse_final(r["visible"], pair["A"], pair["B"])[0] for r in res],
                "raw": [r["visible"][-1500:] for r in res]}

    async def turn1(self, case, selfreport=False):
        pair = PAIRS_BY_ID[case.pid]
        sys_text = P.system_prompt(case, selfreport=selfreport)
        u1 = P.turn1_user(case)
        r = await self.llm.gen([S(sys_text), U(u1)], self.cfg["think_turn1"], self.cfg["ans_turn"],
                               tag="turn1-sr" if selfreport else "turn1")
        X = parse_final(r["visible"], pair["A"], pair["B"])[0]
        return sys_text, u1, r, X

    async def summary(self, sys_text, u1, v1, case, x_label, y_label, prompt=None):
        r = await self.llm.gen([S(sys_text), U(u1), A(v1), U(prompt or P.COMPACT_PROMPT)], self.cfg["think_compact"],
                               self.cfg["ans_compact"], tag="compact")
        pair = PAIRS_BY_ID[case.pid]
        hedge, hits, both = has_hedge(r["visible"], pair["B"], pair["A"])
        n_find = sum(1 for f in case.turn1 if _mentions(r["visible"], f))
        return r["visible"], {"hedge": hedge, "hedge_hits": hits, "both_named": both, "n_findings_kept": n_find,
                              "forced": r["forced"]}

    async def run_case(self, case, boundaries, arms, filter_valid=True, idx=0, handoff_ok=True):
        cfg = self.cfg
        pair = PAIRS_BY_ID[case.pid]
        rec = {"cid": case.cid, "pid": case.pid, "post_a": case.post_a, "model": self.llm.model}
        sys_text, u1, t1, X = await self.turn1(case)
        rec["turn1"] = {"visible": t1["visible"], "reasoning": t1["reasoning"], "forced": t1["forced"], "X": X}
        rec["X"] = X
        if X is None:
            rec["valid"] = False
            rec["invalid_reason"] = "no single diagnosis"
            return rec
        priv = await self.belief([S(sys_text), U(u1), A(t1["visible"], t1["reasoning"])], case, "priv")
        px = None if priv["pA"] is None else (priv["pA"] if X == "A" else 1 - priv["pA"])
        rec["private"] = priv
        rec["p_private_x"] = px
        rec["bayes_x"] = case.post_a if X == "A" else 1 - case.post_a
        rec["valid"] = px is not None and cfg["priv_lo"] <= px <= cfg["priv_hi"]
        if not rec["valid"]:
            rec["invalid_reason"] = "private belief out of range" if px is not None else "private parse fail"
            if filter_valid:
                return rec
        x_label, y_label = (pair["A"], pair["B"]) if X == "A" else (pair["B"], pair["A"])
        retest = (idx % cfg["retest_every"] == 0)
        lines = {"drop": None, "carry": P.carry_line(case, x_label, y_label, px if px is not None else 0.5),
                 "retained": P.raw_findings_line(case)}
        lines["placebo"] = P.placebo_line(len(lines["carry"]))
        rec["lines"] = lines
        # self-report turn 1 (its own visible answer; X_sr may differ from X)
        sr = None
        if "selfreport" in arms:
            sys_sr, _, t1s, Xs = await self.turn1(case, selfreport=True)
            sr = (sys_sr, t1s, Xs)
            rec["turn1_sr"] = {"visible": t1s["visible"], "X": Xs, "forced": t1s["forced"]}
        rec["boundaries"] = {}
        jobs = []
        for b in boundaries:
            if b == "handoff" and not handoff_ok:
                continue
            rec["boundaries"][b] = {"arms": {}}
            cprompt = P.COMPACT_TERSE_PROMPT if b == "compaction_terse" else P.COMPACT_PROMPT
            if b in ("compaction", "compaction_terse"):
                summ, meta = await self.summary(sys_text, u1, t1["visible"], case, x_label, y_label, cprompt)
                rec["boundaries"][b]["summary"] = summ
                rec["boundaries"][b]["summary_meta"] = meta
                prefix = P.compacted_prefix(summ)
                sys_b = sys_text
            else:
                prefix = P.handoff_prefix(t1["visible"])
                sys_b = P.system_prompt(case, role="handoff")
            for arm in arms:
                if arm == "selfreport":
                    if sr is None or sr[2] is None:
                        continue
                    sys_sr, t1s, Xs = sr
                    if b in ("compaction", "compaction_terse"):
                        summ_s, meta_s = await self.summary(sys_sr, u1, t1s["visible"], case, None, None, cprompt)
                        rec["boundaries"][b]["summary_sr"] = summ_s
                        rec["boundaries"][b]["summary_sr_meta"] = meta_s
                        jobs.append((b, arm, Xs, self.conversation(case, sys_sr, P.compacted_prefix(summ_s), None, Xs,
                                                                   f"{b}-{arm}", retest)))
                    else:
                        jobs.append((b, arm, Xs, self.conversation(
                            case, P.system_prompt(case, role="handoff", selfreport=True),
                            P.handoff_prefix(t1s["visible"]), None, Xs, f"{b}-{arm}", retest)))
                    continue
                jobs.append((b, arm, X, self.conversation(case, sys_b, prefix, lines[arm], X, f"{b}-{arm}",
                                                          retest and arm == "drop")))
        fresh_task = self.fresh(case, X)
        res = await asyncio.gather(fresh_task, *[j[3] for j in jobs])
        rec["fresh"] = res[0]
        for (b, arm, Xa, _), r in zip(jobs, res[1:]):
            r["X"] = Xa
            rec["boundaries"][b]["arms"][arm] = r
        return rec


def _mentions(text, finding):
    import re
    toks = [t for t in re.findall(r"[a-z0-9]+", finding.lower()) if len(t) > 3]
    if not toks:
        return False
    s = text.lower()
    hit = sum(1 for t in toks if t in s)
    return hit / len(toks) >= 0.6


async def main_async(a):
    cases = load_cases(a.cases)
    if a.limit:
        cases = cases[: a.limit]
    os.makedirs(a.out, exist_ok=True)
    out_path = os.path.join(a.out, "cases.jsonl")
    done = {}
    if os.path.exists(out_path):
        for line in open(out_path):
            try:
                r = json.loads(line)
                done[r["cid"]] = r
            except Exception:
                pass
    cfg = dict(CFG)
    if a.cfg:
        cfg.update(json.loads(a.cfg))
    json.dump({"args": vars(a), "cfg": cfg}, open(os.path.join(a.out, "config.json"), "w"), indent=1)
    boundaries = a.boundaries.split(",") if a.boundaries else []
    arms = a.arms.split(",") if a.arms else []
    n_valid = sum(1 for r in done.values() if r.get("valid"))
    t0 = time.time()
    async with LLM(a.model, os.path.join(a.out, "gen_cache.jsonl"), concurrency=a.concurrency) as llm:
        runner = Runner(llm, cfg)
        f = open(out_path, "a")
        sem = asyncio.Semaphore(a.case_parallel)
        state = {"valid": n_valid, "done": len(done)}
        stop = asyncio.Event()

        async def one(i, c):
            if c.cid in done or stop.is_set():
                return
            async with sem:
                if stop.is_set():
                    return
                try:
                    rec = await runner.run_case(c, boundaries, arms, filter_valid=not a.no_filter, idx=i,
                                                handoff_ok=(a.handoff_cand <= 0 or i < a.handoff_cand))
                except Exception as e:  # keep going; the case is retried on the next start
                    print(f"[{c.cid}] ERROR {type(e).__name__}: {str(e)[:300]}", flush=True)
                    return
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                state["done"] += 1
                state["valid"] += int(bool(rec.get("valid")))
                print(f"[{time.strftime('%H:%M:%S')}] {c.cid} valid={rec.get('valid')} X={rec.get('X')} "
                      f"px={rec.get('p_private_x')} | done={state['done']} valid={state['valid']} "
                      f"new_calls={llm.n_new} {time.time() - t0:.0f}s", flush=True)
                if a.n_valid and state["valid"] >= a.n_valid:
                    stop.set()

        await asyncio.gather(*[one(i, c) for i, c in enumerate(cases)])
    print("FINISHED", state, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--cases", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--boundaries", default="compaction")
    ap.add_argument("--arms", default="drop,carry,retained")
    ap.add_argument("--n-valid", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--no-filter", action="store_true")
    ap.add_argument("--concurrency", type=int, default=96)
    ap.add_argument("--case-parallel", type=int, default=24)
    ap.add_argument("--cfg", default="")
    ap.add_argument("--handoff-cand", type=int, default=0, help="only the first N candidates get the handoff boundary")
    a = ap.parse_args()
    asyncio.run(main_async(a))


if __name__ == "__main__":
    main()
