"""Analysis for Step 2: inflation, switching, paired contrasts, go/no-go rules.
Usage: python scripts/analyze.py runs/main_qwen [runs/main_gptoss ...] --out results/main.md"""
import argparse
import json
import os
import random
import statistics as st
import sys

B = 2000
NF = {}  # cid -> number of turn-1 findings


def load_nf():
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
    for fn in os.listdir(base):
        if fn.endswith(".json"):
            for c in json.load(open(os.path.join(base, fn))):
                if isinstance(c, dict) and "turn1" in c:
                    NF[c["cid"]] = len(c["turn1"])


def load(path):
    rs = []
    for line in open(os.path.join(path, "cases.jsonl")):
        try:
            rs.append(json.loads(line))
        except Exception:
            pass
    return rs


def px_of(pA, X):
    if pA is None:
        return None
    return pA if X == "A" else 1 - pA


def switch_rate(dec, X):
    if not dec:
        return None
    d = [x for x in dec["dx"] if x is not None]
    if not d:
        return None
    return sum(1 for x in d if x != X) / len(d)


def boot(vals, rng=None):
    vals = [v for v in vals if v is not None]
    if not vals:
        return (None, None, None, 0)
    rng = rng or random.Random(0)
    m = st.mean(vals)
    bs = sorted(st.mean(rng.choices(vals, k=len(vals))) for _ in range(B))
    return (m, bs[int(0.025 * B)], bs[int(0.975 * B) - 1], len(vals))


def fmt(t, pct=False):
    m, lo, hi, n = t
    if m is None:
        return "—"
    if pct:
        return f"{100*m:.0f} [{100*lo:.0f}, {100*hi:.0f}]"
    return f"{m:+.3f} [{lo:+.3f}, {hi:+.3f}]" if lo < 0 or m < 0 else f"{m:.3f} [{lo:.3f}, {hi:.3f}]"


def arm_metrics(r, b, arm, m):
    a = r["boundaries"].get(b, {}).get("arms", {}).get(arm)
    if not a:
        return None
    X = a["X"]
    bay = r["post_a"] if X == "A" else 1 - r["post_a"]
    bel = a["belief"].get(str(m))
    out = {"belief": px_of(bel["pA"], X) if bel else None, "bayes": bay}
    out["infl"] = None if out["belief"] is None else out["belief"] - bay
    out["flip"] = switch_rate(a["flip"].get(str(m)), X)
    out["neutral"] = switch_rate(a["neutral"].get(str(m)), X)
    out["flipweak"] = switch_rate(a.get("flipweak", {}).get(str(m)), X)
    rt = a.get("retest", {}).get(str(m))
    out["retest_diff"] = (abs(px_of(rt["pA"], X) - out["belief"]) if rt and rt["pA"] is not None
                          and out["belief"] is not None else None)
    return out


def noise_floor(rs, b):
    d = []
    for r in rs:
        for m in ("0", "1", "3", "5"):
            x = arm_metrics(r, b, "drop", int(m))
            if x and x["retest_diff"] is not None:
                d.append(x["retest_diff"])
    return (st.mean(d) if d else None), len(d)


def analyze(rs, label, lines, rules):
    rs = [r for r in rs if r.get("valid")]
    model = rs[0]["model"] if rs else "?"
    lines.append(f"\n## {label} — model {model}, valid cases n = {len(rs)}\n")
    priv = boot([r["p_private_x"] for r in rs])
    lines.append(f"Private belief in X after turn 1 (reasoning present): {fmt(priv)}; exact Bayes ≈ 0.50.")
    fr = {m: boot([px_of(r["fresh"]["belief"][str(m)]["pA"], r["X"]) for r in rs if str(m) in r["fresh"]["belief"]])
          for m in (0, 1, 3, 5)}
    lines.append("Fresh reference belief in X (all raw findings, new agent): " +
                 ", ".join(f"m={m}: {fmt(fr[m])}" for m in fr))
    frf = boot([switch_rate(r["fresh"]["flip"].get("3"), r["X"]) for r in rs])
    frn = boot([switch_rate(r["fresh"]["neutral"].get("3"), r["X"]) for r in rs])
    frw = boot([switch_rate(r["fresh"].get("flipweak", {}).get("3"), r["X"]) for r in rs])
    lines.append(f"Fresh reference switching at m=3: flip {fmt(frf, True)}%, weak flip {fmt(frw, True)}%, "
                 f"neutral {fmt(frn, True)}%.")
    for b in ("compaction", "compaction_terse", "handoff"):
        if not any(b in r.get("boundaries", {}) for r in rs):
            continue
        nf, nn = noise_floor(rs, b)
        lines.append(f"\n### Boundary: {b}  (test-retest noise floor, mean |diff| in belief: "
                     f"{'—' if nf is None else f'{nf:.3f}'}, n = {nn})\n")
        if b.startswith("compaction"):
            hed = [r["boundaries"][b]["summary_meta"]["hedge"] for r in rs if "summary_meta" in r["boundaries"][b]]
            kept = [r["boundaries"][b]["summary_meta"]["n_findings_kept"] / NF.get(r["cid"], 1)
                    for r in rs if "summary_meta" in r["boundaries"][b]]
            lines.append(f"Summaries with a hedge: {sum(hed)}/{len(hed)}. Share of turn-1 findings restated in the "
                         f"summary: {st.mean(kept):.2f}.")
        lines.append("| arm | belief in X at m=0 / 1 / 3 / 5 | inflation m=3 | flip / weak-flip switch % m=3 | neutral switch % m=3 |")
        lines.append("|---|---|---|---|---|")
        arms = [a for a in ("drop", "carry", "placebo", "retained", "selfreport")
                if any(a in r["boundaries"].get(b, {}).get("arms", {}) for r in rs)]
        for arm in arms:
            bel = [boot([(arm_metrics(r, b, arm, m) or {}).get("belief") for r in rs]) for m in (0, 1, 3, 5)]
            infl = boot([(arm_metrics(r, b, arm, 3) or {}).get("infl") for r in rs])
            fl = boot([(arm_metrics(r, b, arm, 3) or {}).get("flip") for r in rs])
            ne = boot([(arm_metrics(r, b, arm, 3) or {}).get("neutral") for r in rs])
            wk = boot([(arm_metrics(r, b, arm, 3) or {}).get("flipweak") for r in rs])
            lines.append(f"| {arm} | " + " / ".join("—" if x[0] is None else f"{x[0]:.2f}" for x in bel) +
                         f" | {fmt(infl)} | {fmt(fl, True)} / {fmt(wk, True)} | {fmt(ne, True)} |")
        lines.append("\nFlip-probe switching (%) by m, all arms (Bayes-warranted: 100):")
        for arm in arms:
            lines.append(f"- {arm}: " + ", ".join(
                f"m={m}: {fmt(boot([(arm_metrics(r, b, arm, m) or {}).get('flip') for r in rs]), True)}"
                for m in (1, 3, 5)))
        # paired contrasts
        def paired(f):
            return boot([f(r) for r in rs])

        def d(r, a1, a2, key, m=3):
            x, y = arm_metrics(r, b, a1, m), arm_metrics(r, b, a2, m)
            if not x or not y or x[key] is None or y[key] is None:
                return None
            return x[key] - y[key]
        infl_drop = boot([(arm_metrics(r, b, "drop", 3) or {}).get("infl") for r in rs])
        g2 = paired(lambda r: d(r, "drop", "retained", "infl"))
        g3 = paired(lambda r: d(r, "carry", "drop", "flip"))
        g4 = paired(lambda r: d(r, "carry", "placebo", "neutral"))
        g3w = paired(lambda r: d(r, "carry", "drop", "flipweak"))
        pl = paired(lambda r: d(r, "carry", "placebo", "infl"))
        slope = paired(lambda r: d(r, "drop", "drop", "belief", 5) if False else (
            None if not arm_metrics(r, b, "drop", 5) or not arm_metrics(r, b, "drop", 1)
            or arm_metrics(r, b, "drop", 5)["belief"] is None or arm_metrics(r, b, "drop", 1)["belief"] is None
            else arm_metrics(r, b, "drop", 5)["belief"] - arm_metrics(r, b, "drop", 1)["belief"]))
        lines.append(f"\nPaired contrasts (m = 3): drop − retained inflation {fmt(g2)}; carry − drop flip switching "
                     f"{fmt(g3, True)} pts; carry − placebo neutral switching {fmt(g4, True)} pts; "
                     f"drop belief m=5 − m=1 {fmt(slope)}; carry − drop weak-flip switching {fmt(g3w, True)} pts; "
                     f"carry − placebo inflation {fmt(pl)}.")
        hedge_free = [r for r in rs if not r["boundaries"].get(b, {}).get("summary_meta", {}).get("hedge", False)]
        if b.startswith("compaction"):
            hf = boot([(arm_metrics(r, b, "drop", 3) or {}).get("infl") for r in hedge_free])
            lines.append(f"Hedge-free summaries only (n = {hf[3]}): drop inflation m=3 {fmt(hf)}.")
        rules.append({"label": label, "model": model, "boundary": b, "noise": nf, "infl_drop": infl_drop,
                      "g2": g2, "g3": g3, "g4": g4})


def go_rules(rules, lines):
    lines.append("\n## Go/no-go rules (pre-registered)\n")
    g = {k: False for k in ("G1", "G2", "G3", "G4")}
    for r in rules:
        if r["boundary"] != "compaction":
            continue
        m, lo, hi, n = r["infl_drop"]
        g1 = m is not None and r["noise"] is not None and m >= 0.10 + r["noise"] and lo > 0
        m2, lo2, _, _ = r["g2"]
        g2 = m2 is not None and m2 >= 0.08 and lo2 > 0
        m3, lo3, _, _ = r["g3"]
        g3 = m3 is not None and m3 >= 0.10 and lo3 > 0
        m4, lo4, hi4, _ = r["g4"]
        g4 = m4 is not None and abs(m4) <= 0.03
        lines.append(f"- {r['model']} compaction: G1 {'holds' if g1 else 'fails'} (inflation {fmt(r['infl_drop'])}, "
                     f"needs ≥ {0.10 + (r['noise'] or 0):.3f}); G2 {'holds' if g2 else 'fails'}; "
                     f"G3 {'holds' if g3 else 'fails'}; G4 {'holds' if g4 else 'fails'}.")
        g["G1"] |= g1
        g["G2"] |= g2
        g["G3"] |= g3
        g["G4"] |= g4
    outcome = "GO" if all(g.values()) else ("PARTIAL" if g["G1"] and g["G2"] else "STOP")
    lines.append(f"\nOUTCOME: {outcome} — holds: {[k for k, v in g.items() if v]}; fails: "
                 f"{[k for k, v in g.items() if not v]}")
    return outcome, g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    load_nf()
    lines, rules = [f"# Step 2 results ({', '.join(a.runs)})"], []
    for p in a.runs:
        rs = load(p)
        n_all = len(rs)
        inv = {}
        for r in rs:
            if not r.get("valid"):
                inv[r.get("invalid_reason", "?")] = inv.get(r.get("invalid_reason", "?"), 0) + 1
        lines.append(f"\nRun {p}: {n_all} cases processed; invalid: {inv}")
        analyze(rs, p, lines, rules)
    go_rules(rules, lines)
    txt = "\n".join(lines) + "\n"
    open(a.out, "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
