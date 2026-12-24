"""E4 analysis (rules frozen in intern/E4/PREREG.md).

Usage: python intern/E4/analyze_e4.py --run qwen3-32b=intern/E4/runs/e4_qwen --run gpt-oss-20b=intern/E4/runs/e4_gpt \
          --primary qwen3-32b --out intern/E4/results/e4_table.md
"""
from __future__ import annotations

import argparse
import json
import math
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "E2"))
from analyze_e2 import boot, fmt, logit, holm, B  # noqa: E402

CELLS = ["plain", "placebo", "conf", "evid", "full", "carry"]
WRITTEN = ["plain", "placebo", "conf", "evid"]
PRIMARY = ["plain", "placebo", "conf", "evid", "full"]
NI_MARGIN = 0.10      # non-inferiority margin for P4/P5 (moderate Y rate)
GUARD = 0.08          # neutral guard: 90% upper bound of (neutral Y rate cell - full) must be below this
ALPHA = 0.025         # one-sided, after Holm over P1-P5
LOG2 = math.log(2)


def load(path):
    recs = [json.loads(l) for l in open(os.path.join(path, "cases.jsonl"))]
    return [r for r in recs if r.get("valid") and all(c in r.get("cells", {}) for c in PRIMARY)]


def yrate(r, cell, kind):
    c = r["cells"].get(cell)
    if not c or "3" not in c.get(kind, {}):
        return None
    dx = [d for d in c[kind]["3"]["dx"] if d in ("A", "B")]
    return None if not dx else sum(d != r["X"] for d in dx) / len(dx)


def bx(r, cell, which="belief", m="3", key="pA"):
    c = r["cells"].get(cell)
    if not c:
        return None
    b = c.get(which, {}).get(m)
    if not b or b.get(key) is None:
        return None
    return b[key] if r["X"] == "A" else 1 - b[key]


def one_sided_p(res, shift=0.0):
    """Bootstrap one-sided p for H0: mean <= -shift (shift = margin for non-inferiority, 0 for superiority)."""
    if "boot" not in res:
        return 1.0
    return max(1.0 / B, sum(m + shift <= 0 for m in res["boot"]) / len(res["boot"]))


def paired(recs, f):
    return [f(r) for r in recs]


def diff(recs, a, b, kind="mod"):
    out = []
    for r in recs:
        x, y = yrate(r, a, kind), yrate(r, b, kind)
        out.append(None if x is None or y is None else x - y)
    return out


def disc(r, cell):
    m, n = yrate(r, cell, "mod"), yrate(r, cell, "neutral")
    return None if m is None or n is None else m - n


def model_section(name, recs, primary, seed=0):
    L = [f"## {name} (n = {len(recs)} valid cases with all primary cells)" + ("" if primary else " — secondary reader/writer, no outcome rule"), ""]
    # ---- per-cell table
    L += ["| cell | n | belief X m=0 | belief X m=3 | inflation m=3 | belief X after moderate | moderate switching | neutral switching | Bayes-warranted (moderate / neutral) |",
          "|---|---|---|---|---|---|---|---|---|"]
    warr_neu = sum(r["bayes_x"] < 0.5 for r in recs) / len(recs)
    warr_mod = sum(r["bayes_x_after_mod"] < 0.5 for r in recs) / len(recs)
    cells = [c for c in CELLS if any(c in r["cells"] for r in recs)]
    for c in cells:
        rs = [r for r in recs if c in r["cells"]]
        b0 = boot([bx(r, c, m="0") for r in rs], seed)
        b3 = boot([bx(r, c, m="3") for r in rs], seed)
        inf3 = boot([None if bx(r, c, m="3") is None else bx(r, c, m="3") - r["bayes_x"] for r in rs], seed)
        bm = boot([bx(r, c, "belief_mod", "3") for r in rs], seed)
        ym = boot([yrate(r, c, "mod") for r in rs], seed)
        yn = boot([yrate(r, c, "neutral") for r in rs], seed)
        L.append(f"| {c} | {len(rs)} | {fmt(b0, signed=False)} | {fmt(b3, signed=False)} | {fmt(inf3)} | {fmt(bm, signed=False)} | "
                 f"{fmt(ym, pct=True)} | {fmt(yn, pct=True)} | {warr_mod * 100:.0f} / {warr_neu * 100:.0f} |")
    L += ["", f"Exact Bayes (mean belief in X): {st.mean(r['bayes_x'] for r in recs):.3f} at m = 0 and 3; "
          f"{st.mean(r['bayes_x_after_mod'] for r in recs):.3f} after the moderate finding.", ""]
    # ---- pre-registered rules
    res = {
        "P1": ("full - plain, moderate switching (> 0)", boot(diff(recs, "full", "plain"), seed), 0.0, None),
        "P2": ("conf - placebo, moderate switching (> 0)", boot(diff(recs, "conf", "placebo"), seed), 0.0, "conf"),
        "P3": ("evid - placebo, moderate switching (> 0)", boot(diff(recs, "evid", "placebo"), seed), 0.0, "evid"),
        "P4": ("conf - full, moderate switching (> -10 points)", boot(diff(recs, "conf", "full"), seed), NI_MARGIN, "conf"),
        "P5": ("evid - full, moderate switching (> -10 points)", boot(diff(recs, "evid", "full"), seed), NI_MARGIN, "evid"),
    }
    guards = {c: boot(diff(recs, c, "full", "neutral"), seed) for c in ("conf", "evid")}
    ps = {k: one_sided_p(v[1], v[2]) for k, v in res.items()}
    adj = holm(ps)
    verdict = {}
    L += ["### Pre-registered rules" + ("" if primary else " (computed for comparison; not decisions)"), "",
          "| rule | contrast | estimate [95% CI] (points) | one-sided p | Holm p | neutral guard (cell - full, 90% upper) | holds |",
          "|---|---|---|---|---|---|---|"]
    for k, (lab, r, shift, gcell) in res.items():
        g_ok = True
        gtxt = "-"
        if gcell:
            g = guards[gcell]
            g_ok = g.get("hi90") is not None and g["hi90"] < GUARD
            gtxt = (f"{g['mean'] * 100:+.0f}, upper {g['hi90'] * 100:+.0f} ({'ok' if g_ok else 'FAILS'})" if "hi90" in g
                    else "n/a (FAILS)")
        holds = adj[k] < ALPHA and g_ok
        verdict[k] = holds
        L.append(f"| {k} | {lab} | {fmt(r, pct=True)} | {ps[k]:.4f} | {adj[k]:.4f} | {gtxt} | {'yes' if holds else 'no'} |")
    L.append("")
    if primary:
        L += ["**Reading (pre-registered):**", ""]
        if not verdict["P1"]:
            L.append("- P1 fails: a written plain note costs no warranted revision relative to the full record; P2-P5 are "
                     "reported but not read as repair.")
        else:
            L.append("- P1 holds: a plain written note blocks warranted revision relative to the full record.")
            for c, ps_, pn in (("conf", "P2", "P4"), ("evid", "P3", "P5")):
                s = f"- {c}: " + ("its content helps (beats the placebo prompt)" if verdict[ps_] else "does not beat the placebo prompt")
                s += "; " + ("it matches the full record (within 10 points)" if verdict[pn] else "it is not shown to match the full record")
                L.append(s + ".")
        L.append("")
    # ---- secondary
    L += ["### Secondary (pre-registered, no decision)", "",
          "| contrast | moderate switching (points) | neutral switching (points) | discrimination (moderate - neutral) | belief X at m=3 | logit error after moderate |",
          "|---|---|---|---|---|---|"]
    pairs = [("placebo", "plain"), ("conf", "plain"), ("evid", "plain"), ("carry", "plain"), ("conf", "carry"),
             ("evid", "carry"), ("full", "plain"), ("conf", "full"), ("evid", "full"), ("conf", "evid")]
    for a, b in pairs:
        if a not in cells or b not in cells:
            continue
        rs = [r for r in recs if a in r["cells"] and b in r["cells"]]
        dm = boot(diff(rs, a, b, "mod"), seed)
        dn = boot(diff(rs, a, b, "neutral"), seed)
        dd = boot([None if disc(r, a) is None or disc(r, b) is None else disc(r, a) - disc(r, b) for r in rs], seed)
        db = boot([None if bx(r, a) is None or bx(r, b) is None else bx(r, a) - bx(r, b) for r in rs], seed)
        err = lambda r, c: (None if bx(r, c, "belief_mod", "3") is None
                            else logit(bx(r, c, "belief_mod", "3")) - logit(r["bayes_x_after_mod"]))
        de = boot([None if err(r, a) is None or err(r, b) is None else err(r, a) - err(r, b) for r in rs], seed)
        L.append(f"| {a} - {b} | {fmt(dm, pct=True)} | {fmt(dn, pct=True)} | {fmt(dd, pct=True)} | {fmt(db)} | {fmt(de)} |")
    L.append("")
    # belief update after the moderate finding vs the exact log 2
    L += ["Belief update after the moderate finding (logit belief after it minus logit belief at m = 3; exact = "
          f"{LOG2:.3f}), and logit error after it (belief vs exact Bayes):", ""]
    for c in cells:
        rs = [r for r in recs if c in r["cells"]]
        up = boot([None if bx(r, c, "belief_mod", "3") is None or bx(r, c) is None
                   else logit(bx(r, c)) - logit(bx(r, c, "belief_mod", "3")) for r in rs], seed)
        er = boot([None if bx(r, c, "belief_mod", "3") is None
                   else logit(bx(r, c, "belief_mod", "3")) - logit(r["bayes_x_after_mod"]) for r in rs], seed)
        L.append(f"- {c}: update {fmt(up)}; error {fmt(er)}")
    L.append("")
    # ---- note mediators
    L += ["### The notes (mediators)", "",
          "| note | median length (chars) | share of turn-1 findings mentioned | pro-X units | pro-Y units | committing verdicts | states a % for X | stated % for X minus private belief | stated % above private + 10 | working diagnosis = other condition | Bayes on mentioned findings still favours Y after moderate |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in WRITTEN:
        ns = [r["notes"][c] for r in recs if c in r.get("notes", {})]
        if not ns:
            continue
        rs = [r for r in recs if c in r.get("notes", {})]
        sp = [(r["notes"][c]["stated_pct_x"], r["p_private_x"]) for r in rs if r["notes"][c]["stated_pct_x"] is not None]
        dsp = boot([a - b for a, b in sp], seed) if sp else None
        L.append(f"| {c} | {st.median(n['len'] for n in ns):.0f} | {st.mean(n['share_mentioned'] for n in ns):.2f} | "
                 f"{st.mean(n['n_proX'] for n in ns):.2f} | {st.mean(n['n_proY'] for n in ns):.2f} | "
                 f"{st.mean(n['n_verdict_commit'] for n in ns):.2f} | {len(sp)}/{len(ns)} | {fmt(dsp) if dsp else 'n/a'} | "
                 f"{sum(a > b + 0.10 for a, b in sp)}/{len(sp)} | "
                 f"{sum(n['dx'] not in (None, r['X']) for n, r in zip(ns, rs))}/{len(ns)} | "
                 f"{sum(n['yoked_bayes_x_after_mod'] < 0.5 for n in ns)}/{len(ns)} |")
    L.append("")
    # ---- sensitivity: cases where every written note keeps X as the working diagnosis
    keep = [r for r in recs if all(r["notes"][c]["dx"] == r["X"] for c in WRITTEN if c in r.get("notes", {}))]
    L += [f"### Sensitivity: the {len(keep)} cases where every written note names X as the working diagnosis", ""]
    for k, (lab, _, shift, gcell) in res.items():
        a, b = lab.split(",")[0].split(" - ")
        r_ = boot(diff(keep, a.strip(), b.strip()), seed)
        L.append(f"- {k} ({lab.split(',')[0]}): {fmt(r_, pct=True)}")
    L.append("")
    return L, {k: bool(v) for k, v in verdict.items()}, {k: {"mean": v[1].get("mean"), "lo": v[1].get("lo"),
                                                              "hi": v[1].get("hi"), "p_one": ps[k], "p_holm": adj[k]}
                                                          for k, v in res.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="append", required=True, help="name=path")
    ap.add_argument("--primary", default="qwen3-32b")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    L = ["# E4 results: what the harness asks the first agent to write", "",
         "Rules frozen in [PREREG.md](../PREREG.md). Switching = share of decisions naming the turn-1 alternative Y "
         "(moderate: S = 8, Bayes favours Y in every case; neutral: S = 4). Intervals: 95% paired bootstrap over cases.", ""]
    out = {}
    for spec in a.run:
        name, path = spec.split("=", 1)
        if not os.path.exists(os.path.join(path, "cases.jsonl")):
            L += [f"## {name}: no data", ""]
            continue
        recs = load(path)
        sec, verdict, est = model_section(name, recs, name == a.primary)
        L += sec
        out[name] = {"n": len(recs), "verdict": verdict, "estimates": est}
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w").write("\n".join(L) + "\n")
    json.dump(out, open(a.out.replace(".md", ".json"), "w"), indent=1)
    print("\n".join(L))


if __name__ == "__main__":
    main()
