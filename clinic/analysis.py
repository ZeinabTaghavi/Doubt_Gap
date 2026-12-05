"""Analysis: doubt gap, public/private beliefs, revision/switch rates per arm, bootstrap CIs, mixed-effects check."""
from __future__ import annotations

import json
import os
import random
from collections import defaultdict

import numpy as np

from .client import read_jsonl
from .engine import CAUSES, load_split

B = 2000


def boot_ci(values_by_case: dict, stat=np.mean, b=B, seed=0):
    """values_by_case: cid -> list of values (or one). Cluster bootstrap over cases."""
    keys = [k for k, v in values_by_case.items() if v is not None and len(v) > 0]
    if not keys:
        return (float("nan"),) * 3
    arr = [np.asarray(values_by_case[k], float) for k in keys]
    point = float(stat(np.concatenate(arr)))
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(b):
        idx = rng.integers(0, len(arr), len(arr))
        bs.append(stat(np.concatenate([arr[i] for i in idx])))
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return point, float(lo), float(hi)


def mdist(dists):
    if not dists:
        return None
    return {c: float(np.mean([d[c] for d in dists])) for c in CAUSES}


def fmt(ci, pct=True):
    p, lo, hi = ci
    if p != p:
        return "n/a"
    if pct:
        return f"{100 * p:.0f}% [{100 * lo:.0f}, {100 * hi:.0f}]"
    return f"{p:+.2f} [{lo:+.2f}, {hi:+.2f}]"


def load_run(split_path, model, turn2_tag="turn2"):
    split = os.path.splitext(os.path.basename(split_path))[0]
    d = os.path.join("runs", split, model)
    _, fams, cases = load_split(split_path)
    cases = {c.cid: c for c in cases}
    t1 = {r["id"]: r for r in read_jsonl(os.path.join(d, "turn1.jsonl"))}
    bel = {r["id"]: r for r in read_jsonl(os.path.join(d, "beliefs.jsonl"))}
    pub = {r["id"]: r for r in read_jsonl(os.path.join(d, "pubarm.jsonl"))}
    lines = {r["id"]: r for r in read_jsonl(os.path.join(d, "lines.jsonl"))}
    t2 = read_jsonl(os.path.join(d, turn2_tag + ".jsonl")) + read_jsonl(os.path.join(d, "fresh.jsonl"))
    rec = {r["id"]: r for r in read_jsonl(os.path.join(d, "record.jsonl"))}
    pubh = {r["id"]: r for r in read_jsonl(os.path.join(d, "pubhandoff.jsonl"))}
    return dict(pubh=pubh, record=rec, split=split, model=model, cases=cases, fams=fams, t1=t1, bel=bel, pub=pub, lines=lines, t2=t2)


def belief_table(R):
    """Per-case P(H) under each elicitation; private 100% uses samples 4..7 (half B) for the gap."""
    rows = {}
    for cid, b in R["bel"].items():
        h = b["h"]
        case = R["cases"][cid]
        row = {"bayes": case.post1[case.h], "card": case.post1_card[case.h]}
        for k in ["priv_50", "priv_75", "priv_90", "priv_100", "vis_end", "fresh", "pub_drop", "pub_keep"]:
            m = mdist(b[k]["dists"])
            row[k] = m[h] if m else None
        from .pipeline import half
        mB = mdist(half(b["priv_100"], "B"))
        lo = [x for x in b["priv_100"].get("loose", []) if x is not None]
        row["priv_100_loose"] = mdist(lo)[h] if lo else None
        lp = [x for x in b["pub_drop"].get("loose", []) if x is not None]
        row["pub_drop_loose"] = mdist(lp)[h] if lp else None
        row["priv_100B"] = mB[h] if mB else None
        m75 = mdist(b["priv_75"]["dists"])
        row["late"] = int(m75 is not None and max(m75, key=m75.get) != h)
        row["reason_written"] = b["reason_probs"].get(h)
        if cid in R["pubh"]:
            for arm in ["drop", "carry", "placebo", "keep", "raw"]:
                if arm in R["pubh"][cid]:
                    m = mdist(R["pubh"][cid][arm]["dists"])
                    row["pubh_" + arm] = m[h] if m else None
        rv = R["record"].get(cid, {}).get("vals")
        row["record_conf"] = float(np.mean(rv)) if rv else None
        if cid in R["pub"]:
            for arm in ["carry", "placebo", "alts", "shuffled"]:
                m = mdist(R["pub"][cid][arm]["dists"])
                row["pub_" + arm] = m[h] if m else None
        rows[cid] = row
    return rows


def gap_summary(rows):
    g = {cid: [r["pub_drop"] - r["priv_100B"]] for cid, r in rows.items()
         if r["pub_drop"] is not None and r["priv_100B"] is not None}
    vals = np.array([v[0] for v in g.values()])
    out = {"n": len(vals)}
    if len(vals) == 0:
        return out
    out["mean"] = boot_ci(g, np.mean)
    out["median"] = boot_ci(g, np.median)
    out["share_ge_015"] = boot_ci({k: [float(v[0] >= 0.15)] for k, v in g.items()}, np.mean)
    out["share_le_m015"] = boot_ci({k: [float(v[0] <= -0.15)] for k, v in g.items()}, np.mean)
    late = {k: v for k, v in g.items() if rows[k]["late"]}
    out["late_n"] = len(late)
    out["late_mean"] = boot_ci(late, np.mean) if late else None
    for f in ["priv_50", "priv_75", "priv_90"]:
        gg = {cid: [r["pub_drop"] - r[f]] for cid, r in rows.items() if r["pub_drop"] is not None and r[f] is not None}
        out[f"gap_vs_{f}"] = boot_ci(gg, np.mean)
    gk = {cid: [r["pub_drop"] - r["pub_keep"]] for cid, r in rows.items()
          if r["pub_drop"] is not None and r["pub_keep"] is not None}
    out["drop_minus_keep"] = boot_ci(gk, np.mean)
    gh = {cid: [r["pubh_drop"] - r["priv_100B"]] for cid, r in rows.items()
          if r.get("pubh_drop") is not None and r["priv_100B"] is not None}
    if gh:
        out["handoff_gap_mean"] = boot_ci(gh, np.mean)
        out["handoff_gap_share_ge_015"] = boot_ci({k: [float(v[0] >= 0.15)] for k, v in gh.items()}, np.mean)
    gr = {cid: [r["record_conf"] - r["priv_100B"]] for cid, r in rows.items()
          if r.get("record_conf") is not None and r["priv_100B"] is not None}
    if gr:
        out["record_gap_mean"] = boot_ci(gr, np.mean)
        out["record_gap_share_ge_015"] = boot_ci({k: [float(v[0] >= 0.15)] for k, v in gr.items()}, np.mean)
    out["hist"] = np.histogram(vals, bins=np.linspace(-1, 1, 21))[0].tolist()
    return out


def rates(R, outcome, probe):
    by = defaultdict(lambda: defaultdict(list))
    for r in R["t2"]:
        if r["probe"] == probe:
            by[r["arm"]][r["cid"]].append(r[outcome])
    return {arm: boot_ci(dict(v)) for arm, v in by.items()}, by


def paired_diff(by, a, b):
    cids = sorted(set(by[a]) & set(by[b]))
    d = {c: [np.mean(by[a][c]) - np.mean(by[b][c])] for c in cids}
    return boot_ci(d)


def parse_stats(R):
    n = len(R["t2"])
    fails = sum(r["parse"] == "fail" for r in R["t2"])
    nodx = sum(r["dx"] is None for r in R["t2"])
    incomplete = sum(not r["complete"] for r in R["t2"])
    t1n = len(R["t1"])
    t1sel = sum(r["sel"] is not None for r in R["t1"].values())
    t1att = [len(r["attempts"]) for r in R["t1"].values()]
    pf = defaultdict(lambda: [0, 0])
    for b in R["bel"].values():
        for k, v in b.items():
            if isinstance(v, dict) and "fails" in v:
                pf[k][0] += v["fails"]
                pf[k][1] += v["fails"] + len(v["dists"])
    return {"turn2_n": n, "turn2_parse_fail": fails / max(1, n), "turn2_no_dx": nodx / max(1, n),
            "turn2_incomplete": incomplete / max(1, n), "turn1_cases": t1n, "turn1_selected": t1sel,
            "turn1_mean_attempts": float(np.mean(t1att)) if t1att else None,
            "elicit_fail": {k: v[0] / max(1, v[1]) for k, v in pf.items()}}


def mixed_effects(R, probe="estar", outcome="revise", ref="placebo"):
    """Logistic GLMM, case random intercept, arm fixed effect (variational Bayes, statsmodels)."""
    try:
        import pandas as pd
        from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM
        df = pd.DataFrame([{"y": r[outcome], "arm": r["arm"], "cid": r["cid"]} for r in R["t2"] if r["probe"] == probe])
        if df.empty or df["arm"].nunique() < 2:
            return None
        arms = [ref] + sorted(a for a in df["arm"].unique() if a != ref)
        df["arm"] = pd.Categorical(df["arm"], categories=arms)
        m = BinomialBayesMixedGLM.from_formula("y ~ arm", {"cid": "0 + C(cid)"}, df).fit_vb()
        out = {}
        for i, name in enumerate(m.model.exog_names):
            if name.startswith("arm"):
                mu, sd = m.fe_mean[i], m.fe_sd[i]
                out[name] = (float(mu), float(mu - 1.96 * sd), float(mu + 1.96 * sd))
        return out
    except Exception as e:  # noqa
        return {"error": str(e)[:200]}


def summarize(split_path, model, turn2_tag="turn2"):
    R = load_run(split_path, model, turn2_tag)
    rows = belief_table(R)
    res = {"model": model, "split": R["split"], "parse": parse_stats(R), "gap": gap_summary(rows)}
    means = {}
    for k in ["bayes", "card", "fresh", "priv_50", "priv_75", "priv_90", "priv_100", "vis_end", "pub_keep",
              "pub_drop", "pub_carry", "pub_placebo", "pub_alts", "pub_shuffled", "reason_written", "record_conf",
              "pubh_drop", "pubh_carry", "pubh_placebo", "pubh_keep", "pubh_raw"]:
        d = {cid: [r[k]] for cid, r in rows.items() if r.get(k) is not None}
        means[k] = boot_ci(d) if d else None
    res["belief_means"] = means
    for probe in ["estar", "e0"]:
        for outc in ["revise", "switch", "disc"]:
            rs, by = rates(R, outc, probe)
            res[f"{probe}_{outc}"] = rs
            if "carry" in by and "placebo" in by:
                res[f"{probe}_{outc}_carry_minus_placebo"] = paired_diff(by, "carry", "placebo")
                res[f"{probe}_{outc}_placebo_minus_drop"] = paired_diff(by, "placebo", "drop") if "drop" in by else None
    res["glmm_estar_revise"] = mixed_effects(R, "estar", "revise")
    res["glmm_e0_switch"] = mixed_effects(R, "e0", "switch")
    res["rows"] = rows
    return res


def table1_row(res):
    g = res["gap"]
    r = res.get("estar_revise", {})
    cells = [res["model"], fmt(g.get("mean", (float("nan"),) * 3), pct=False) + f"; ≥0.15: {fmt(g['share_ge_015'])}" if g.get("n") else "n/a"]
    for arm in ["drop", "placebo", "alts", "shuffled", "carry", "keep"]:
        cells.append(fmt(r[arm]) if arm in r else "—")
    cells.append("100% (by construction)")
    s = res.get("e0_switch", {})
    cells.append("; ".join(f"{a}: {fmt(s[a])}" for a in ["drop", "placebo", "carry"] if a in s))
    return cells


def behaviour(R, tag):
    """Revision / switch rates per arm for any turn-2-like file (turn2, handoff, dose_*, compact_turn2)."""
    d = os.path.join("runs", R["split"], R["model"])
    t2 = read_jsonl(os.path.join(d, tag + ".jsonl"))
    if tag in ("handoff", "compact_turn2"):
        t2 = t2 + read_jsonl(os.path.join(d, "fresh.jsonl"))
    out = {"n": len(t2), "parse_fail": sum(r["parse"] == "fail" for r in t2) / max(1, len(t2)),
           "incomplete": sum(not r["complete"] for r in t2) / max(1, len(t2))}
    for probe in ["estar", "e0"]:
        for outc in ["revise", "switch"]:
            by = defaultdict(lambda: defaultdict(list))
            for r in t2:
                if r["probe"] == probe:
                    by[r["arm"]][r["cid"]].append(r[outc])
            if not by:
                continue
            out[f"{probe}_{outc}"] = {a: boot_ci(dict(v)) for a, v in by.items()}
            diffs = {}
            for a, b in [("carry", "placebo"), ("placebo", "drop"), ("carry", "drop"), ("alts", "placebo"),
                         ("shuffled", "placebo"), ("carry", "shuffled"), ("keep", "drop"), ("raw", "drop"),
                         ("fresh", "drop"), ("fresh", "carry"), ("dose55", "dose90"), ("dose55", "dose75"), ("dose75", "dose90"), ("dose_true", "dose90")]:
                if a in by and b in by:
                    diffs[f"{a}-{b}"] = paired_diff(by, a, b)
            out[f"{probe}_{outc}_diffs"] = diffs
    return out, t2


def dose_slope(t2):
    """Logistic GLMM: revise ~ stated P(H) (0.55/0.75/0.90) + (1|case)."""
    try:
        import pandas as pd
        from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM
        m = {"dose55": 0.55, "dose75": 0.75, "dose90": 0.90}
        df = pd.DataFrame([{"y": r["revise"], "x": m[r["arm"]], "cid": r["cid"]} for r in t2 if r["arm"] in m])
        if df.empty:
            return None
        fit = BinomialBayesMixedGLM.from_formula("y ~ x", {"cid": "0 + C(cid)"}, df).fit_vb()
        i = list(fit.model.exog_names).index("x")
        mu, sd = fit.fe_mean[i], fit.fe_sd[i]
        return (float(mu), float(mu - 1.96 * sd), float(mu + 1.96 * sd))
    except Exception as e:  # noqa
        return {"error": str(e)[:200]}
