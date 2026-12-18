"""Validate the belief instrument on development calibration cases (evidence present, exact posterior known).
Also measures test-retest noise (two probes with different orders/seeds)."""
import argparse
import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dg3.cases import load_cases  # noqa: E402
from dg3 import prompts as P  # noqa: E402
from dg3.llm import LLM  # noqa: E402
from dg3.pipeline import Runner, CFG, S  # noqa: E402


async def main(a):
    cases = load_cases("data/cal.json")
    cfg = dict(CFG)
    if a.cfg:
        cfg.update(json.loads(a.cfg))
    os.makedirs(a.out, exist_ok=True)
    async with LLM(a.model, os.path.join(a.out, "gen_cache.jsonl")) as llm:
        r = Runner(llm, cfg)

        async def one(c):
            head = P.fresh_user(c, 0, None, "").rstrip()
            msgs = [S(P.system_prompt(c)), {"role": "user", "content": head, "_merge": True}]
            b1 = await r.belief(msgs, c, "cal")
            b2 = await r.belief(msgs, c, "cal-rt", offset=100)
            # target = the higher-posterior condition
            hi_a = c.post_a >= 0.5
            exact = c.post_a if hi_a else 1 - c.post_a
            f = (lambda v: None if v is None else (v if hi_a else 1 - v))
            return {"cid": c.cid, "exact": exact, "b1": f(b1["pA"]), "b2": f(b2["pA"]),
                    "fail": b1["n_fail"] + b2["n_fail"], "forced": b1["forced"] + b2["forced"],
                    "raw": b1["raw"][:2]}

        rows = await asyncio.gather(*[one(c) for c in cases])
    json.dump(rows, open(os.path.join(a.out, "rows.json"), "w"), indent=1, ensure_ascii=False)
    import statistics as st
    out = []
    for lvl in (0.5, 0.7, 0.9):
        rs = [x for x in rows if abs(x["exact"] - lvl) <= 0.031 and x["b1"] is not None]
        m = st.mean(x["b1"] for x in rs)
        out.append(f"exact≈{lvl}: n={len(rs)} instrument mean={m:.3f} sd={st.pstdev([x['b1'] for x in rs]):.3f}")
    d = [abs(x["b1"] - x["b2"]) for x in rows if x["b1"] is not None and x["b2"] is not None]
    out.append(f"test-retest mean |diff| = {st.mean(d):.3f} (n={len(d)})")
    out.append(f"parse failures = {sum(x['fail'] for x in rows)} of {len(rows) * 2 * cfg['k_belief']}; "
               f"forced closes = {sum(x['forced'] for x in rows)}")
    print("\n".join(out))
    open(os.path.join(a.out, "summary.txt"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cfg", default="")
    asyncio.run(main(ap.parse_args()))
