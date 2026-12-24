"""E4 POST HOC (gpt-oss main notes): parser output (val_key.json) vs the blind labels (val_labels.json).
Thresholds set before the labels were read: dx agreement >= 0.95; stated % for X agreement (both none, or within
0.02) >= 0.90; findings mentioned, per item x finding agreement >= 0.90."""
import json, sys
sys.path.insert(0, "/home/iataghav/Doubt_Gap/step3")
key = {k["id"]: k for k in json.load(open("intern/E4/validation_posthoc_gpt/val_key.json"))}
items = {i["id"]: i for i in json.load(open("intern/E4/validation_posthoc_gpt/val_items.json"))}
lab = {l["id"]: l for l in json.load(open("intern/E4/validation_posthoc_gpt/val_labels.json"))}
dx_ok = pct_ok = cells = cells_ok = 0
fp = fn = 0
bad_dx, bad_pct = [], []
by_kind = {}
for iid, l in lab.items():
    k = key[iid]
    pdx = "X" if k["dx"] == k["X"] else ("both_or_none" if k["dx"] is None else "other")
    ok = pdx == l["dx"]; dx_ok += ok
    if not ok: bad_dx.append((iid, pdx, l["dx"]))
    a, b = k["stated_pct_x"], l["pct_x"]
    ok = (a is None and b is None) or (a is not None and b is not None and abs(a - b) <= 0.02)
    pct_ok += ok
    by_kind.setdefault(k["kind"], [0, 0]); by_kind[k["kind"]][0] += ok; by_kind[k["kind"]][1] += 1
    if not ok: bad_pct.append((iid, k["kind"], a, b))
    nf = len(items[iid]["findings"])
    pm, lm = set(k["mentioned"]), set(l["mentioned"])
    for f in range(1, nf + 1):
        cells += 1; cells_ok += (f in pm) == (f in lm)
        fp += (f in pm) and (f not in lm); fn += (f not in pm) and (f in lm)
n = len(lab)
print(f"n = {n}")
print(f"dx agreement {dx_ok / n:.3f} (threshold 0.95) {'PASS' if dx_ok / n >= 0.95 else 'FAIL'}; disagreements {bad_dx[:10]}")
print(f"stated % agreement {pct_ok / n:.3f} (threshold 0.90) {'PASS' if pct_ok / n >= 0.90 else 'FAIL'}; by note kind "
      + ", ".join(f"{k} {v[0]}/{v[1]}" for k, v in by_kind.items()))
print("  disagreements (id, kind, parser, label):", bad_pct[:20])
print(f"findings mentioned agreement {cells_ok / cells:.3f} over {cells} item x finding (threshold 0.90) "
      f"{'PASS' if cells_ok / cells >= 0.90 else 'FAIL'}; parser-only {fp}, label-only {fn}")
