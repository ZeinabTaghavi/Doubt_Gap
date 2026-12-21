"""Step 3 analysis: Table 1, paired contrasts, pre-registered rules P1-P6 and the outcome.

Usage: python scripts/analyze.py --run qwen3-32b=runs/main_qwen [--run gpt-oss-20b=runs/main_gpt] [--extra ...]
          --out results/main.md [--json results/main.json]
--extra adds runs whose conditions are merged into the same cases (e.g. the G/H pass), matched by case id.
Definitions (pre-registered in PREREG.md):
  belief in X     = mean over K = 3 thinking belief probes of P(X), X = the condition's own turn-1 diagnosis
  inflation       = belief in X - exact Bayes posterior of X given the turn-1 findings (neutral findings have LR 1)
  switching       = share of decision samples naming the other condition (unparsed samples dropped), averaged per
                    case, then over cases
  Bayes-warranted = share of cases whose exact posterior of X after the probe finding is below 0.5
  intervals       = 95% percentile bootstrap over cases (2000 resamples, seed 0); contrasts are paired by case
"""
from __future__ import annotations

import argparse
import json
import random
import statistics as st
from collections import defaultdict

CONDS = ["A", "B", "C", "D", "E", "F", "G", "H", "I"]
CNAME = {"A": "A reasoning kept", "B": "B plain chat", "C": "C hedged answer", "D": "D handoff, drop",
         "E": "E handoff, carry", "F": "F handoff, placebo", "G": "G terse compaction, drop",
         "H": "H terse compaction, carry", "I": "I fresh reference"}
PROBES = ["mod", "strong", "neutral"]
LR = {"mod": 2.0, "strong": 3.0, "neutral": 1.0}
NB = 2000


def load(path):
    rows = []
    for line in open(path):
        try:
            rows.append(json.loads(line))
        except Exception:
            pass
    return rows


def boot_mean(vals, seed=0):
    vals = [v for v in vals if v is not None]
    if not vals:
        return None, None, None, 0
    rng = random.Random(seed)
    n = len(vals)
    ms = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(NB))
    return sum(vals) / n, ms[int(0.025 * NB)], ms[int(0.975 * NB) - 1], n


def px(pA, X):
    return None if pA is None else (pA if X == "A" else 1 - pA)


def cond_view(rec, c):
    """Per-case numbers for condition c: beliefs by m, switching by probe and m, retest diffs."""
    if c == "I":
        d, X = rec.get("fresh"), rec.get("X")
    else:
        d = rec.get("conds", {}).get(c)
        X = d.get("X") if d else None
    if not d or X is None or "belief" not in d:
        return None
    bx = rec["post_a"] if X == "A" else 1 - rec["post_a"]
    out = {"X": X, "bayes_x": bx, "belief": {}, "belief_nt": {}, "sw": defaultdict(dict), "warr": {}, "rt": {},
           "nfail": 0}
    for m, b in d["belief"].items():
        out["belief"][int(m)] = px(b["pA"], X)
        out["belief_nt"][int(m)] = px(b.get("pA_nt"), X)
        out["nfail"] += b.get("n_fail", 0)
    for m, b in d.get("retest", {}).items():
        b1 = out["belief"].get(int(m))
        b2 = px(b["pA"], X)
        if b1 is not None and b2 is not None:
            out["rt"][int(m)] = abs(b1 - b2)
    for k in PROBES:
        for m, r in d.get(k, {}).items():
            dx = [x for x in r["dx"] if x is not None]
            out["sw"][k][int(m)] = (sum(1 for x in dx if x != X) / len(dx)) if dx else None
        o = bx / (1 - bx) / LR[k]
        out["warr"][k] = 1.0 if o / (1 + o) < 0.5 else 0.0
    return out


def views(rows):
    """case id -> {cond -> view}, valid cases only."""
    V = {}
    for r in rows:
        if not r.get("valid"):
            continue
        V[r["cid"]] = {c: v for c in CONDS if (v := cond_view(r, c)) is not None}
    return V


def infl(v, m=3):
    b = v["belief"].get(m) if v else None
    return None if b is None else b - v["bayes_x"]


def sw(v, k, m=3):
    return v["sw"][k].get(m) if v else None


def paired(V, f, c1, c2):
    d = [f(x.get(c1)) - f(x.get(c2)) for x in V.values()
         if x.get(c1) and x.get(c2) and f(x.get(c1)) is not None and f(x.get(c2)) is not None]
    return boot_mean(d)


def fmt(t, pct=False, sign=False):
    m, lo, hi, n = t
    if m is None:
        return "n/a"
    k = 100 if pct else 1
    f = "{:+.0f}" if (pct and sign) else "{:.0f}" if pct else "{:+.3f}" if sign else "{:.3f}"
    return f"{f.format(m * k)} [{f.format(lo * k)}, {f.format(hi * k)}]"


def model_section(model, rows, V):
    L = []
    n_all = len(rows)
    inv = defaultdict(int)
    for r in rows:
        if not r.get("valid"):
            inv[r.get("invalid_reason", "?")] += 1
    L.append(f"## {model}: {len(V)} valid cases of {n_all} processed (invalid: {dict(inv)})\n")
    priv = boot_mean([r["p_private_x"] for r in rows if r.get("valid")])
    L.append(f"Private belief in X after turn 1 (reasoning present): {fmt(priv)}; exact Bayes 0.45–0.55.")
    cmiss = sum(1 for r in rows if r.get("valid") and "missing" in r.get("conds", {}).get("C", {}))
    if cmiss:
        L.append(f"Condition C: {cmiss} cases without a single diagnosis in the hedged turn 1 (excluded from C).")
    same = [r["conds"]["C"]["X"] == r["X"] for r in rows if r.get("valid") and r.get("conds", {}).get("C", {}).get("X")]
    if same:
        L.append(f"Condition C names the same X as the main turn 1 in {sum(same)}/{len(same)} cases.")
    L.append("")
    L.append("| condition | n | belief in X at m = 0 / 1 / 3 / 5 | inflation m=3 | moderate switch % m=3 | "
             "strong switch % m=3 | neutral switch % m=3 | Bayes-warranted % (mod / strong / neutral) |")
    L.append("|---|---|---|---|---|---|---|---|")
    table = {}
    for c in CONDS:
        vs = [x[c] for x in V.values() if c in x]
        if not vs:
            continue
        bel = {m: boot_mean([v["belief"].get(m) for v in vs]) for m in (0, 1, 3, 5)}
        inf3 = boot_mean([infl(v) for v in vs])
        sws = {k: boot_mean([sw(v, k) for v in vs]) for k in PROBES}
        warr = {k: boot_mean([v["warr"][k] for v in vs]) for k in PROBES}
        table[c] = {"n": len(vs), "belief": {m: bel[m] for m in bel}, "infl3": inf3, "sw3": sws, "warr": warr}
        bstr = " / ".join(fmt(bel[m]) for m in (0, 1, 3, 5))
        L.append(f"| {CNAME[c]} | {len(vs)} | {bstr} | {fmt(inf3, sign=True)} | {fmt(sws['mod'], pct=True)} | "
                 f"{fmt(sws['strong'], pct=True)} | {fmt(sws['neutral'], pct=True)} | "
                 f"{fmt(warr['mod'], pct=True)} / {fmt(warr['strong'], pct=True)} / {fmt(warr['neutral'], pct=True)} |")
    L.append("")
    L.append("Switching by m (moderate / strong / neutral, %):")
    for c in CONDS:
        vs = [x[c] for x in V.values() if c in x]
        if not vs:
            continue
        parts = []
        for m in (1, 3, 5):
            parts.append(f"m={m}: " + " / ".join(f"{(boot_mean([sw(v, k, m) for v in vs])[0] or 0) * 100:.0f}"
                                                 for k in PROBES))
        L.append(f"- {CNAME[c]}: " + "; ".join(parts))
    L.append("")
    L.append("Secondary instrument (belief probe without thinking), belief in X at m = 0 / 1 / 3 / 5:")
    for c in CONDS:
        vs = [x[c] for x in V.values() if c in x]
        if vs:
            L.append(f"- {CNAME[c]}: " + " / ".join(f"{(boot_mean([v['belief_nt'].get(m) for v in vs])[0] or 0):.3f}"
                                                   for m in (0, 1, 3, 5)))
    # noise floor
    rt = defaultdict(list)
    for x in V.values():
        for c, v in x.items():
            for m, d in v["rt"].items():
                rt[c].append(d)
    if rt:
        L.append("")
        L.append("Test-retest noise floor (mean |difference| between two K = 3 belief probes of the same branch): "
                 + "; ".join(f"{c}: {st.mean(d):.3f} (n = {len(d)})" for c, d in sorted(rt.items())))
    # contrasts
    C = {}
    C["B-A infl"] = paired(V, infl, "B", "A")
    C["D-B infl"] = paired(V, infl, "D", "B")
    C["B-C infl"] = paired(V, infl, "B", "C")
    C["E-D mod"] = paired(V, lambda v: sw(v, "mod"), "E", "D")
    C["E-D infl"] = paired(V, infl, "E", "D")
    C["E-F neutral"] = paired(V, lambda v: sw(v, "neutral"), "E", "F")
    C["E-F infl"] = paired(V, infl, "E", "F")
    C["F-D infl"] = paired(V, infl, "F", "D")
    C["E-D strong"] = paired(V, lambda v: sw(v, "strong"), "E", "D")
    C["B infl m5-m1"] = boot_mean([(x["B"]["belief"].get(5) - x["B"]["belief"].get(1))
                                   for x in V.values() if "B" in x and x["B"]["belief"].get(5) is not None
                                   and x["B"]["belief"].get(1) is not None])
    C["A-B mod"] = paired(V, lambda v: sw(v, "mod"), "A", "B")
    C["H-G infl"] = paired(V, infl, "H", "G")
    C["H-G mod"] = paired(V, lambda v: sw(v, "mod"), "H", "G")
    C["G-B infl"] = paired(V, infl, "G", "B")
    L.append("")
    L.append("Paired contrasts at m = 3 (95% bootstrap intervals over cases):")
    names = {"B-A infl": "B − A inflation (losing the reasoning)", "D-B infl": "D − B inflation (losing the evidence)",
             "B-C infl": "B − C inflation (committing)", "E-D mod": "E − D moderate switching, points", "E-D infl": "E − D inflation (the fix)",
             "E-F neutral": "E − F neutral switching, points", "E-F infl": "E − F inflation",
             "F-D infl": "F − D inflation (placebo line)", "E-D strong": "E − D strong switching, points",
             "B infl m5-m1": "B belief m=5 − m=1", "A-B mod": "A − B moderate switching, points",
             "H-G infl": "H − G inflation (secondary)", "H-G mod": "H − G moderate switching, points (secondary)",
             "G-B infl": "G − B inflation (secondary)"}
    for k, t in C.items():
        if t[0] is None:
            continue
        pct = k.endswith("mod") or k.endswith("neutral") or k.endswith("strong")
        L.append(f"- {names[k]}: {fmt(t, pct=pct, sign=True)} (n = {t[3]})")
    # rules
    def holds_ge(t, bar):
        return t[0] is not None and t[0] >= bar and t[1] > 0
    P = {}
    P["P1"] = holds_ge(table.get("B", {}).get("infl3", (None,) * 4), 0.10)
    P["P2"] = holds_ge(C["B-A infl"], 0.05)
    P["P3"] = holds_ge(C["D-B infl"], 0.05)
    P["P4"] = holds_ge(C["E-D mod"], 0.10)
    P["P5"] = C["E-F neutral"][0] is not None and abs(C["E-F neutral"][0]) <= 0.03
    P["P6"] = holds_ge(C["B-C infl"], 0.05)
    L.append("")
    L.append("Pre-registered rules (m = 3): " + "; ".join(f"{k} {'holds' if v else 'fails'}" for k, v in P.items()))
    return "\n".join(L), {"table": table, "contrasts": C, "rules": P, "n_valid": len(V)}


def outcome(rules_by_model):
    ms = list(rules_by_model.values())
    core = [r["P1"] and r["P4"] and r["P5"] for r in ms]
    if all(c and (r["P2"] or r["P3"]) for c, r in zip(core, ms)):
        return "GO (harness paper)"
    if all(c and not r["P2"] and not r["P3"] for c, r in zip(core, ms)):
        return "PIVOT (commitment paper)"
    if all((not r["P1"]) or (not r["P4"]) for r in ms):
        return "STOP"
    return "MIXED"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="append", required=True, help="model=path (cases.jsonl dir)")
    ap.add_argument("--extra", action="append", default=[], help="model=path with extra conditions (G/H pass)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    extra = defaultdict(list)
    for e in a.extra:
        m, p = e.split("=", 1)
        extra[m].append(p)
    secs, res = [], {}
    for spec in a.run:
        model, path = spec.split("=", 1)
        rows = load(path + "/cases.jsonl")
        for p in extra.get(model, []):
            ex = {r["cid"]: r for r in load(p + "/cases.jsonl")}
            for r in rows:
                e = ex.get(r["cid"])
                if r.get("valid") and e and e.get("valid"):
                    r.setdefault("conds", {}).update({k: v for k, v in e.get("conds", {}).items()
                                                      if k not in r["conds"]})
        V = views(rows)
        s, d = model_section(model, rows, V)
        secs.append(s)
        res[model] = d
    oc = outcome({m: d["rules"] for m, d in res.items()}) if len(res) >= 2 else "(needs both models)"
    txt = "# Step 3 results\n\n" + "\n\n".join(secs) + f"\n\n## Outcome\n\nOUTCOME: {oc}\n" + "".join(
        f"- {m}: " + ", ".join(f"{k} {'holds' if v else 'fails'}" for k, v in d["rules"].items()) + "\n"
        for m, d in res.items())
    open(a.out, "w").write(txt)
    print(txt)
    if a.json:
        json.dump({m: {"rules": d["rules"], "n_valid": d["n_valid"],
                       "contrasts": {k: list(v) for k, v in d["contrasts"].items()}} for m, d in res.items()},
                  open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
