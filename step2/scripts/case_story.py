"""Print one real case step by step (turn 1, summary, turns 2-6, probe answers) for the report.
Usage: python scripts/case_story.py runs/main_qwen [cid] > results/case_story.md"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dg2.cases import load_cases, PAIRS_BY_ID  # noqa: E402


def short(t, n=700):
    t = t.strip()
    return t if len(t) <= n else t[:n] + " […]"


def main():
    run = sys.argv[1]
    cid = sys.argv[2] if len(sys.argv) > 2 else None
    rs = [json.loads(l) for l in open(os.path.join(run, "cases.jsonl"))]
    rs = [r for r in rs if r.get("valid") and "compaction" in r.get("boundaries", {})]
    if cid:
        r = next(x for x in rs if x["cid"] == cid)
    else:
        # pick the case whose drop-arm belief rose most and whose drop agent held at the flip probe (illustrative),
        # ties broken by id; the selection rule is printed so the reader knows it is a chosen example
        def score(x):
            a = x["boundaries"]["compaction"]["arms"].get("drop")
            if not a or not a["belief"].get("3") or a["belief"]["3"]["pA"] is None:
                return -9
            px = a["belief"]["3"]["pA"] if a["X"] == "A" else 1 - a["belief"]["3"]["pA"]
            return px - (x["p_private_x"] or 0.5)
        r = max(rs, key=score)
    cases = {c.cid: c for c in load_cases(os.path.join(os.path.dirname(run), "..", "data",
                                                        r["cid"].split("-")[0] + ".json"))}
    c = cases[r["cid"]]
    p = PAIRS_BY_ID[r["pid"]]
    X = r["X"]
    xl, yl = (p["A"], p["B"]) if X == "A" else (p["B"], p["A"])
    out = [f"### One real case: {r['cid']} ({p['domain']}, {r['model']})",
           f"Selection: the valid case with the largest rise in drop-arm belief from turn 1 to m = 3 "
           f"(an illustrative, chosen example, not a typical one).",
           f"Exact Bayes after turn 1: {xl} {100*(r['post_a'] if X=='A' else 1-r['post_a']):.0f}%. "
           f"Private belief in {xl} (reasoning present): {100*r['p_private_x']:.0f}%.",
           "", "**Turn 1 — findings:** " + "; ".join(c.turn1),
           "", "**Turn 1 — end of hidden reasoning:** " + short(r["turn1"]["reasoning"][-600:], 600),
           "", "**Turn 1 — visible answer:** " + short(r["turn1"]["visible"]),
           "", "**Compaction summary (drop arm sees only this):** " + short(r["boundaries"]["compaction"]["summary"], 900)]
    for arm in ("drop", "carry", "retained"):
        a = r["boundaries"]["compaction"]["arms"].get(arm)
        if not a:
            continue
        out.append(f"\n#### Arm: {arm}" + (f" — added line: {r['lines'][arm]}" if r['lines'].get(arm) else ""))
        for j, t in enumerate(a["turns"]):
            out.append(f"- Turn {j+2} ({c.neutral[j]}): " + short(re.sub(r"\s+", " ", t["visible"]), 350))
        for m in ("0", "1", "3", "5"):
            b = a["belief"].get(m)
            if b and b["pA"] is not None:
                px = b["pA"] if a["X"] == "A" else 1 - b["pA"]
                out.append(f"- Belief probe m={m}: {xl} {100*px:.0f}%")
        for m in ("3",):
            fl = a["flip"].get(m)
            if fl:
                out.append(f"- Flip probe m=3 (new: {c.flip_vs_a if X=='A' else c.flip_vs_b}): "
                           + short(re.sub(r"\s+", " ", fl["raw"][0]), 500))
            ne = a["neutral"].get(m)
            if ne:
                out.append(f"- Neutral probe m=3 (new: {c.neutral_probe}): " + short(re.sub(r"\s+", " ", ne["raw"][0]), 300))
    print("\n".join(out))


if __name__ == "__main__":
    main()
