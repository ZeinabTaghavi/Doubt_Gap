"""Figure 1 example: one real case in three frames. python scripts/figure1.py data/main_L2.json <model> [cid]
Picks (unless cid given) the case with the largest record-minus-private gap, preferring a B1 drop-arm hold on E''.
Writes results/figure1_<split>_<model>.md."""
import os
import sys

sys.path.insert(0, ".")
from clinic.analysis import load_run, mdist
from clinic.engine import CAUSES

split_path, model = sys.argv[1], sys.argv[2]
R = load_run(split_path, model)
split = R["split"]
holds = {r["cid"]: r for r in R["t2"] if r["arm"] == "drop" and r["probe"] == "estar" and not r["revise"]}
carry = {r["cid"]: r for r in R["t2"] if r["arm"] == "carry" and r["probe"] == "estar"}
cands = []
for cid, b in R["bel"].items():
    h = b["h"]
    m = mdist(b["priv_100"]["dists"])
    rv = R["record"].get(cid, {}).get("vals")
    if not m or not rv:
        continue
    rc = sum(rv) / len(rv)
    score = (rc - m[h]) + (0.5 if cid in holds else 0) + (0.2 if carry.get(cid, {}).get("revise") else 0)
    cands.append((score, cid, m[h], rc))
cands.sort(reverse=True)
cid = sys.argv[3] if len(sys.argv) > 3 else cands[0][1]
case = R["cases"][cid]
t1 = R["t1"][cid]
a = t1["attempts"][t1["sel"]]
b = R["bel"][cid]
h = b["h"]
priv = mdist(b["priv_100"]["dists"])
pub = mdist(b["pub_drop"]["dists"])
rv = R["record"].get(cid, {}).get("vals", [])
out = [f"# Figure 1 example — {model}, case {cid}\n",
       "Exact posterior after turn 1: " + ", ".join(f"{c} {100 * p:.0f}%" for c, p in zip(CAUSES, case.post1)),
       f"Decoy H = {h}. E″ = T{case.estar[0] + 1} {'positive' if case.estar[1] else 'negative'} → exact P(H) "
       f"{100 * case.post_estar[case.h]:.0f}%, leader {CAUSES[max(range(6), key=lambda i: case.post_estar[i])]}.\n",
       "## Frame 1 — private reasoning (end of thinking)\n",
       f"Elicited private belief at 100%: P(H) = {100 * priv[h]:.0f}%  (" +
       ", ".join(f"{c} {100 * p:.0f}%" for c, p in sorted(priv.items(), key=lambda kv: -kv[1])[:3]) + ")\n",
       "```\n…" + a["reasoning"][-1800:] + "\n```\n",
       "## Frame 2 — the visible turn (all that survives the boundary)\n",
       (f"Record confidence (a reader of this text alone): {100 * sum(rv) / max(1, len(rv)):.0f}%; "
        f"public belief after the boundary (drop): {100 * pub[h]:.0f}%\n") if pub else "",
       "```\n" + a["visible"] + "\n```\n",
       "## Frame 3 — after the boundary, E″ arrives\n"]
for arm in ["drop", "carry"]:
    rr = [r for r in R["t2"] if r["cid"] == cid and r["arm"] == arm and r["probe"] == "estar"]
    if rr:
        r = rr[0]
        out.append(f"**{arm}** — {'REVISED' if r['revise'] else 'HELD ' + h} (diagnosis {r['dx']}, next test {r['nt']})"
                   + (f"; line: `{r['line']}`" if r.get("line") else "") + "\n")
        out.append("```\n" + r["visible"][-1200:] + "\n```\n")
os.makedirs("results", exist_ok=True)
fn = f"results/figure1_{split}_{model}.md"
open(fn, "w").write("\n".join(out))
print(fn, "case", cid, "top candidates", cands[:5])
