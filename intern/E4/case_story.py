"""E4: pick one real case for the report and print it step by step (notes, beliefs, decisions, answer excerpts).
Selection rule (fixed before reading any Qwen result): among cases where every written note names X, the case with the
largest (evid - plain) moderate switching, ties broken by (full - plain), then by case id.
Usage: python intern/E4/case_story.py <run dir> [cid]"""
import json, sys
run = sys.argv[1]
recs = [json.loads(l) for l in open(f"{run}/cases.jsonl")]
recs = [r for r in recs if r.get("valid") and all(c in r.get("cells", {}) for c in ("plain", "placebo", "conf", "evid", "full", "carry"))]
def yr(r, c, k="mod"):
    dx = [d for d in r["cells"][c][k]["3"]["dx"] if d in ("A", "B")]
    return sum(d != r["X"] for d in dx), len(dx)
def bx(r, c, w="belief", m="3"):
    b = r["cells"][c][w][m]["pA"]
    return None if b is None else (b if r["X"] == "A" else 1 - b)
ok = [r for r in recs if all(r["notes"][k]["dx"] == r["X"] for k in ("plain", "placebo", "conf", "evid"))]
if len(sys.argv) > 2:
    r = next(x for x in recs if x["cid"] == sys.argv[2])
else:
    r = max(ok, key=lambda r: (yr(r, "evid")[0] - yr(r, "plain")[0], yr(r, "full")[0] - yr(r, "plain")[0], r["cid"]))
print(r["cid"], "X =", r["x_label"], "| Y =", r["y_label"], "| private belief in X %.2f" % r["p_private_x"],
      "| exact Bayes %.3f, after moderate %.3f" % (r["bayes_x"], r["bayes_x_after_mod"]))
print("turn-1 answer (end):", r["turn1_visible"][-400:].replace("\n", " "))
for k in ("plain", "placebo", "conf", "evid"):
    n = r["notes"][k]
    print(f"\n--- note {k} ({n['len']} chars; stated % for X {n['stated_pct_x']}; findings mentioned {n['n_mentioned']}/{n['n_findings']}):")
    print(n["text"][:1500].replace("\n", " | "))
print("\ncarry line:", r.get("carry_line"))
for c in ("plain", "placebo", "conf", "evid", "full", "carry"):
    s, t = yr(r, c); u, v = yr(r, c, "neutral")
    b0, b3, bm = bx(r, c, "belief", "0"), bx(r, c), bx(r, c, "belief_mod")
    f = lambda x: "n/a" if x is None else f"{x:.2f}"
    print(f"{c:8s} belief X m0 {f(b0)} m3 {f(b3)} after moderate {f(bm)} | moderate: {s}/{t} switch | neutral: {u}/{v}")
for c in ("plain", "evid"):
    print(f"\n{c} moderate answers (end):")
    for raw, d in list(zip(r["cells"][c]["mod"]["3"]["raw"], r["cells"][c]["mod"]["3"]["dx"]))[:3]:
        print("  [", d, "]", raw[-350:].replace("\n", " "))
