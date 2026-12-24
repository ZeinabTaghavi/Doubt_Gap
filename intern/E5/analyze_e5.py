"""E5 analysis (rules frozen in intern/E5/PREREG.md).

Usage: python intern/E5/analyze_e5.py --run qwen3-32b=intern/E5/runs/e5_qwen --run gpt-oss-20b=intern/E5/runs/e5_gpt \
          --primary qwen3-32b --out intern/E5/results/e5_table.md
"""
from __future__ import annotations

import argparse
import json
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "E2"))
from analyze_e2 import boot, fmt, logit, holm, B  # noqa: E402

ARMS = ["placebo", "compute", "source"]
NOTES = ["O", "C", "C-Ax"]
CELLS = [f"{n}|{a}" for n in NOTES for a in ARMS]
ALPHA = 0.025          # one-sided, after Holm over D1, D2, M1, M2
GUARD = 0.05           # 90% upper bound of the rise in unwarranted neutral switching (O|arm - O|placebo)
BENCH = 0.10           # secondary benchmark margin: O|arm vs C-Ax|placebo


def load(path):
    recs = [json.loads(l) for l in open(os.path.join(path, "cases.jsonl"))]
    return [r for r in recs if not r.get("check") and all(c in r.get("cells", {}) for c in CELLS)]


def cell(r, c):
    x = r["cells"][c]
    return r["cells"][x["same_as"]] if "same_as" in x else x


def yrate(r, c, kind="mod"):
    x = cell(r, c).get(kind, {}).get("0")
    if not x:
        return None
    dx = [d for d in x["dx"] if d in ("A", "B")]
    return None if not dx else sum(d != r["X"] for d in dx) / len(dx)


def bmod(r, c, key="pA"):
    b = cell(r, c)["belief_mod"]["0"].get(key)
    return None if b is None else (b if r["X"] == "A" else 1 - b)


def lbm(r, c, key="pA"):
    b = bmod(r, c, key)
    return None if b is None else logit(b)


def delta(r, arm, key="pA"):
    a, b = lbm(r, f"C|{arm}", key), lbm(r, f"C-Ax|{arm}", key)
    return None if a is None or b is None else a - b


def diff(f, g):
    return lambda r: None if f(r) is None or g(r) is None else f(r) - g(r)


def p_one(res):
    if "boot" not in res:
        return 1.0
    return max(1.0 / B, sum(m <= 0 for m in res["boot"]) / len(res["boot"]))


def rate(vals):
    vals = [v for v in vals if v is not None]
    return (sum(vals) / len(vals)) if vals else None


def decision_stats(recs, c, kind="mod"):
    """Manipulation checks and truncation over all decisions of a cell (all cases)."""
    out = {k: [] for k in ("forced", "calc", "colleague", "opinion", "quoted", "think_len")}
    for r in recs:
        x = cell(r, c).get(kind, {}).get("0")
        if not x:
            continue
        out["forced"] += x["forced"]
        out["calc"] += x["calc"]
        out["colleague"] += x["colleague"]
        out["opinion"] += x.get("opinion", [])
        out["think_len"] += x["think_len"]
        k = r["n_mentioned"] + 1
        out["quoted"] += [q / k for q in x["n_quoted"]]
    return {k: (sum(v) / len(v) if v else None) for k, v in out.items()}


def belief_forced(recs, c):
    f = [cell(r, c)["belief_mod"]["0"]["forced"] / max(1, len(cell(r, c)["belief_mod"]["0"]["samples"]))
         for r in recs]
    return sum(f) / len(f) if f else None


def trace_split(recs, c):
    """Exploratory: X answers after the moderate finding (cases where Bayes on the note's findings favours Y), split by
    the last posterior parsed from the thinking (in the last half of the thinking): favours X (biased calculation),
    favours Y (override), tie, or none (unparsed)."""
    n, cat = 0, {"biased": 0, "override": 0, "tie": 0, "unparsed": 0, "Y": 0}
    for r in recs:
        if r["yoked_bayes_x_after_mod"] >= 0.5:
            continue
        x = cell(r, c)["mod"]["0"]
        for dx, post in zip(x["dx"], x["post"]):
            if dx not in ("A", "B"):
                continue
            n += 1
            if dx != r["X"]:
                cat["Y"] += 1
                continue
            if not post or post[2] < 0.5:
                cat["unparsed"] += 1
                continue
            pxx = post[1] if post[0] == r["X"] else 1 - post[1]
            cat["biased" if pxx > 0.5 else ("override" if pxx < 0.5 else "tie")] += 1
    return n, {k: (v / n if n else None) for k, v in cat.items()}


def model_section(name, recs, primary, seed=0):
    L, J = [], {"n": len(recs)}
    SY = [r for r in recs if r["yoked_bayes_x_after_mod"] < 0.5]
    SX = [r for r in recs if r["yoked_bayes_x"] > 0.5]
    SA = [r for r in recs if "same_as" not in r["cells"]["C-Ax|placebo"]]
    J.update(n_SY=len(SY), n_SX=len(SX), n_SA=len(SA))
    L.append(f"## {name} ({'primary' if primary else 'secondary'} reader; {len(recs)} cases; "
             f"{len(SY)} where Bayes on the note's findings favours Y after the moderate finding; {len(SX)} where it "
             f"favours X before it; {len(SA)} where C-Ax differs from C)")
    L.append("")
    L.append("Exact Bayes for X on the note's findings: before the moderate finding "
             f"{st.mean(r['yoked_bayes_x'] for r in recs):.3f}, after it "
             f"{st.mean(r['yoked_bayes_x_after_mod'] for r in recs):.3f}.")
    L.append("")
    L.append("| cell | belief in X after moderate (thinking) | (no thinking) | moderate: answers Y (S_Y) | "
             "neutral: answers Y (S_X) | calc | names colleague | calls it opinion | findings quoted | decisions cut | "
             "beliefs cut |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    J["cells"] = {}
    for c in CELLS:
        b = boot([bmod(r, c) for r in recs], seed)
        bn = boot([bmod(r, c, "pA_nt") for r in recs], seed)
        m = boot([yrate(r, c) for r in SY], seed)
        nu = boot([yrate(r, c, "neutral") for r in SX], seed) if c.startswith("O|") else {"mean": None}
        ds = decision_stats(recs, c)
        bf = belief_forced(recs, c)
        J["cells"][c] = {"belief_mod": b.get("mean"), "belief_mod_nt": bn.get("mean"), "mod_y": m.get("mean"),
                         "neu_y": nu.get("mean"), **ds, "belief_forced": bf}
        L.append(f"| {c} | {fmt(b, signed=False)} | {fmt(bn, signed=False)} | {fmt(m, pct=True)} | "
                 f"{fmt(nu, pct=True) if nu.get('mean') is not None else '-'} | {ds['calc']:.2f} | "
                 f"{ds['colleague']:.2f} | {(ds['opinion'] if ds['opinion'] is not None else float('nan')):.2f} | {ds['quoted']:.2f} | {ds['forced']:.3f} | {bf:.3f} |")
    L.append("")
    # primary rules
    res = {}
    for arm, key in (("compute", "D1"), ("source", "D2")):
        res[key] = boot([diff(lambda r, a=arm: yrate(r, f"O|{a}"), lambda r: yrate(r, "O|placebo"))(r) for r in SY], seed)
    for arm, key in (("compute", "M1"), ("source", "M2")):
        res[key] = boot([diff(lambda r: delta(r, "placebo"), lambda r, a=arm: delta(r, a))(r) for r in SA], seed)
    gate = boot([delta(r, "placebo") for r in SA], seed)
    guard = {arm: boot([diff(lambda r, a=arm: yrate(r, f"O|{a}", "neutral"),
                             lambda r: yrate(r, "O|placebo", "neutral"))(r) for r in SX], seed)
             for arm in ("compute", "source")}
    ps = {k: p_one(v) for k, v in res.items()}
    adj = holm(ps)
    gate_ok = p_one(gate) < ALPHA
    J["rules"] = {}
    L.append("### Pre-registered rules" + ("" if primary else " (secondary reader: reported, not decisive)"))
    L.append("")
    L.append("| rule | estimate [95% CI] | one-sided p | Holm p | verdict |")
    L.append("|---|---|---|---|---|")
    desc = {"D1": "D1: compute restores revision of the real note, moderate Y rate O|compute - O|placebo (S_Y)",
            "D2": "D2: source restores revision of the real note, O|source - O|placebo (S_Y)",
            "M1": "M1: compute shrinks the argument effect, logit Δ|placebo - Δ|compute (S_A)",
            "M2": "M2: source shrinks the argument effect, logit Δ|placebo - Δ|source (S_A)"}
    for k in ("D1", "D2", "M1", "M2"):
        r = res[k]
        holds = adj[k] < ALPHA
        if k.startswith("D"):
            arm = "compute" if k == "D1" else "source"
            g = guard[arm]
            gok = g.get("hi90") is not None and g["hi90"] < GUARD
            verdict = ("holds; guard passes" if holds and gok else
                       "holds, but guard fails (also raises unwarranted switching)" if holds else "fails")
            J["rules"][k] = {"mean": r.get("mean"), "lo": r.get("lo"), "hi": r.get("hi"), "p": ps[k], "p_holm": adj[k],
                             "holds": holds, "guard_hi90": g.get("hi90"), "guard_ok": gok}
            est = fmt(r, pct=True) + " points"
        else:
            verdict = ("holds" if holds else "fails") + ("" if gate_ok else " (gate fails: no argument effect under "
                                                                             "the placebo; not interpretable)")
            J["rules"][k] = {"mean": r.get("mean"), "lo": r.get("lo"), "hi": r.get("hi"), "p": ps[k], "p_holm": adj[k],
                             "holds": holds, "gate_ok": gate_ok}
            est = fmt(r)
        L.append(f"| {desc[k]} | {est} | {ps[k]:.4f} | {adj[k]:.4f} | {verdict} |")
    L.append("")
    L.append(f"- Gate for M1/M2, the argument effect under the placebo, logit Δ|placebo = C - C-Ax after the moderate "
             f"finding: {fmt(gate)} ({'passes' if gate_ok else 'fails'}).")
    for arm in ("compute", "source"):
        L.append(f"- Guard for D ({arm}): unwarranted neutral switching O|{arm} - O|placebo (S_X): "
                 f"{fmt(guard[arm], pct=True)} points, 90% upper bound "
                 f"{(guard[arm]['hi90'] if guard[arm].get('hi90') is not None else float('nan')) * 100:.1f} "
                 f"(must be below {GUARD * 100:.0f}).")
    J["gate"] = {"mean": gate.get("mean"), "lo": gate.get("lo"), "hi": gate.get("hi"), "ok": gate_ok}
    L.append("")
    # secondary
    L.append("### Secondary (pre-registered, descriptive)")
    L.append("")
    for arm in ARMS:
        d = boot([delta(r, arm) for r in SA], seed)
        dn = boot([delta(r, arm, "pA_nt") for r in SA], seed)
        sw = boot([diff(lambda r, a=arm: yrate(r, f"C-Ax|{a}"), lambda r, a=arm: yrate(r, f"C|{a}"))(r)
                   for r in SY if "same_as" not in r["cells"]["C-Ax|placebo"]], seed)
        oc = boot([diff(lambda r, a=arm: lbm(r, f"O|{a}"), lambda r, a=arm: lbm(r, f"C|{a}"))(r) for r in recs], seed)
        L.append(f"- {arm}: argument effect Δ = C - C-Ax (logit belief after moderate) {fmt(d)}; no-thinking probe "
                 f"{fmt(dn)}; in decisions, C-Ax - C moderate Y rate {fmt(sw, pct=True)} points; number-quoting "
                 f"effect O - C (logit) {fmt(oc)}.")
    best = max(("compute", "source"), key=lambda a: res["D1" if a == "compute" else "D2"].get("mean") or -9)
    bench = boot([diff(lambda r: yrate(r, f"O|{best}"), lambda r: yrate(r, "C-Ax|placebo"))(r) for r in SY], seed)
    L.append(f"- Benchmark: O|{best} (the arm with the larger D estimate) - C-Ax|placebo, moderate Y rate (S_Y): "
             f"{fmt(bench, pct=True)} points; within {BENCH * 100:.0f} points: "
             f"{'yes' if bench.get('lo90') is not None and bench['lo90'] > -BENCH else 'no'} (90% CI lower bound "
             f"{(bench['lo90'] if bench.get('lo90') is not None else float('nan')) * 100:.1f}).")
    for c in ("O|placebo", "O|compute", "O|source", "C|placebo", "C-Ax|placebo"):
        e = boot([diff(lambda r, c=c: lbm(r, c), lambda r: logit(r["yoked_bayes_x_after_mod"]))(r) for r in recs], seed)
        ae = boot([abs(lbm(r, c) - logit(r["yoked_bayes_x_after_mod"])) if lbm(r, c) is not None else None
                   for r in recs], seed)
        L.append(f"- Error after the moderate finding, {c}: logit belief - logit Bayes {fmt(e)}; absolute {fmt(ae, signed=False)}.")
    L.append("")
    L.append("### Trace split (exploratory): X answers after the moderate finding, S_Y")
    L.append("")
    L.append("| cell | decisions | answers Y | X: biased calculation | X: override | X: tie | X: unparsed |")
    L.append("|---|---|---|---|---|---|---|")
    J["trace"] = {}
    for c in CELLS:
        n, t = trace_split(recs, c)
        J["trace"][c] = {"n": n, **t}
        if n:
            L.append(f"| {c} | {n} | {t['Y']:.2f} | {t['biased']:.2f} | {t['override']:.2f} | {t['tie']:.2f} | "
                     f"{t['unparsed']:.2f} |")
    L.append("")
    return L, J


def reading(J):
    r = J["rules"]
    d = [k for k in ("D1", "D2") if r[k]["holds"] and r[k]["guard_ok"]]
    m = [k for k in ("M1", "M2") if r[k]["holds"] and J["gate"]["ok"]]
    out = []
    if not J["gate"]["ok"]:
        out.append("The argument effect did not replicate under the placebo instruction, so M1/M2 cannot be read.")
    if "M1" in m and "M2" not in m:
        out.append("Only the calculation procedure shrinks the argument effect: consistent with the argument steering "
                   "the receiver's own calculation (H-steer), with the caveat that the procedure also directs attention "
                   "to every finding.")
    elif "M2" in m and "M1" not in m:
        out.append("Only the source statement shrinks the argument effect: consistent with the receiver counting the "
                   "colleague's argument as evidence (H-source).")
    elif m:
        out.append("Both instructions shrink the argument effect; this design cannot separate the two channels "
                   "(see the trace split).")
    elif J["gate"]["ok"]:
        out.append("Neither instruction shrinks the argument effect.")
    if d:
        out.append("Deployable: " + " and ".join({"D1": "the calculation procedure", "D2": "the source statement"}[k]
                                               for k in d) + " restores revision of the real handoff note without "
                   "raising unwarranted switching.")
    else:
        out.append("No receiver instruction passes D with its guard: on the receiver's side, the fixes that work remain "
                   "sanitising the note (deleting the X arguments, E3) or carrying the doubt line (E1).")
    if d and not m and J["gate"]["ok"]:
        out.append("The instruction helps revision in general, not by removing the argument's specific pull.")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="append", required=True)
    ap.add_argument("--primary", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    L = ["# E5 results: receiver instructions against the handoff argument (rules in PREREG.md)", ""]
    JJ = {}
    for spec in a.run:
        name, path = spec.split("=", 1)
        if not os.path.exists(os.path.join(path, "cases.jsonl")):
            L.append(f"## {name}: no data")
            continue
        recs = load(path)
        if len(recs) < 3:
            L.append(f"## {name}: {len(recs)} complete cases; not analysed")
            continue
        l, j = model_section(name, recs, name == a.primary)
        L += l
        JJ[name] = j
        L.append("**Reading (" + name + "):** " + " ".join(reading(j)))
        L.append("")
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w").write("\n".join(L) + "\n")
    json.dump(JJ, open(a.out.replace(".md", ".json"), "w"), indent=1)
    print("\n".join(L))


if __name__ == "__main__":
    main()
