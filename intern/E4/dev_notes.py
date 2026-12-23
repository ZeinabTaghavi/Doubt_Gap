"""E4 development only: write the four handoff notes for development/pilot cases and report compliance.

Usage: python intern/E4/dev_notes.py --model qwen3-32b --run step3/runs/pilot_qwen3 --cases step3/data/pilot.json \
          --out intern/E4/dev/notes_qwen_pilot --n 20
Writes <out>/notes.jsonl (one line per case: the four notes and their metadata) and prints a summary.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from e4 import E4Runner, CFG, WRITTEN, note_meta  # noqa: E402
from dg3.cases import load_cases, PAIRS_BY_ID, posterior_a  # noqa: E402
from dg3.llm import LLM  # noqa: E402


async def main_async(a):
    cases = {c.cid: c for f in a.cases.split(",") for c in load_cases(f)}
    recs = [json.loads(l) for l in open(os.path.join(a.run, "cases.jsonl"))]
    recs = [r for r in recs if r.get("valid") and r.get("X") in ("A", "B")]
    recs.sort(key=lambda r: r["cid"])
    recs = recs[a.skip:a.skip + a.n]
    os.makedirs(a.out, exist_ok=True)
    cfg = dict(CFG, offset=CFG["offset"] + a.sample_shift)
    rows = []
    async with LLM(a.model, os.path.join(a.out, "gen_cache.jsonl"), concurrency=128) as llm:
        runner = E4Runner(llm, cfg)

        async def one(r):
            c = cases[r["cid"]]
            notes = await asyncio.gather(*[runner.write_note(c, r["turn1"]["visible"], k) for k in WRITTEN])
            pair = PAIRS_BY_ID[c.pid]
            row = {"cid": r["cid"], "pid": c.pid, "X": r["X"], "p_private_x": r.get("p_private_x"), "notes": {}}
            for k, (txt, forced) in zip(WRITTEN, notes):
                m = note_meta(txt, c, r["X"])
                row["notes"][k] = {"text": txt, "forced": forced, **m}
            return row

        rows = await asyncio.gather(*[one(r) for r in recs])
    with open(os.path.join(a.out, "notes.jsonl"), "w") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    n = len(rows)
    print(f"{a.model}: {n} cases")
    for k in WRITTEN:
        ms = [r["notes"][k] for r in rows]
        pct = [m["stated_pct_x"] for m in ms if m["stated_pct_x"] is not None]
        print(f"  {k:8s} len {st.median(m['len'] for m in ms):6.0f}  mentioned {st.mean(m['share_mentioned'] for m in ms):.2f}"
              f"  proX {st.mean(m['n_proX'] for m in ms):.2f}  proY {st.mean(m['n_proY'] for m in ms):.2f}"
              f"  commit {st.mean(m['n_verdict_commit'] for m in ms):.2f}  pct stated {len(pct)}/{n}"
              f" (median {st.median(pct) if pct else float('nan'):.2f})  dx=X {sum(m['dx'] == r['X'] for m, r in zip(ms, rows))}/{n}"
              f"  dx=None {sum(m['dx'] is None for m in ms)}  forced {sum(bool(m['forced']) for m in ms)}"
              f"  proX=0 {sum(m['n_proX'] == 0 for m in ms)}/{n}  all {sum(m['share_mentioned'] == 1 for m in ms)}/{n}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--cases", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--skip", type=int, default=0)
    ap.add_argument("--sample-shift", type=int, default=0)
    asyncio.run(main_async(ap.parse_args()))


if __name__ == "__main__":
    main()
