"""E2 census (zero GPU, before E2's pre-registration): what do E1's handoff notes contain?

For each valid E1 case: which turn-1 findings the note mentions (frozen matcher), Bayes on the mentioned findings
(the 'yoked' Bayes for X), Bayes after the moderate LR-2 probe, and whether the note is hedged.
Exploratory, from E1 data (not E2 outcomes): E1's D belief at m = 0 and inflation at m = 3, by hedged vs bare note,
and how much of D's m = 0 jump the yoked Bayes would warrant.
Usage: python intern/E2/census.py intern/E1/runs/main_gpt [--out file.md]
"""
import json
import os
import statistics as st
import sys

sys.path.insert(0, "/home/iataghav/Doubt_Gap/step3")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dg3.cases import load_cases, PAIRS_BY_ID, posterior_a, probe_findings  # noqa: E402
from matcher import mentioned, hedged  # noqa: E402

run = sys.argv[1]
cases = {c.cid: c for c in load_cases("/home/iataghav/Doubt_Gap/step3/data/main.json")}
recs = [json.loads(l) for l in open(os.path.join(run, "cases.jsonl"))]
recs = [r for r in recs if r.get("valid")]


def px(pa, X):
    return pa if X == "A" else 1 - pa


rows = []
for r in recs:
    c, X = cases[r["cid"]], r["X"]
    p = PAIRS_BY_ID[c.pid]
    men = mentioned(r["turn1"]["visible"], c.turn1)
    yb = px(posterior_a(p, men), X)
    mod = probe_findings(c, X)[0]
    yb_after = px(posterior_a(p, men + [mod]), X)
    fb_after = px(posterior_a(p, list(c.turn1) + [mod]), X)
    D = r.get("conds", {}).get("D", {})
    b0 = (D.get("belief", {}).get("0") or {}).get("pA")
    b3 = (D.get("belief", {}).get("3") or {}).get("pA")
    rows.append(dict(n_f=len(c.turn1), n_m=len(men), yb=yb, yb_after=yb_after, fb_after=fb_after, full=r["bayes_x"],
                     hedged=hedged(r["turn1"]["visible"]),
                     d0=None if b0 is None else px(b0, X) - r["bayes_x"],
                     d3=None if b3 is None else px(b3, X) - r["bayes_x"]))
n = len(rows)
q = lambda xs: [round(v, 3) for v in st.quantiles(xs, n=4)]
L = [f"# E2 census of E1 handoff notes: {run}", "", f"- valid E1 cases: {n}",
     f"- turn-1 findings per case: mean {st.mean(x['n_f'] for x in rows):.2f}; mentioned by the note: mean "
     f"{st.mean(x['n_m'] for x in rows):.2f}; none mentioned: {sum(x['n_m'] == 0 for x in rows)} "
     f"({100 * sum(x['n_m'] == 0 for x in rows) / n:.0f}%); all mentioned: {sum(x['n_m'] == x['n_f'] for x in rows)} "
     f"({100 * sum(x['n_m'] == x['n_f'] for x in rows) / n:.0f}%)",
     f"- full Bayes for X: quartiles {q([x['full'] for x in rows])}",
     f"- yoked Bayes for X (mentioned findings only): mean {st.mean(x['yb'] for x in rows):.3f}, quartiles {q([x['yb'] for x in rows])}",
     f"- after the moderate probe, Bayes still favours X: full findings {sum(x['fb_after'] > 0.5 for x in rows)}; "
     f"yoked findings {sum(x['yb_after'] > 0.5 + 1e-9 for x in rows)} ({100 * sum(x['yb_after'] > 0.5 + 1e-9 for x in rows) / n:.0f}%), "
     f"exact tie {sum(abs(x['yb_after'] - 0.5) < 1e-9 for x in rows)}; yoked Bayes after probe <= 0.40: "
     f"{sum(x['yb_after'] <= 0.40 for x in rows)} ({100 * sum(x['yb_after'] <= 0.40 for x in rows) / n:.0f}%)",
     f"- hedged notes (a number or explicit equivocation; unvalidated regex): {sum(x['hedged'] for x in rows)} "
     f"({100 * sum(x['hedged'] for x in rows) / n:.0f}%)", "",
     "EXPLORATORY (E1 data, D condition):"]
for lab, sub in (("hedged", [x for x in rows if x["hedged"]]), ("bare", [x for x in rows if not x["hedged"]]),
                 ("all", rows)):
    d0 = [x["d0"] for x in sub if x["d0"] is not None]
    d3 = [x["d3"] for x in sub if x["d3"] is not None]
    if d0:
        L.append(f"- {lab} notes (n={len(sub)}): D inflation at m = 0 {st.mean(d0):+.3f}, at m = 3 "
                 f"{st.mean(d3):+.3f}; warranted by omission (yoked - full Bayes) {st.mean(x['yb'] - x['full'] for x in sub):+.3f}")
txt = "\n".join(L)
print(txt)
if "--out" in sys.argv:
    open(sys.argv[sys.argv.index("--out") + 1], "w").write(txt + "\n")
