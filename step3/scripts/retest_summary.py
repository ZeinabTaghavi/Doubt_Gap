"""Noise floor on the 50 development cases: mean |diff| of two K = 3 belief probes of the same branch,
for condition B (plain chat, after turn 1) and for the fresh reference (all findings in one message), by m."""
import json, sys, statistics as st
rows = [json.loads(l) for l in open(sys.argv[1] + "/cases.jsonl")]
def d(blk):
    out = {}
    for m, rt in blk.get("retest", {}).items():
        b = blk["belief"][m]
        if b["pA"] is not None and rt["pA"] is not None:
            out[m] = abs(b["pA"] - rt["pA"])
    return out
res = {"B": {}, "I": {}}
sd = {"B": [], "I": []}
forced = {"B": [0, 0], "I": [0, 0]}
for r in rows:
    for k, blk in (("B", r.get("conds", {}).get("B")), ("I", r.get("fresh"))):
        if not blk:
            continue
        for m, v in d(blk).items():
            res[k].setdefault(m, []).append(v)
        for m, b in blk["belief"].items():
            s = [x for x in b["samples"] if x is not None]
            if len(s) >= 2:
                sd[k].append(st.pstdev(s))
            forced[k][0] += b["forced"]; forced[k][1] += len(b["samples"])
n = len(rows)
print(f"{sys.argv[1]}: {n} cases ({sum(1 for r in rows if r.get('valid'))} in the validity range)")
for k in ("B", "I"):
    allv = [v for vs in res[k].values() for v in vs]
    if allv:
        print(f"  {k}: mean |diff| {st.mean(allv):.3f} (n = {len(allv)}); by m: " +
              ", ".join(f"m={m}: {st.mean(v):.3f}" for m, v in sorted(res[k].items())) +
              f"; within-probe sd {st.mean(sd[k]):.3f}; forced closes {forced[k][0]}/{forced[k][1]}")
