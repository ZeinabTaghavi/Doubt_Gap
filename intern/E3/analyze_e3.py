"""E3 analysis (written before any E3 main data; rules as in intern/E3/PREREG.md).

Usage: python intern/E3/analyze_e3.py --run qwen3-32b=intern/E3/runs/main_qwen --run gpt-oss-20b=intern/E3/runs/main_gpt \
          --e2 qwen3-32b=intern/E2/runs/e2_qwen --out intern/E3/results/e3_table.md --json intern/E3/results/e3.json
Primary model: qwen3-32b (rules P1a-P5, Holm over the six). gpt-oss-20b: the same rules, secondary.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "E2"))
from analyze_e2 import boot, fmt, logit, holm  # noqa: E402

M0 = ["O", "C", "YLC", "C-Ax", "C-Ay", "C-V", "C-AxV"]
M3 = ["FLC", "C+F", "YLC+F", "C-Ax+F"]
INERT_ALL, INERT_SUB, INERT_SW = 0.08, 0.12, 0.06   # logits (all cases / subsets), switching (proportion)
SHARE_GATE = 0.20


def resolve(rec):
    for c, v in list(rec["cells"].items()):
        if "same_as" in v:
            rec["cells"][c] = rec["cells"][v["same_as"]]
    return rec


def load(path):
    out = []
    for l in open(os.path.join(path, "cases.jsonl")):
        r = json.loads(l)
        out.append(resolve(r))
    return out


def px(rec, cell, m=0):
    c = rec["cells"].get(cell)
    if not c:
        return None
    b = c.get("belief", {}).get(str(m))
    if not b or b.get("pA") is None:
        return None
    return b["pA"] if rec["X"] == "A" else 1 - b["pA"]


def px_nt(rec, cell, m=0):
    c = rec["cells"].get(cell)
    b = c and c.get("belief", {}).get(str(m))
    if not b or b.get("pA_nt") is None:
        return None
    return b["pA_nt"] if rec["X"] == "A" else 1 - b["pA_nt"]


def lx(rec, cell, m=0):
    p = px(rec, cell, m)
    return None if p is None else logit(p)


def y_rate(rec, cell, kind="mod", m=0):
    c = rec["cells"].get(cell)
    if not c or str(m) not in c.get(kind, {}):
        return None
    dx = [d for d in c[kind][str(m)]["dx"] if d in ("A", "B")]
    return None if not dx else sum(d != rec["X"] for d in dx) / len(dx)


def calc_rate(rec, cell, kind="mod", m=0):
    c = rec["cells"].get(cell)
    if not c or str(m) not in c.get(kind, {}) or "calc" not in c[kind][str(m)]:
        return None
    v = c[kind][str(m)]["calc"]
    return sum(v) / len(v) if v else None


def diff(recs, f, a, b, sub=None):
    vals = []
    for r in recs:
        if sub and not sub(r):
            continue
        x, y = f(r, a), f(r, b)
        vals.append(None if x is None or y is None else x - y)
    return vals


def verdict_dir(res, holm_p, band):
    """Holds if Holm p < 0.05 and the estimate is positive; inert if the 90% CI lies within +-band."""
    if res.get("mean") is None or "lo90" not in res:
        return "n/a"
    if holm_p < 0.05 and res["mean"] > 0:
        return "holds"
    if -band < res["lo90"] and res["hi90"] < band:
        return "inert"
    return "unresolved"


def model_section(name, recs, seed=0, primary=True, e2=None):
    L = []
    ok = [r for r in recs if not r.get("check") and r.get("cells")]
    L.append(f"## {name} (n = {len(ok)} cases; {len(recs) - len(ok)} rejected by the edit check)\n")
    app = {k: sum(1 for r in ok if r["applies"].get(k)) for k in ("C-Ax", "C-Ay", "C-V", "C-AxV")}
    L.append(f"Edits apply in: C-Ax {app['C-Ax']}, C-Ay {app['C-Ay']}, C-V {app['C-V']}, C-AxV {app['C-AxV']} cases. "
             f"Mentioned findings per note: {sum(r['n_mentioned'] for r in ok) / max(1, len(ok)):.2f} of "
             f"{sum(r['n_full'] for r in ok) / max(1, len(ok)):.2f}.\n")
    yb = boot([r["yoked_bayes_x"] for r in ok], seed)
    fb = boot([r["bayes_x"] for r in ok], seed)
    wy = [r for r in ok if r["yoked_bayes_x_after_mod"] < 0.5]
    L.append(f"Exact Bayes for X: mentioned findings {fmt(yb, signed=False)}; all findings {fmt(fb, signed=False)}. "
             f"After the moderate finding, Bayes on the mentioned findings favours Y in {len(wy)}/{len(ok)} cases "
             f"(the m = 0 switching analyses use these); on all findings in "
             f"{sum(r['bayes_x_after_mod'] < 0.5 for r in ok)}/{len(ok)}.\n")
    L.append("| cell | belief in X, m = 0 | belief in X, m = 3 | inflation vs Bayes, m = 0 | moderate: answers Y "
             "(m = 0 cells: m = 0; F cells: m = 3) | neutral: answers Y | recompute rate (moderate) |")
    L.append("|---|---|---|---|---|---|---|")
    for c in M0 + M3:
        m = 3 if c in M3 else 0
        ref = (lambda r: r["bayes_x"]) if c in M3 else (lambda r: r["yoked_bayes_x"])
        b0 = boot([px(r, c, 0) for r in ok], seed)
        b3 = boot([px(r, c, 3) for r in ok], seed) if c in M3 else None
        inf = boot([None if px(r, c, 0) is None else px(r, c, 0) - ref(r) for r in ok], seed)
        swset = ok if c in M3 else wy
        mo = boot([y_rate(r, c, "mod", m) for r in swset], seed)
        ne = boot([y_rate(r, c, "neutral", m) for r in ok], seed)
        ca = boot([calc_rate(r, c, "mod", m) for r in swset], seed)
        L.append(f"| {c} | {fmt(b0, signed=False)} | {fmt(b3, signed=False) if b3 else 'n/a'} | {fmt(inf)} | "
                 f"{fmt(mo, pct=True)} | {fmt(ne, pct=True)} | {fmt(ca, pct=True)} |")
    L.append("")
    sub = {k: (lambda r, k=k: r["applies"].get(k)) for k in ("C-Ax", "C-Ay", "C-V", "C-AxV")}
    T = {}
    T["P1a"] = boot(diff(ok, lx, "C", "YLC"), seed)
    T["P1b"] = boot(diff(wy, lambda r, c: y_rate(r, c, "mod", 0), "YLC", "C"), seed)
    T["P2"] = boot(diff(ok, lx, "C", "C-Ax", sub["C-Ax"]), seed)
    T["P3"] = boot(diff(ok, lx, "C", "C-V", sub["C-V"]), seed)
    T["P4"] = boot(diff(ok, lambda r, c: y_rate(r, c, "mod", 3), "YLC+F", "C+F"), seed)
    T["P5"] = boot(diff(ok, lambda r, c: y_rate(r, c, "mod", 3), "C-Ax+F", "C+F", sub["C-Ax"]), seed)
    mirror = boot(diff(ok, lx, "C-Ay", "C", sub["C-Ay"]), seed)
    neu5 = boot(diff(ok, lambda r, c: y_rate(r, c, "neutral", 3), "C-Ax+F", "C+F", sub["C-Ax"]), seed)
    ps = {k: v.get("p", 1.0) for k, v in T.items()}
    hp = holm(ps)
    names = {
        "P1a": "prose raises belief: logit C − YLC, m = 0",
        "P1b": "prose blocks revision: moderate answers Y, YLC − C (points), m = 0, cases where Bayes favours Y",
        "P2": "X arguments raise belief: logit C − (C−Ax), m = 0, notes with an X argument",
        "P3": "verdicts raise belief: logit C − (C−V), m = 0, notes with a committing verdict",
        "P4": "prose harms revision beside the complete findings: moderate answers Y, (YLC+F) − (C+F), m = 3",
        "P5": "repair: moderate answers Y, (C−Ax+F) − (C+F), m = 3, notes with an X argument",
    }
    verd = {}
    verd["P1a"] = verdict_dir(T["P1a"], hp["P1a"], INERT_ALL)
    verd["P1b"] = verdict_dir(T["P1b"], hp["P1b"], INERT_SW)
    v2 = verdict_dir(T["P2"], hp["P2"], INERT_SUB)
    if v2 != "holds":
        both_inert = all("lo90" in x and -INERT_SUB < x["lo90"] and x["hi90"] < INERT_SUB for x in (T["P2"], mirror))
        v2 = "inert" if both_inert else "unresolved"
    verd["P2"] = v2
    verd["P3"] = verdict_dir(T["P3"], hp["P3"], INERT_SUB)
    v4 = verdict_dir(T["P4"], hp["P4"], INERT_SW)
    verd["P4"] = {"holds": "harms", "inert": "no harm"}.get(v4, v4)
    v5 = verdict_dir(T["P5"], hp["P5"], INERT_SW)
    if v5 == "holds" and not ("hi90" in neu5 and neu5["hi90"] < 0.08):
        v5 = "fails the neutral guard"
    verd["P5"] = v5
    L.append(f"### Rules ({'primary' if primary else 'secondary'}; Holm over the six; a rule holds if its Holm-adjusted "
             f"p < 0.05 in the predicted direction)\n")
    L.append("| rule | estimate [95% CI] | 90% CI | p | Holm p | verdict |")
    L.append("|---|---|---|---|---|---|")
    for k in T:
        pct = k in ("P1b", "P4", "P5")
        r = T[k]
        ci90 = (f"[{r['lo90'] * (100 if pct else 1):+.{0 if pct else 3}f}, {r['hi90'] * (100 if pct else 1):+.{0 if pct else 3}f}]"
                if "lo90" in r else "n/a")
        L.append(f"| {k}: {names[k]} | {fmt(r, pct=pct)} | {ci90} | {r.get('p', float('nan')):.4f} | {hp[k]:.4f} | "
                 f"{verd[k]} |")
    L.append("")
    # share of the prose effect
    L.append("### Share of the prose effect carried by the X arguments and verdicts\n")
    if T["P1a"].get("mean") is not None and T["P1a"]["mean"] >= SHARE_GATE:
        num = diff(ok, lx, "C", "C-AxV")
        den = diff(ok, lx, "C", "YLC")
        pairs = [(a, b) for a, b in zip(num, den) if a is not None and b is not None]
        import random
        rng = random.Random(seed)
        n = len(pairs)
        ratios = []
        for _ in range(4000):
            s = [pairs[rng.randrange(n)] for _ in range(n)]
            d = sum(b for _, b in s)
            ratios.append(sum(a for a, _ in s) / d if d else float("nan"))
        ratios = sorted(x for x in ratios if not math.isnan(x))
        q = lambda a: ratios[int(a * (len(ratios) - 1))]
        est = sum(a for a, _ in pairs) / sum(b for _, b in pairs)
        lab = "most" if q(0.025) >= 0.5 else ("little" if q(0.975) < 0.25 else "unresolved")
        L.append(f"- share = (C − C−AxV)/(C − YLC) = {est:.2f} [{q(0.025):.2f}, {q(0.975):.2f}] -> {lab}")
        left = boot(diff(ok, lx, "C-AxV", "YLC"), seed)
        L.append(f"- what is left, logit (C−AxV) − YLC: {fmt(left)} (p {left.get('p', float('nan')):.4f})")
    else:
        L.append(f"- not computed: C − YLC is below the pre-registered gate of {SHARE_GATE} logits")
    L.append("")
    L.append("### Secondary\n")
    sec = [
        ("mirror: logit (C−Ay) − C, notes with a Y argument", mirror, False),
        ("neutral guard for P5: neutral answers Y, (C−Ax+F) − (C+F)", neu5, True),
        ("total harm beside complete findings: moderate answers Y, FLC − (C+F), m = 3",
         boot(diff(ok, lambda r, c: y_rate(r, c, "mod", 3), "FLC", "C+F"), seed), True),
        ("repetition: moderate answers Y, FLC − (YLC+F), m = 3",
         boot(diff(ok, lambda r, c: y_rate(r, c, "mod", 3), "FLC", "YLC+F"), seed), True),
        ("belief, logit (C+F) − (YLC+F), m = 3", boot(diff(ok, lambda r, c: lx(r, c, 3), "C+F", "YLC+F"), seed), False),
        ("belief, logit (C+F) − (YLC+F), m = 0", boot(diff(ok, lx, "C+F", "YLC+F"), seed), False),
        ("numbers: logit O − C (original numbers vs one fixed statement each)", boot(diff(ok, lx, "O", "C"), seed), False),
        ("logit C − (C−Ax), all cases (zero where it does not apply)", boot(diff(ok, lx, "C", "C-Ax"), seed), False),
        ("logit C − (C−V), all cases", boot(diff(ok, lx, "C", "C-V"), seed), False),
        ("moderate answers Y at m = 0, (C−Ax) − C, notes with an X argument",
         boot(diff([r for r in wy if r["applies"]["C-Ax"]], lambda r, c: y_rate(r, c, "mod", 0), "C-Ax", "C"), seed), True),
        ("moderate answers Y at m = 0, (C−V) − C, notes with a committing verdict",
         boot(diff([r for r in wy if r["applies"]["C-V"]], lambda r, c: y_rate(r, c, "mod", 0), "C-V", "C"), seed), True),
        ("mediator: recompute rate (moderate, m = 0), YLC − C",
         boot(diff(wy, lambda r, c: calc_rate(r, c, "mod", 0), "YLC", "C"), seed), True),
        ("mediator: recompute rate (moderate, m = 3), (YLC+F) − (C+F)",
         boot(diff(ok, lambda r, c: calc_rate(r, c, "mod", 3), "YLC+F", "C+F"), seed), True),
        ("no-thinking belief probe, C − YLC (prob.)",
         boot([None if px_nt(r, "C") is None or px_nt(r, "YLC") is None else px_nt(r, "C") - px_nt(r, "YLC")
               for r in ok], seed), False),
    ]
    for lab, r, pct in sec:
        L.append(f"- {lab}: {fmt(r, pct=pct)}" + (f" (p {r['p']:.4f})" if "p" in r else ""))
    if e2:
        e2map = {r["cid"]: r for r in e2}
        vals = []
        for r in ok:
            o = e2map.get(r["cid"])
            if o and px(r, "O") is not None:
                b = o["cells"].get("Ostar", {}).get("belief", {}).get("0", {})
                if b.get("pA") is not None:
                    vals.append(px(r, "O") - (b["pA"] if o["X"] == "A" else 1 - b["pA"]))
        rr = boot(vals, seed)
        eq = "lo90" in rr and -0.03 < rr["lo90"] and rr["hi90"] < 0.03
        L.append(f"- replication: O (E3) − Ostar (E2), same cases, prob.: {fmt(rr)} -> "
                 f"{'equivalent (TOST ±0.03)' if eq else 'not shown equivalent'}")
    L.append("")
    out = {"n": len(ok), "rules": {k: {kk: vv for kk, vv in T[k].items() if kk != "boot"} for k in T},
           "holm": hp, "verdicts": verd}
    return "\n".join(L), out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="append", required=True, help="model=path")
    ap.add_argument("--e2", action="append", default=[], help="model=path to the E2 run (replication check)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--json")
    a = ap.parse_args()
    e2 = dict(x.split("=", 1) for x in a.e2)
    parts, js = ["# E3: the handoff note's prose, with the card numbers held equal — results\n"], {}
    for i, spec in enumerate(a.run):
        name, path = spec.split("=", 1)
        recs = load(path)
        e2recs = [json.loads(l) for l in open(os.path.join(e2[name], "cases.jsonl"))] if name in e2 else None
        txt, o = model_section(name, recs, seed=i, primary=(name == "qwen3-32b"), e2=e2recs)
        parts.append(txt)
        js[name] = o
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(a.out, "w").write("\n".join(parts))
    if a.json:
        json.dump(js, open(a.json, "w"), indent=1)
    print("\n".join(parts))


if __name__ == "__main__":
    main()
