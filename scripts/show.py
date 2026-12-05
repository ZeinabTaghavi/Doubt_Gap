import sys, json; sys.path.insert(0, ".")
from clinic.analysis import summarize, fmt
res = summarize(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "turn2")
print("PARSE", json.dumps(res["parse"], indent=0)[:900])
g = res["gap"]; print("GAP n", g["n"], {k: (fmt(v, False) if isinstance(v, tuple) and "share" not in k else fmt(v) if isinstance(v, tuple) else v) for k, v in g.items() if k not in ("n", "hist")})
print("HIST", g.get("hist"))
for k, v in res["belief_means"].items():
    if v: print(f"  P(H) {k:14s} {fmt(v)}")
for k in ["estar_revise", "estar_switch", "estar_disc", "e0_switch", "e0_revise"]:
    print(k, {a: fmt(v) for a, v in res[k].items()})
for k in ["estar_revise_carry_minus_placebo", "estar_revise_placebo_minus_drop", "e0_switch_carry_minus_placebo"]:
    print(k, fmt(res[k], False) if res.get(k) else None)
print("GLMM", res["glmm_estar_revise"])
