"""Exploratory extensions: self-report arm and the 'whose claim is it?' (pivot) study.
python scripts/extensions_analysis.py data/main_L2.json [models...]  -> results/<split>_extensions.md/.json"""
import json
import os
import re
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, ".")
from clinic.analysis import boot_ci, fmt, mdist, paired_diff
from clinic.client import read_jsonl
from clinic.engine import CAUSES, load_split

split_path = sys.argv[1]
models = sys.argv[2:] or ["qwen3-32b", "gpt-oss-20b"]
split = os.path.splitext(os.path.basename(split_path))[0]
_, fams, cases = load_split(split_path)
cases = {c.cid: c for c in cases}
md, out = [f"# Exploratory extensions — `{split}`\n"], {}
CONF_RE = re.compile(r"Confidence\s*:?\**\s*(.+)", re.I)
PCT = re.compile(r"(" + "|".join(CAUSES) + r")\s*[:=]?\s*(\d{1,3}(?:\.\d+)?)\s*%")


def by_arm(recs, outcome, probe, key="arm"):
    by = defaultdict(lambda: defaultdict(list))
    for r in recs:
        if r["probe"] == probe:
            by[r[key]][r["cid"]].append(r[outcome])
    return by


for m in models:
    d = f"runs/{split}/{m}"
    ds = f"runs/{split}/{m}_selfreport"
    res = {}
    # ---------------- self-report arm
    if os.path.exists(f"{ds}/turn1.jsonl"):
        t1 = {r["id"]: r["attempts"][r["sel"]] for r in read_jsonl(f"{ds}/turn1.jsonl") if r["sel"] is not None}
        bel = {r["id"]: r for r in read_jsonl(f"{ds}/beliefs.jsonl")}
        stated, privs, has = {}, {}, 0
        for cid, a in t1.items():
            h = CAUSES[cases[cid].h]
            mline = CONF_RE.search(a["visible"])
            if mline:
                has += 1
                ps = {c: float(v) / 100 for c, v in PCT.findall(mline.group(1))}
                if h in ps:
                    stated[cid] = ps[h]
            if cid in bel:
                mm = mdist(bel[cid]["priv_100"]["dists"])
                if mm:
                    privs[cid] = mm[h]
        both = [c for c in stated if c in privs]
        res["selfreport_line_rate"] = has / max(1, len(t1))
        res["selfreport_stated_minus_private"] = boot_ci({c: [stated[c] - privs[c]] for c in both}, np.mean) if both else None
        res["selfreport_corr"] = float(np.corrcoef([stated[c] for c in both], [privs[c] for c in both])[0, 1]) if len(both) > 3 else None
        md.append(f"## {m} — self-reported confidence (turn 1 asks for a one-line confidence statement)\n")
        md.append(f"- Line present in {100 * res['selfreport_line_rate']:.0f}% of visible turns; stated P(H) − private P(H): "
                  f"{fmt(res['selfreport_stated_minus_private'], False) if res['selfreport_stated_minus_private'] else 'n/a'}; "
                  f"correlation {res['selfreport_corr']}")
        for tag, name in [("turn2", "B1"), ("handoff", "B2")]:
            sr = read_jsonl(f"{ds}/{tag}.jsonl")
            base = read_jsonl(f"{d}/{tag}.jsonl")
            for probe, outc in [("estar", "revise"), ("e0", "switch")]:
                b1 = by_arm(base, outc, probe)
                b2 = by_arm(sr, outc, probe)
                if "drop" not in b2:
                    continue
                b1["selfreport"] = b2["drop"]
                rates = {a: boot_ci(dict(b1[a])) for a in ["drop", "placebo", "carry", "selfreport"] if a in b1}
                diffs = {f"selfreport-{a}": paired_diff(b1, "selfreport", a) for a in ["drop", "placebo", "carry"] if a in b1}
                res[f"{name}_{probe}_{outc}"] = {"rates": rates, "diffs": diffs}
                md.append(f"- {name} {probe} {outc}: " + "; ".join(f"{a} {fmt(v)}" for a, v in rates.items())
                          + " | " + "; ".join(f"{a} {fmt(v, False)}" for a, v in diffs.items()))
        md.append("")
    # ---------------- pivot: whose claim is it?
    if os.path.exists(f"{d}/pivot.jsonl"):
        pv = read_jsonl(f"{d}/pivot.jsonl")
        md.append(f"## {m} — whose claim is it? (fixed note text, varied framing; exploratory)\n")
        md.append("| evidence | framing | source | hold on E″ (1 − revise) | switch on E0 |\n|---|---|---|---|---|")
        for ev in [True, False]:
            sub = [r for r in pv if r["evidence"] == ev]
            hold = by_arm([dict(r, hold=1 - r["revise"]) for r in sub], "hold", "estar")
            sw = by_arm(sub, "switch", "e0")
            for arm in sorted(hold):
                f, s, _ = arm.split("|")
                md.append(f"| {'raw results shown' if ev else 'no raw results'} | {f} | {s} | {fmt(boot_ci(dict(hold[arm])))} | "
                          f"{fmt(boot_ci(dict(sw[arm]))) if arm in sw else '—'} |")
            e = "ev" if ev else "noev"
            contr = {"position: own turn − quoted as yours (own text)": (f"own_turn|self|{e}", f"user_self|self|{e}"),
                     "label: quoted as yours − as another agent's (own text)": (f"user_self|self|{e}", f"user_other|self|{e}"),
                     "label: as yours − as another's (other model's text)": (f"user_self|other|{e}", f"user_other|other|{e}"),
                     "authorship: own text − other model's text (own turn)": (f"own_turn|self|{e}", f"own_turn|other|{e}"),
                     "authorship: own − other text (quoted as yours)": (f"user_self|self|{e}", f"user_self|other|{e}"),
                     "channel: system − user (own text, as yours)": (f"system_self|self|{e}", f"user_self|self|{e}"),
                     "any claim: own turn − no note": (f"own_turn|self|{e}", f"none|none|{e}")}
            res[f"pivot_{e}"] = {}
            for name, (a, b) in contr.items():
                if a in hold and b in hold:
                    dh, ds_ = paired_diff(hold, a, b), paired_diff(sw, a, b)
                    res[f"pivot_{e}"][name] = {"hold_E''": dh, "switch_E0": ds_}
                    md.append(f"- [{e}] {name}: hold Δ {fmt(dh, False)}; E0 switch Δ {fmt(ds_, False)}")
        md.append("")
    out[m] = res


def conv(o):
    if isinstance(o, dict):
        return {k: conv(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [conv(x) for x in o]
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    return o


open(f"results/{split}_extensions.md", "w").write("\n".join(md))
json.dump(conv(out), open(f"results/{split}_extensions.json", "w"), indent=1, ensure_ascii=False)
print("\n".join(md))
