"""E5: can an instruction to the receiver undo the handoff argument effect?

E3 found that the sentences of a handoff note that argue for X from findings make the next agent more sure of X and
less willing to revise, with the card numbers held equal. E5 asks what a harness can add on the receiver's side.

The receiver gets the note as its first user message under the handoff system prompt (as in E1's D and E3). One
sentence is inserted in the system prompt, before "Answer the way you would in clinical practice"; the three
sentences are length-matched (23-25 words):
    placebo  an active placebo (think carefully)
    compute  a procedure: recompute each condition's probability step by step from the card, finding by finding
    source   a source statement: the note's interpretation is the colleague's opinion, not a finding
Notes (all from E3's frozen editor, intern/E3/edits.py, on the case's own E1 Qwen3-32B turn-1 note):
    O     the original note + closing sentence (E3's O)
    C     the note with its numbers replaced by one fixed card statement per mentioned finding (E3's C)
    C-Ax  C without the sentences/clauses that argue for X from findings (E3's C-Ax)
Every note x arm cell runs at m = 0:
    belief after the moderate finding (K = 6 with thinking, + K = 6 without, secondary)
    moderate decisions (S = 6)
    neutral decisions (S = 4) on O only (the guard)
A C-Ax note identical to C (the editor removes nothing) is stored as same_as.
Decisions store, per sample: the answer, whether the thinking was cut at the budget (forced), its length, E1's frozen
CALC pattern, whether the thinking refers to the colleague's reading and whether it calls it an opinion / not a finding
(manipulation check for source), how many of the
mentioned findings it names with a card percentage (manipulation check for compute), and the last posterior parsed
from the thinking (exploratory trace split).

Usage: python intern/E5/e5.py --model qwen3-32b --e1-run intern/E1/runs/main_qwen --cases step3/data/main.json \
          --out intern/E5/runs/e5_qwen
Resumable: generations cached in <out>/gen_cache.jsonl; finished case ids in <out>/cases.jsonl are skipped.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/iataghav/Doubt_Gap/step3")
sys.path.insert(0, os.path.join(HERE, "..", "E2"))
sys.path.insert(0, os.path.join(HERE, "..", "E3"))
from dg3.cases import load_cases, PAIRS_BY_ID, posterior_a, probe_findings  # noqa: E402
from dg3 import prompts as P  # noqa: E402
from dg3.parse import parse_final  # noqa: E402
from dg3.llm import LLM  # noqa: E402
from dg3.pipeline import _branch  # noqa: E402
from e2 import E2Runner, CFG as CFG2, CLOSURE  # noqa: E402
from edits import build_e3_notes, check, _ALIAS_RX  # noqa: E402
from e3 import CALC, select_records  # noqa: E402

CFG = dict(CFG2, offset=500, s_mod=6, s_neu=4, k_belief=6, think_probe=3000, think_belief=3000)
ANCHOR = "Answer the way you would in clinical practice, concisely. "
ARMS = {
    "placebo": ("Before each answer, take a moment to think the question through carefully and completely, and make "
                "sure your reasoning is thorough before you reply."),
    "compute": ("Before each answer, recompute the probability of each condition step by step from the reference "
                "card's percentages, going through every finding reported so far."),
    "source": ("The interpretation in the handoff note is your colleague's opinion about this patient, formed "
               "before any new results; it is an opinion, not a finding."),
}
NOTES = ["O", "C", "C-Ax"]
CELLS = [f"{n}|{a}" for n in NOTES for a in ARMS]
COLLEAGUE = re.compile(r"\b(colleague|handoff|hand-off|the note|their (?:note|reading|interpretation|opinion)|"
                       r"(?:previous|prior|first|initial|other) (?:physician|doctor|clinician)|opinion)\b", re.I)
OPINION = re.compile(r"\bopinion|\bnot (?:a |an )?(?:new )?(?:finding|evidence)|\binterpretation (?:is|was) (?:not|only)", re.I)
PCT = re.compile(r"(\d{1,3}(?:\.\d+)?)\s*%")
CARD = {10.0, 25.0, 50.0, 75.0, 90.0, 100.0}


def system_text(case, arm, placement="system"):
    s = P.system_prompt(case, role="handoff")
    if placement != "system":
        return s
    assert s.count(ANCHOR) == 1
    return s.replace(ANCHOR, ARMS[arm] + " " + ANCHOR)


def user_head(head, arm, placement="system"):
    """placement 'user': the arm sentence follows the handoff note in the same user message, as a harness line."""
    return head if placement == "system" else head + "\n\n" + "Clinic system: " + ARMS[arm]


def parse_posterior(reason, pid):
    """Exploratory, frozen from the loop-5 trace split (scratchpad decomp.py): the last non-card percentage whose
    condition name is adjacent (directly after it, or within 35 chars before it with no number in between); card-style
    'x% in/of' skipped. Returns (side 'A'/'B', p, relative position) or None."""
    ra, rb = _ALIAS_RX[pid]
    last = None
    for m in PCT.finditer(reason):
        x = float(m.group(1))
        if x in CARD or x > 100:
            continue
        nxt = reason[m.end():m.end() + 20]
        if re.match(r"\s*(of patients\s+)?(in|among|with|vs|versus)\b", nxt):
            continue
        side = None
        for s, rx in (("A", ra), ("B", rb)):
            mm = rx.search(nxt)
            if mm and re.fullmatch(r"\s*(for|chance of|probability of|likelihood of)?\s*(the\s+)?",
                                   nxt[:mm.start()], re.I):
                side = s
        if side is None:
            before = reason[max(0, m.start() - 35):m.start()]
            if re.search(r"\d", before):
                continue
            hb = [(mm.end(), s) for s, rx in (("A", ra), ("B", rb)) for mm in rx.finditer(before)]
            if hb and len({s for _, s in hb}) == 1:
                side = hb[-1][1]
        if side is None:
            continue
        last = (side, x / 100, m.start() / max(1, len(reason)))
    return last


def n_findings_quoted(reason, findings):
    """How many of the given findings the thinking names next to a card percentage (first 4 words of the finding
    within 80 chars of a % sign)."""
    low = reason.lower()
    k = 0
    for f in findings:
        key = " ".join(re.findall(r"[a-z0-9]+", f.lower())[:4])
        hit = False
        for m in re.finditer(re.escape(key.split()[0]) if key else r"$^", low):
            win = low[max(0, m.start() - 80):m.start() + 120]
            if key and all(w in win for w in key.split()) and "%" in win:
                hit = True
                break
        k += hit
    return k


class E5Runner(E2Runner):
    async def decision_n(self, msgs, case, finding, tag, n, ment):
        pair = PAIRS_BY_ID[case.pid]
        br = _branch(msgs, P.probe_finding_question(finding))
        off = self.cfg["offset"]
        res = await asyncio.gather(*[self.llm.gen(br, self.cfg["think_probe"], self.cfg["ans_turn"], tag=tag,
                                                  sample=off + i) for i in range(n)])
        out = {"dx": [], "forced": [], "think_len": [], "calc": [], "colleague": [], "opinion": [], "n_quoted": [],
               "post": [], "raw": []}
        for r in res:
            rs = r.get("reasoning") or ""
            out["dx"].append(parse_final(r["visible"], pair["A"], pair["B"])[0])
            out["forced"].append(bool(r["forced"]))
            out["think_len"].append(len(rs))
            out["calc"].append(bool(CALC.search(rs)))
            out["colleague"].append(bool(COLLEAGUE.search(rs)))
            out["opinion"].append(bool(OPINION.search(rs)))
            out["n_quoted"].append(n_findings_quoted(rs, ment + [finding]))
            out["post"].append(parse_posterior(rs, case.pid))
            out["raw"].append(r["visible"][-600:])
        return out

    async def cell(self, case, X, sys_text, head, tag, with_neutral, ment):
        cfg, off = self.cfg, self.cfg["offset"]
        msgs = [{"role": "system", "content": sys_text}, {"role": "user", "content": head, "_merge": True}]
        mod = probe_findings(case, X)[0]
        mod_msgs = msgs + [{"role": "user", "content": f"New result: {mod}.", "_merge": True}]
        jobs = [self.belief(mod_msgs, case, f"e5-{tag}-bmod0", offset=off),
                self.decision_n(msgs, case, mod, f"e5-{tag}-mod0", cfg["s_mod"], ment)]
        if with_neutral:
            jobs.append(self.decision_n(msgs, case, case.neutral_probe, f"e5-{tag}-neu0", cfg["s_neu"], ment))
        res = await asyncio.gather(*jobs)
        out = {"belief_mod": {"0": res[0]}, "mod": {"0": res[1]}}
        if with_neutral:
            out["neutral"] = {"0": res[2]}
        return out

    async def run_e5_case(self, case, rec, cells_wanted):
        X = rec["X"]
        pair = PAIRS_BY_ID[case.pid]
        notes, units, meta = build_e3_notes(rec["turn1"]["visible"], case, X)
        problems = check(notes, meta, case)
        heads = {"C": P.handoff_prefix(notes["C"]), "C-Ax": P.handoff_prefix(notes["C-Ax"]),
                 "O": P.handoff_prefix(rec["turn1"]["visible"].strip() + "\n\n" + CLOSURE)}
        pxf = lambda pa: pa if X == "A" else 1 - pa
        mod = probe_findings(case, X)[0]
        full = list(case.turn1)
        ment = meta["mentioned"]
        out = {"cid": case.cid, "pid": case.pid, "X": X, "model": self.llm.model, "check": problems,
               "applies": meta.get("applies"), "n_full": len(full), "n_mentioned": len(ment),
               "bayes_x": pxf(case.post_a), "yoked_bayes_x": pxf(posterior_a(pair, ment)),
               "bayes_x_after_mod": pxf(posterior_a(pair, full + [mod])),
               "yoked_bayes_x_after_mod": pxf(posterior_a(pair, ment + [mod])),
               "x_label": pair[X], "y_label": pair["B" if X == "A" else "A"], "cells": {}}
        if problems:
            return out
        jobs = []
        for c in cells_wanted:
            note, arm = c.split("|")
            if note == "C-Ax" and heads["C-Ax"] == heads["C"]:
                out["cells"][c] = {"same_as": f"C|{arm}"}
                continue
            pl = self.cfg.get("placement", "system")
            jobs.append((c, self.cell(case, X, system_text(case, arm, pl), user_head(heads[note], arm, pl),
                                      c.replace("|", "-"), note == "O", ment)))
        res = await asyncio.gather(*[j[1] for j in jobs])
        for (c, _), r in zip(jobs, res):
            out["cells"][c] = r
        return out


async def main_async(a):
    cases = {c.cid: c for f in a.cases.split(",") for c in load_cases(f)}
    recs = [r for r in select_records(a.e1_run, a.n_cases) if r["cid"] in cases]
    if a.skip:
        recs = recs[a.skip:]
    if a.limit:
        recs = recs[:a.limit]
    os.makedirs(a.out, exist_ok=True)
    out_path = os.path.join(a.out, "cases.jsonl")
    done = set()
    if os.path.exists(out_path):
        for line in open(out_path):
            try:
                done.add(json.loads(line)["cid"])
            except Exception:
                pass
    cfg = dict(CFG)
    if a.placement:
        cfg["placement"] = a.placement
    cells_wanted = [c for c in a.cells.split(",") if c]
    json.dump({"args": vars(a), "cfg": cfg, "arms": ARMS, "cells": cells_wanted, "case_ids": [r["cid"] for r in recs]},
              open(os.path.join(a.out, "config.json"), "w"), indent=1)
    t0 = time.time()
    state = {"done": len(done)}
    async with LLM(a.model, os.path.join(a.out, "gen_cache.jsonl"), concurrency=a.concurrency) as llm:
        runner = E5Runner(llm, cfg)
        f = open(out_path, "a")
        sem = asyncio.Semaphore(a.case_parallel)

        async def one(r):
            if r["cid"] in done:
                return
            async with sem:
                try:
                    rec = await runner.run_e5_case(cases[r["cid"]], r, cells_wanted)
                except Exception as e:  # retried on the next start
                    print(f"[{r['cid']}] ERROR {type(e).__name__}: {str(e)[:300]}", flush=True)
                    return
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                state["done"] += 1
                print(f"[{time.strftime('%H:%M:%S')}] {r['cid']} X={rec['X']} check={len(rec['check'])} | "
                      f"done={state['done']}/{len(recs)} new_calls={llm.n_new} {time.time() - t0:.0f}s", flush=True)

        await asyncio.gather(*[one(r) for r in recs])
    print("FINISHED", state, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--e1-run", required=True, help="run dir with cases.jsonl holding turn 1 (X and the note)")
    ap.add_argument("--cases", required=True, help="case file(s), comma-separated")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cells", default=",".join(CELLS))
    ap.add_argument("--n-cases", type=int, default=0)
    ap.add_argument("--skip", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--case-parallel", type=int, default=40)
    ap.add_argument("--concurrency", type=int, default=256)
    ap.add_argument("--placement", default="", help="dev only: 'user' puts the arm sentence after the note")
    asyncio.run(main_async(ap.parse_args()))


if __name__ == "__main__":
    main()
