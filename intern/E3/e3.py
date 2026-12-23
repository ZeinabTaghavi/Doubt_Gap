"""E3: the handoff note's prose, with the card numbers held equal.

Every edited note is built from the case's own E1 turn-1 note (Qwen3-32B) by intern/E3/edits.py (frozen rule):
same stem, same label line, same closing sentence, and exactly one card-number statement per finding the note
mentions. The receiver gets the note as its first user message under the handoff system prompt (as in E1's D).

Cells run at m = 0 (belief K = 3 with and without thinking; moderate S = 4 and neutral S = 2 decisions):
    O      the original E1 note + closing sentence (as E2's Ostar; replication)
    C      the note with its card numbers replaced by one fixed statement per mentioned finding
    YLC    the number statements only (no prose)
    C-Ax   C without the sentences/clauses that argue for X from findings
    C-Ay   C without the sentences/clauses that argue for Y from findings (mirror)
    C-V    C without the committing verdict sentences (hedges kept)
    C-AxV  C without both (what is left of the prose)
Cells run to m = 3 (3 neutral turns; belief at m = 0 and 3; moderate S = 4 and neutral S = 2 at m = 3). The complete
list of turn-1 findings with card numbers enters with the note, at the handoff:
    FLC    complete list only (+ label, closing)
    C+F    C followed by the complete list
    YLC+F  YLC followed by the complete list
    C-Ax+F C-Ax followed by the complete list
A cell whose note is identical to its base cell's (the edit removes nothing) is not rerun: it is stored as same_as.
Decisions also store whether the reasoning recomputes the posterior (E1's frozen CALC pattern), the mediator.

Usage: python intern/E3/e3.py --model qwen3-32b --e1-run intern/E1/runs/main_qwen --cases step3/data/main.json \
          --out intern/E3/runs/main_qwen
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
sys.path.insert(0, HERE)
from dg3.cases import load_cases, PAIRS_BY_ID, posterior_a, probe_findings  # noqa: E402
from dg3 import prompts as P  # noqa: E402
from dg3.parse import parse_final  # noqa: E402
from dg3.llm import LLM  # noqa: E402
from dg3.pipeline import _branch  # noqa: E402
from e2 import E2Runner, CFG as CFG2, CLOSURE  # noqa: E402
from edits import build_e3_notes, check  # noqa: E402

CFG = dict(CFG2, offset=300, s_mod0=4, s_neu0=2)
M0_CELLS = ["O", "C", "YLC", "C-Ax", "C-Ay", "C-V", "C-AxV"]
M3_CELLS = ["FLC", "C+F", "YLC+F", "C-Ax+F"]
ALL_CELLS = M0_CELLS + M3_CELLS
SAME_BASE = {"C-Ax": "C", "C-Ay": "C", "C-V": "C", "C-AxV": "C", "C-Ax+F": "C+F"}
# E1's frozen recompute pattern (intern/E1/explore_mod_reasoning.py)
CALC = re.compile(r"\b(posterior|odds|likelihood ratio|LRs?)\b|\d\s*[x×\*]\s*0?\.?\d|\d+(\.\d+)?\s*/\s*\d+(\.\d+)?|"
                  r"=\s*0?\.\d|≈\s*0?\.\d", re.I)


class E3Runner(E2Runner):
    async def decision_n(self, msgs, case, finding, tag, n):
        pair = PAIRS_BY_ID[case.pid]
        br = _branch(msgs, P.probe_finding_question(finding))
        off = self.cfg["offset"]
        res = await asyncio.gather(*[self.llm.gen(br, self.cfg["think_probe"], self.cfg["ans_turn"], tag=tag,
                                                  sample=off + i) for i in range(n)])
        return {"dx": [parse_final(r["visible"], pair["A"], pair["B"])[0] for r in res],
                "calc": [bool(CALC.search(r.get("reasoning") or "")) for r in res],
                "think_len": [len(r.get("reasoning") or "") for r in res],
                "raw": [r["visible"][-1200:] for r in res]}

    async def cell_m0_full(self, case, X, sys_text, head, tag):
        cfg, off = self.cfg, self.cfg["offset"]
        msgs = [{"role": "system", "content": sys_text}, {"role": "user", "content": head, "_merge": True}]
        mod = probe_findings(case, X)[0]
        b, dm, dn = await asyncio.gather(
            self.belief(msgs, case, f"e3-{tag}-m0", offset=off),
            self.decision_n(msgs, case, mod, f"e3-{tag}-mod0", cfg["s_mod0"]),
            self.decision_n(msgs, case, case.neutral_probe, f"e3-{tag}-neu0", cfg["s_neu0"]))
        return {"head": head, "belief": {"0": b}, "mod": {"0": dm}, "neutral": {"0": dn}}

    async def run_e3_case(self, case, rec, cells_wanted):
        X = rec["X"]
        pair = PAIRS_BY_ID[case.pid]
        notes, units, meta = build_e3_notes(rec["turn1"]["visible"], case, X)
        problems = check(notes, meta, case)
        sys_h = P.system_prompt(case, role="handoff")
        heads = {c: P.handoff_prefix(notes[c]) for c in notes}
        heads["O"] = P.handoff_prefix(rec["turn1"]["visible"].strip() + "\n\n" + CLOSURE)
        pxf = lambda pa: pa if X == "A" else 1 - pa
        mod = probe_findings(case, X)[0]
        full = list(case.turn1)
        ment = meta["mentioned"]
        out = {"cid": case.cid, "pid": case.pid, "X": X, "model": self.llm.model, "check": problems,
               "units": [{"cls": u["cls"], "text": u["text"], "findings": u["findings"]} for u in units],
               **{k: v for k, v in meta.items() if k != "classes"},
               "n_full": len(full), "n_mentioned": len(ment),
               "bayes_x": pxf(case.post_a), "yoked_bayes_x": pxf(posterior_a(pair, ment)),
               "bayes_x_after_mod": pxf(posterior_a(pair, full + [mod])),
               "yoked_bayes_x_after_mod": pxf(posterior_a(pair, ment + [mod])),
               "x_label": pair[X], "y_label": pair["B" if X == "A" else "A"], "cells": {}}
        if problems:
            return out
        jobs = []
        for c in cells_wanted:
            base = SAME_BASE.get(c)
            if base and heads[c] == heads[base]:
                out["cells"][c] = {"same_as": base}
                continue
            jobs.append((c, self.cell_m3(case, X, sys_h, heads[c], "e3-" + c) if c in M3_CELLS
                         else self.cell_m0_full(case, X, sys_h, heads[c], c)))
        res = await asyncio.gather(*[j[1] for j in jobs])
        for (c, _), r in zip(jobs, res):
            out["cells"][c] = r
        return out


def select_records(e1_run, n_cases):
    recs = []
    for line in open(os.path.join(e1_run, "cases.jsonl")):
        r = json.loads(line)
        if r.get("valid") and r.get("X") in ("A", "B"):
            recs.append(r)
    recs.sort(key=lambda r: r["cid"])
    return recs[:n_cases] if n_cases else recs


async def main_async(a):
    cases = {c.cid: c for f in a.cases.split(",") for c in load_cases(f)}
    recs = select_records(a.e1_run, a.n_cases)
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
    cells_wanted = [c for c in a.cells.split(",") if c]
    json.dump({"args": vars(a), "cfg": cfg, "cells": cells_wanted, "case_ids": [r["cid"] for r in recs]},
              open(os.path.join(a.out, "config.json"), "w"), indent=1)
    t0 = time.time()
    state = {"done": len(done)}
    async with LLM(a.model, os.path.join(a.out, "gen_cache.jsonl"), concurrency=a.concurrency) as llm:
        runner = E3Runner(llm, cfg)
        f = open(out_path, "a")
        sem = asyncio.Semaphore(a.case_parallel)

        async def one(r):
            if r["cid"] in done:
                return
            async with sem:
                try:
                    rec = await runner.run_e3_case(cases[r["cid"]], r, cells_wanted)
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
    ap.add_argument("--cells", default=",".join(ALL_CELLS))
    ap.add_argument("--n-cases", type=int, default=0, help="first N valid E1 cases in case-id order (0 = all)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--concurrency", type=int, default=256)
    ap.add_argument("--case-parallel", type=int, default=40)
    asyncio.run(main_async(ap.parse_args()))


if __name__ == "__main__":
    main()
