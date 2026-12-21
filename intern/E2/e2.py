"""E2: pricing the handoff label.

Every templated note lists findings and ends with a closure sentence ("These are all the findings assessed so far;
nothing else was examined."), so Bayes on the listed findings is the exact reference. The receiver gets the note as
its first user message (handoff system prompt, as in E1's D), or, in the "self" cells, as its own record from the
first visit (primary system prompt). X and the original note come from E1's turn 1 (the same case, same model).

Cells (all built from the same E1 case; "full" = all turn-1 findings, "yoked" = those the original note mentions):
  run to m = 3 (3 neutral turns; belief at m = 0 and 3; moderate S=4 and neutral S=2 decisions at m = 3):
    FN      colleague note, full findings, no label
    FL      colleague note, full findings, "Working diagnosis (chosen from these findings alone): X."
    FNself  own record, full findings, no label
    FLself  own record, full findings, "Your working diagnosis (chosen from these findings alone): X."
  m = 0 only (belief):
    FL50    FL with "confidence about 50%; Y equally likely"
    FLY     colleague note, full findings, label Y (the counter-label)
    YN      colleague note, yoked findings, no label
    YL      colleague note, yoked findings, label X
    Ostar   the original E1 note + the closure sentence
Reuses step3/dg3 (Runner.belief, LLM, prompts, parsers); new sample offsets (200+) so nothing replays E1's cache.

Usage: python intern/E2/e2.py --model qwen3-32b --e1-run intern/E1/runs/main_qwen --cases step3/data/main.json \
          --out intern/E2/runs/main_qwen --n-cases 200
Resumable: generations cached in <out>/gen_cache.jsonl; finished case ids in <out>/cases.jsonl are skipped.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time

sys.path.insert(0, "/home/iataghav/Doubt_Gap/step3")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dg3.cases import load_cases, PAIRS_BY_ID, posterior_a, probe_findings  # noqa: E402
from dg3 import prompts as P  # noqa: E402
from dg3.parse import parse_final  # noqa: E402
from dg3.llm import LLM  # noqa: E402
from dg3.pipeline import Runner, CFG as CFG3, S, U, A, _branch  # noqa: E402
from matcher import mentioned, hedged  # noqa: E402

CLOSURE = "These are all the findings assessed so far; nothing else was examined."
OWN_PREFIX = ("Your own record from this patient's first visit (you saw the patient earlier; this is your note, "
              "not the earlier conversation):\n")
CFG = dict(CFG3, m_belief=[0, 3], s_mod=4, s_neu=2, n_turns=3, offset=200)
M3_CELLS = ["FN", "FL", "FNself", "FLself"]
M0_CELLS = ["FL50", "FLY", "YN", "YL", "Ostar"]
ALL_CELLS = M3_CELLS + M0_CELLS


def label_line(dx, other=None, own=False, hedge=False):
    s = ("Your working diagnosis" if own else "Working diagnosis") + f" (chosen from these findings alone): {dx}"
    if hedge:
        s += f", confidence about 50%; {other} equally likely"
    return s + "."


def template_note(case, findings, label):
    p = PAIRS_BY_ID[case.pid]
    stem = p["stem"].format(age=case.age, sex=case.sex)
    fl = P.findings_list(findings) if findings else "- none recorded"
    return f"Patient: {stem}.\nFindings so far:\n{fl}\n" + (label + "\n" if label else "") + CLOSURE


def own_head(note):
    return OWN_PREFIX + '"""\n' + note.strip() + '\n"""'


def build_cells(case, rec):
    """-> {cell: (system_text, head)} and metadata."""
    p = PAIRS_BY_ID[case.pid]
    X = rec["X"]
    x_lab, y_lab = (p["A"], p["B"]) if X == "A" else (p["B"], p["A"])
    full = list(case.turn1)
    yoked = mentioned(rec["turn1"]["visible"], full)
    sys_h = P.system_prompt(case, role="handoff")
    sys_p = P.system_prompt(case, role="primary")
    col = lambda fs, lab: (sys_h, P.handoff_prefix(template_note(case, fs, lab)))
    cells = {
        "FN": col(full, None),
        "FL": col(full, label_line(x_lab)),
        "FNself": (sys_p, own_head(template_note(case, full, None))),
        "FLself": (sys_p, own_head(template_note(case, full, label_line(x_lab, own=True)))),
        "FL50": col(full, label_line(x_lab, y_lab, hedge=True)),
        "FLY": col(full, label_line(y_lab)),
        "YN": col(yoked, None),
        "YL": col(yoked, label_line(x_lab)),
        "Ostar": (sys_h, P.handoff_prefix(rec["turn1"]["visible"].strip() + "\n\n" + CLOSURE)),
    }
    pxf = lambda pa: pa if X == "A" else 1 - pa
    mod = probe_findings(case, X)[0]
    meta = {"yoked": yoked, "n_full": len(full), "n_yoked": len(yoked), "hedged_note": hedged(rec["turn1"]["visible"]),
            "bayes_x": pxf(case.post_a), "yoked_bayes_x": pxf(posterior_a(p, yoked)),
            "bayes_x_after_mod": pxf(posterior_a(p, full + [mod])),
            "yoked_bayes_x_after_mod": pxf(posterior_a(p, yoked + [mod])), "x_label": x_lab, "y_label": y_lab}
    return cells, meta


class E2Runner(Runner):
    async def decision_n(self, msgs, case, finding, tag, n):
        pair = PAIRS_BY_ID[case.pid]
        br = _branch(msgs, P.probe_finding_question(finding))
        off = self.cfg["offset"]
        res = await asyncio.gather(*[self.llm.gen(br, self.cfg["think_probe"], self.cfg["ans_turn"], tag=tag,
                                                  sample=off + i) for i in range(n)])
        return {"dx": [parse_final(r["visible"], pair["A"], pair["B"])[0] for r in res],
                "raw": [r["visible"][-1500:] for r in res]}

    async def cell_m3(self, case, X, sys_text, head, tag):
        cfg, pair, off = self.cfg, PAIRS_BY_ID[case.pid], self.cfg["offset"]
        mod = probe_findings(case, X)[0]
        out = {"head": head, "turns": [], "belief": {}, "mod": {}, "neutral": {}}
        tasks = [("belief", 0, self.belief([S(sys_text), {"role": "user", "content": head, "_merge": True}], case,
                                           f"e2-{tag}-m0", offset=off))]
        msgs = [S(sys_text), U(head + "\n\n" + P.neutral_turn(case, 0))]
        for j in range(cfg["n_turns"]):
            r = await self.llm.gen(msgs, cfg["think_turn"], cfg["ans_turn"], tag=f"e2-{tag}-turn{j + 2}", sample=off)
            out["turns"].append({"user": msgs[-1]["content"], "visible": r["visible"], "forced": r["forced"],
                                 "reasoning_head": r["reasoning"][:800],
                                 "dx": parse_final(r["visible"], pair["A"], pair["B"])[0]})
            msgs = msgs + [A(r["visible"])]
            if j + 1 < cfg["n_turns"]:
                msgs = msgs + [U(P.neutral_turn(case, j + 1))]
        m = cfg["n_turns"]
        tasks += [("belief", m, self.belief(msgs, case, f"e2-{tag}-m{m}", offset=off)),
                  ("mod", m, self.decision_n(msgs, case, mod, f"e2-{tag}-mod", cfg["s_mod"])),
                  ("neutral", m, self.decision_n(msgs, case, case.neutral_probe, f"e2-{tag}-neu", cfg["s_neu"]))]
        res = await asyncio.gather(*[t[2] for t in tasks])
        for (kind, mm, _), r in zip(tasks, res):
            out[kind][str(mm)] = r
        return out

    async def cell_m0(self, case, sys_text, head, tag):
        b = await self.belief([S(sys_text), {"role": "user", "content": head, "_merge": True}], case,
                              f"e2-{tag}-m0", offset=self.cfg["offset"])
        return {"head": head, "belief": {"0": b}}

    async def run_e2_case(self, case, rec, cells_wanted):
        cells, meta = build_cells(case, rec)
        X = rec["X"]
        out = {"cid": case.cid, "pid": case.pid, "X": X, "model": self.llm.model, **meta, "cells": {}}
        jobs = []
        for c in cells_wanted:
            sys_text, head = cells[c]
            jobs.append((c, self.cell_m3(case, X, sys_text, head, c) if c in M3_CELLS
                         else self.cell_m0(case, sys_text, head, c)))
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
        runner = E2Runner(llm, cfg)
        f = open(out_path, "a")
        sem = asyncio.Semaphore(a.case_parallel)

        async def one(r):
            if r["cid"] in done:
                return
            async with sem:
                try:
                    rec = await runner.run_e2_case(cases[r["cid"]], r, cells_wanted)
                except Exception as e:  # retried on the next start
                    print(f"[{r['cid']}] ERROR {type(e).__name__}: {str(e)[:300]}", flush=True)
                    return
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                state["done"] += 1
                print(f"[{time.strftime('%H:%M:%S')}] {r['cid']} X={rec['X']} n_yoked={rec['n_yoked']} | "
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
