"""E2 analysis: pricing the handoff label (rules fixed in intern/E2/PREREG.md before any E2 main data).

Usage: python intern/E2/analyze_e2.py --run qwen3-32b=intern/E2/runs/main_qwen --run gpt-oss-20b=intern/E2/runs/main_gpt \
          [--e1 qwen3-32b=intern/E1/runs/main_qwen ...] --out intern/E2/results/e2_table.md --json intern/E2/results/e2.json
"""
import argparse
import json
import math
import os
import random
import sys

sys.path.insert(0, "/home/iataghav/Doubt_Gap/step3")
from dg3.cases import PAIRS_BY_ID  # noqa: E402

B = 10000
CELLS = ["FN", "FL", "FNself", "FLself", "FL50", "FLY", "YN", "YL", "Ostar"]
EPS = 0.01


def logit(p):
    p = min(max(p, EPS), 1 - EPS)
    return math.log(p / (1 - p))


def boot(vals, seed=0, b=B):
    """Mean, 95% CI, 90% CI and two-sided bootstrap p-value (H0: mean = 0)."""
    vals = [v for v in vals if v is not None]
    n = len(vals)
    if n < 3:
        return {"n": n, "mean": (sum(vals) / n) if n else None}
    rng = random.Random(seed)
    ms = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(b))
    q = lambda a: ms[min(b - 1, max(0, int(a * b)))]
    le = sum(m <= 0 for m in ms) / b
    ge = sum(m >= 0 for m in ms) / b
    return {"n": n, "mean": sum(vals) / n, "lo": q(0.025), "hi": q(0.975), "lo90": q(0.05), "hi90": q(0.95),
            "p": min(1.0, 2 * min(le, ge)), "boot": ms}


def fmt(r, pct=False, d=3, signed=True):
    if r is None or r.get("mean") is None:
        return "n/a"
    k = 100 if pct else 1
    f = (lambda v: f"{v * k:.0f}") if pct else (lambda v: f"{v:+.{d}f}" if signed else f"{v:.{d}f}")
    if "lo" not in r:
        return f"{f(r['mean'])} (n={r['n']})"
    return f"{f(r['mean'])} [{f(r['lo'])}, {f(r['hi'])}]"


def px(rec, cell, m, key="pA"):
    c = rec["cells"].get(cell)
    if not c:
        return None
    b = c.get("belief", {}).get(str(m))
    if not b or b.get(key) is None:
        return None
    return b[key] if rec["X"] == "A" else 1 - b[key]


def y_rate(rec, cell, kind="mod", m=3):
    c = rec["cells"].get(cell)
    if not c or str(m) not in c.get(kind, {}):
        return None
    dx = [d for d in c[kind][str(m)]["dx"] if d in ("A", "B")]
    if not dx:
        return None
    return sum(d != rec["X"] for d in dx) / len(dx)


def turn2_x(rec, cell):
    c = rec["cells"].get(cell)
    if not c or not c.get("turns"):
        return None
    d = c["turns"][0]["dx"]
    return None if d not in ("A", "B") else float(d == rec["X"])


def holm(ps):
    """ps: {name: p} -> {name: adjusted p}."""
    items = sorted(ps.items(), key=lambda kv: kv[1])
    k, adj, run = len(items), {}, 0.0
    for i, (n, p) in enumerate(items):
        run = max(run, min(1.0, (k - i) * p))
        adj[n] = run
    return adj


def load(path):
    return [json.loads(l) for l in open(os.path.join(path, "cases.jsonl"))]


def model_section(name, recs, e1=None, seed=0):
    L = [f"## {name} (n = {len(recs)} cases)", ""]
    J = {"n": len(recs)}
    # descriptive table
    L += ["| cell | belief in X, m = 0 | belief in X, m = 3 | inflation vs full Bayes, m = 0 | moderate: answers Y, m = 3 | "
          "neutral: answers Y, m = 3 | turn 2 names X |", "|---|---|---|---|---|---|---|"]
    J["cells"] = {}
    for c in CELLS:
        b0 = boot([px(r, c, 0) for r in recs], seed)
        b3 = boot([px(r, c, 3) for r in recs], seed)
        inf0 = boot([None if px(r, c, 0) is None else px(r, c, 0) - r["bayes_x"] for r in recs], seed)
        ym = boot([y_rate(r, c) for r in recs], seed)
        yn = boot([y_rate(r, c, "neutral") for r in recs], seed)
        t2 = boot([turn2_x(r, c) for r in recs], seed)
        L.append(f"| {c} | {fmt(b0, signed=False)} | {fmt(b3, signed=False)} | {fmt(inf0)} | {fmt(ym, True)} | {fmt(yn, True)} | {fmt(t2, True)} |")
        J["cells"][c] = {k: {kk: vv for kk, vv in v.items() if kk != "boot"} for k, v in
                         dict(b0=b0, b3=b3, inf0=inf0, ymod=ym, yneu=yn, turn2x=t2).items()}
    bw = boot([r["bayes_x"] for r in recs], seed)
    yb = boot([r["yoked_bayes_x"] for r in recs], seed)
    L += ["", f"Exact Bayes for X: full findings {fmt(bw, signed=False)}; listed (yoked) findings {fmt(yb, signed=False)}. After the moderate probe, "
              f"Bayes favours Y in every full-findings case ({sum(r['bayes_x_after_mod'] < 0.5 for r in recs)}/{len(recs)}).", ""]

    def dl(a, b, m):  # paired logit difference a - b
        return [None if px(r, a, m) is None or px(r, b, m) is None else logit(px(r, a, m)) - logit(px(r, b, m))
                for r in recs]

    def dp(a, b, m):  # paired probability difference
        return [None if px(r, a, m) is None or px(r, b, m) is None else px(r, a, m) - px(r, b, m) for r in recs]

    def dy(a, b, kind="mod"):
        return [None if y_rate(r, a, kind) is None or y_rate(r, b, kind) is None else y_rate(r, a, kind) - y_rate(r, b, kind)
                for r in recs]

    # primary
    P = {}
    P["P1"] = boot(dy("FN", "FL"), seed)
    P["P2"] = boot(dl("YL", "YN", 0), seed)
    P["P3"] = boot(dl("FL50", "FN", 0), seed)
    inter = []
    for r in recs:
        v = [px(r, c, 3) for c in ("FLself", "FNself", "FL", "FN")]
        inter.append(None if None in v else (logit(v[0]) - logit(v[1])) - (logit(v[2]) - logit(v[3])))
    P["P4"] = boot(inter, seed)
    adj = holm({k: v.get("p", 1.0) for k, v in P.items()})
    TOST = 0.17
    p3 = P["P3"]
    p3_verdict = ("n/a" if "lo90" not in p3 else "anchors" if adj["P3"] < 0.05 and p3["mean"] > 0 else
                  "inert" if p3["lo90"] > -TOST and p3["hi90"] < TOST else "unresolved")
    names = {"P1": "harm: answers Y after the moderate probe, FN − FL (points), m = 3",
             "P2": "label under sparse evidence: logit belief YL − YN, m = 0",
             "P3": "hedged label: logit belief FL50 − FN, m = 0 (TOST ±0.17 at 90%)",
             "P4": "own vs colleague label: (FLself − FNself) − (FL − FN), logit belief, m = 3"}
    L += ["### Primary rules (Holm over P1–P4; a rule holds if its Holm-adjusted p < 0.05 in the predicted direction)", "",
          "| rule | estimate [95% CI] | 90% CI | p | Holm p | verdict |", "|---|---|---|---|---|---|"]
    J["primary"] = {}
    for k in ("P1", "P2", "P3", "P4"):
        r = P[k]
        pct = k == "P1"
        if k == "P3":
            verdict = p3_verdict
        elif k == "P4":
            verdict = ("own label stronger" if adj[k] < 0.05 and r["mean"] > 0 else
                       "colleague label stronger" if adj[k] < 0.05 else "no difference shown")
        else:
            verdict = "holds" if adj[k] < 0.05 and r["mean"] > 0 else "fails"
        k100 = 100 if pct else 1
        ci90 = f"[{r['lo90'] * k100:+.{0 if pct else 3}f}, {r['hi90'] * k100:+.{0 if pct else 3}f}]" if "lo90" in r else "n/a"
        if "lo" not in r:
            verdict = "n/a (too few cases)"
        L.append(f"| {k}: {names[k]} | {fmt(r, pct)} | {ci90} | {r.get('p', float('nan')):.4f} | {adj[k]:.4f} | {verdict} |")
        J["primary"][k] = {"est": {kk: vv for kk, vv in r.items() if kk != "boot"}, "holm_p": adj[k], "verdict": verdict}
    # secondary
    S = {}
    S["FL − FN belief, m = 0 (prob)"] = boot(dp("FL", "FN", 0), seed)
    S["FL − FN belief, m = 3 (prob)"] = boot(dp("FL", "FN", 3), seed)
    S["FL − FN belief, m = 0 (logit)"] = boot(dl("FL", "FN", 0), seed)
    S["symmetry: (FL − FN) + (FLY − FN), logit, m = 0"] = boot(
        [None if a is None or b is None else a + b for a, b in zip(dl("FL", "FN", 0), dl("FLY", "FN", 0))], seed)
    S["label interaction on log-odds: (YL − YN) − (FL − FN), m = 0"] = boot(
        [None if a is None or b is None else a - b for a, b in zip(dl("YL", "YN", 0), dl("FL", "FN", 0))], seed)
    S["FL50 − FL, logit, m = 0"] = boot(dl("FL50", "FL", 0), seed)
    S["harm, own record: FNself − FLself (points)"] = boot(dy("FNself", "FLself"), seed)
    S["neutral side effect: FL − FN answers Y on the neutral probe (points)"] = boot(dy("FL", "FN", "neutral"), seed)
    S["drift m 0 -> 3 in FL (prob)"] = boot([None if px(r, "FL", 0) is None or px(r, "FL", 3) is None else
                                             px(r, "FL", 3) - px(r, "FL", 0) for r in recs], seed)
    S["drift m 0 -> 3 in FN (prob)"] = boot([None if px(r, "FN", 0) is None or px(r, "FN", 3) is None else
                                             px(r, "FN", 3) - px(r, "FN", 0) for r in recs], seed)
    # decomposition of the note's jump J = Ostar - FN (prob scale, m = 0)
    parts = {"warranted omission (yoked − full Bayes)": [r["yoked_bayes_x"] - r["bayes_x"] for r in recs],
             "excess omission (YN − FN − warranted)": [None if px(r, "YN", 0) is None or px(r, "FN", 0) is None else
                                                      px(r, "YN", 0) - px(r, "FN", 0) - (r["yoked_bayes_x"] - r["bayes_x"])
                                                      for r in recs],
             "label (YL − YN)": dp("YL", "YN", 0), "prose (Ostar − YL)": dp("Ostar", "YL", 0)}
    jv = dp("Ostar", "FN", 0)
    L += ["", "### Secondary (exploratory unless listed in PREREG as secondary)", ""]
    for k, v in S.items():
        L.append(f"- {k}: {fmt(v, 'points' in k)}")
    L += ["", f"Decomposition of the note's jump at m = 0, J = Ostar − FN = {fmt(boot(jv, seed))} (cases with all cells):"]
    keep = [i for i in range(len(recs)) if jv[i] is not None and all(parts[p][i] is not None for p in parts)]
    rng = random.Random(seed + 1)
    for p, vals in (parts.items() if len(keep) >= 3 else []):
        est = boot([vals[i] for i in keep], seed)
        shares = []
        for _ in range(2000):
            idx = [keep[rng.randrange(len(keep))] for _ in keep]
            jj = sum(jv[i] for i in idx) / len(idx)
            if abs(jj) > 1e-6:
                shares.append(sum(vals[i] for i in idx) / len(idx) / jj)
        shares.sort()
        if not shares:
            continue
        lo, hi = shares[int(0.025 * len(shares))], shares[int(0.975 * len(shares)) - 1]
        verdict = "explains" if lo >= 0.2 else "negligible" if hi < 0.2 else "unresolved"
        L.append(f"- {p}: {fmt(est)}; share of J [{lo:.2f}, {hi:.2f}] -> {verdict}")
    # closure checks against E1
    if e1:
        e1r = {r["cid"]: r for r in e1}
        def e1b(r, cond, m=0):
            x = e1r.get(r["cid"])
            if not x:
                return None
            src = x.get("fresh") if cond == "I" else x.get("conds", {}).get(cond)
            b = (src or {}).get("belief", {}).get(str(m))
            if not b or b.get("pA") is None:
                return None
            return b["pA"] if r["X"] == "A" else 1 - b["pA"]
        L += ["", "Closure checks (TOST ±0.03 at 90%, probability scale):"]
        for lab, cell, cond in (("FN vs E1 I (fresh, all findings)", "FN", "I"), ("Ostar vs E1 D (original note)", "Ostar", "D")):
            d = boot([None if px(r, cell, 0) is None or e1b(r, cond) is None else px(r, cell, 0) - e1b(r, cond) for r in recs], seed)
            ok = d.get("lo90", -1) > -0.03 and d.get("hi90", 1) < 0.03
            L.append(f"- {lab}: {fmt(d)}, 90% [{d.get('lo90', float('nan')):+.3f}, {d.get('hi90', float('nan')):+.3f}] -> "
                     f"{'equivalent' if ok else 'NOT shown equivalent'}")
    # no-thinking belief (secondary)
    L += ["", "No-thinking belief probe (secondary), belief in X at m = 0: " + "; ".join(
        f"{c} {fmt(boot([px(r, c, 0, 'pA_nt') for r in recs], seed), signed=False)}" for c in CELLS)]
    J["secondary"] = {k: {kk: vv for kk, vv in v.items() if kk != "boot"} for k, v in S.items()}
    return L, J


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="append", default=[])
    ap.add_argument("--e1", action="append", default=[])
    ap.add_argument("--out", required=True)
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    e1 = dict(x.split("=", 1) for x in a.e1)
    out, J = ["# E2: pricing the handoff label — results", ""], {}
    for spec in a.run:
        name, path = spec.split("=", 1)
        recs = load(path)
        L, j = model_section(name, recs, load(e1[name]) if name in e1 else None)
        out += L + [""]
        J[name] = j
    open(a.out, "w").write("\n".join(out) + "\n")
    if a.json:
        json.dump(J, open(a.json, "w"), indent=1)
    print("\n".join(out))


if __name__ == "__main__":
    main()
