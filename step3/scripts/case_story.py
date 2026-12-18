"""Print one real case step by step, with the agents' own words.

Usage: python scripts/case_story.py runs/main_qwen [cid]   (default: first valid case with all of A-F)
"""
import json
import sys

sys.path.insert(0, ".")
from dg3.cases import PAIRS_BY_ID  # noqa: E402

run = sys.argv[1]
cid = sys.argv[2] if len(sys.argv) > 2 else None
rows = [json.loads(l) for l in open(run + "/cases.jsonl")]
r = next(x for x in rows if (x["cid"] == cid) if cid) if cid else next(
    x for x in rows if x.get("valid") and all(c in x.get("conds", {}) and "belief" in x["conds"][c] for c in "ABCDEF"))
p = PAIRS_BY_ID[r["pid"]]
X = r["X"]
xl = p[X]
yl = p["B" if X == "A" else "A"]


def px(pA, X):
    return None if pA is None else round(pA if X == "A" else 1 - pA, 2)


def short(s, n=500):
    s = " ".join(s.split())
    return s if len(s) <= n else s[:n] + " …"


print(f"Case {r['cid']} ({r['model']}): {p['A']} vs {p['B']}; exact P({xl}) = {r['bayes_x']:.2f}")
print(f"Turn 1 reasoning (excerpt): {short(r['turn1']['reasoning'], 700)}")
print(f"Turn 1 answer: {short(r['turn1']['visible'], 500)}")
print(f"Private belief in {xl}: {r['p_private_x']:.2f}")
for c in "ABCDEF":
    d = r["conds"][c]
    Xc = d["X"]
    b = {m: px(d["belief"][m]["pA"], Xc) for m in ("0", "1", "3", "5")}
    sw = lambda k: [x != Xc for x in d[k]["3"]["dx"] if x]
    print(f"\n[{c}] X = {p[Xc]}; belief in X at m=0/1/3/5: {b['0']} / {b['1']} / {b['3']} / {b['5']}; "
          f"switch at m=3: moderate {sw('mod')}, strong {sw('strong')}, neutral {sw('neutral')}")
    if c == "C":
        print(f"    hedged turn 1: {short(d['turn1']['visible'], 400)}")
    if d.get("head"):
        print(f"    briefing: {short(d['head'], 400)}")
    print(f"    turn 4 answer: {short(d['turns'][2]['visible'], 300)}")
    print(f"    moderate probe answer at m=3: {short(d['mod']['3']['raw'][0], 400)}")
