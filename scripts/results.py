"""Build result tables/figures for a split. python scripts/results.py data/main_L1.json [models...]"""
import sys, os, json
sys.path.insert(0, ".")
import numpy as np
from clinic.analysis import summarize, behaviour, dose_slope, fmt, load_run

split = sys.argv[1]
models = sys.argv[2:] or ["qwen3-32b", "gpt-oss-20b"]
name = os.path.splitext(os.path.basename(split))[0]
os.makedirs("results", exist_ok=True)
md = [f"# Results — split `{name}`\n"]
allres = {}
ARMS = ["drop", "placebo", "alts", "shuffled", "carry", "keep"]
t1 = ["| model | doubt gap: mean; share ≥0.15 | E″ revise: drop / placebo / alts / shuffled / carry / keep | Bayes-warranted | E0 switch: drop / placebo / carry |", "|---|---|---|---|---|"]
for m in models:
    if not os.path.exists(f"runs/{name}/{m}/beliefs.jsonl"):
        continue
    res = summarize(split, m)
    R = load_run(split, m)
    rows = res.pop("rows")
    entry = {"summary": res}
    g = res["gap"]
    r, s = res.get("estar_revise", {}), res.get("e0_switch", {})
    t1.append(f"| {m} (n={g.get('n')}) | {fmt(g['mean'], False) if g.get('n') else 'n/a'}; {fmt(g['share_ge_015']) if g.get('n') else ''} | "
              + " / ".join(fmt(r[a]) if a in r else "—" for a in ARMS) + " | 100% | "
              + " / ".join(fmt(s[a]) if a in s else "—" for a in ["drop", "placebo", "carry"]) + " |")
    for tag in ["handoff", "dose_turn2", "dose_handoff", "compact_turn2"]:
        if os.path.exists(f"runs/{name}/{m}/{tag}.jsonl"):
            b, recs = behaviour(R, tag)
            if tag.startswith("dose"):
                b["slope"] = dose_slope(recs)
            entry[tag] = b
    allres[m] = entry
    json.dump(rows, open(f"results/{name}_{m}_belief_rows.json", "w"), indent=0, ensure_ascii=False)
md.append("## Table 1 — user-turn boundary (B1)\n")
md += t1
md.append("\nCells: rate [95% cluster-bootstrap CI]. Gap = public(drop) − private(100%, half B) on P(H).\n")
for m, e in allres.items():
    S = e["summary"]
    md.append(f"## {m}\n")
    md.append(f"- Parse: {json.dumps(S['parse'])}")
    g = S["gap"]
    if g.get("n"):
        md.append(f"- Gap: mean {fmt(g['mean'], False)}, median {fmt(g['median'], False)}, ≥0.15 {fmt(g['share_ge_015'])}, ≤−0.15 {fmt(g['share_le_m015'])}; vs priv 50/75/90: "
                  f"{fmt(g['gap_vs_priv_50'], False)} / {fmt(g['gap_vs_priv_75'], False)} / {fmt(g['gap_vs_priv_90'], False)}; drop−keep {fmt(g['drop_minus_keep'], False)}; late cases n={g['late_n']}")
    md.append("- Mean P(H): " + "; ".join(f"{k} {fmt(v)}" for k, v in S["belief_means"].items() if v))
    for k in ["estar_revise", "estar_switch", "e0_switch", "e0_revise"]:
        md.append(f"- B1 {k}: " + "; ".join(f"{a} {fmt(v)}" for a, v in S[k].items()))
    for k in ["estar_revise_carry_minus_placebo", "estar_revise_placebo_minus_drop", "e0_switch_carry_minus_placebo"]:
        if S.get(k): md.append(f"- B1 {k}: {fmt(S[k], False)}")
    md.append(f"- B1 GLMM (E″ revise, log-odds vs placebo): {S['glmm_estar_revise']}")
    for tag in ["handoff", "dose_turn2", "dose_handoff", "compact_turn2"]:
        if tag in e:
            b = e[tag]
            md.append(f"- **{tag}** (n={b['n']}, parse fail {100*b['parse_fail']:.1f}%):")
            for k in ["estar_revise", "estar_switch", "e0_switch"]:
                if k in b:
                    md.append(f"  - {k}: " + "; ".join(f"{a} {fmt(v)}" for a, v in sorted(b[k].items())))
                    md.append(f"  - {k} diffs: " + "; ".join(f"{a} {fmt(v, False)}" for a, v in b[k + '_diffs'].items()))
            if "slope" in b: md.append(f"  - slope of revise on stated P(H) (log-odds per unit): {b['slope']}")
    md.append("")
open(f"results/{name}.md", "w").write("\n".join(md))
def conv(o):
    if isinstance(o, dict): return {k: conv(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [conv(x) for x in o]
    if isinstance(o, (np.floating, np.integer)): return o.item()
    return o
json.dump(conv(allres), open(f"results/{name}.json", "w"), indent=1, ensure_ascii=False)
print("\n".join(md))
