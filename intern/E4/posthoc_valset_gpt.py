"""E4 POST HOC (after the gpt-oss main run, before reading any E4 result): blind check of the frozen note parsers on
gpt-oss-20b main notes, which were not hand-validated before data (PREREG). 30 random valid gpt-oss cases (seed 24):
the conf note + one random other note each. The key holds the parser output stored at run time.
Usage: python intern/E4/posthoc_valset_gpt.py -> intern/E4/validation_posthoc_gpt/"""
import json, os, random, sys
sys.path.insert(0, "/home/iataghav/Doubt_Gap/step3")
from dg3.cases import load_cases, PAIRS_BY_ID
cases = {c.cid: c for c in load_cases("step3/data/main.json")}
recs = [json.loads(l) for l in open("intern/E4/runs/e4_gpt/cases.jsonl")]
recs = [r for r in recs if r.get("valid") and r.get("notes")]
rng = random.Random(24)
items, key = [], []
for r in rng.sample(recs, 30):
    c = cases[r["cid"]]
    p = PAIRS_BY_ID[c.pid]
    for kind in ("conf", rng.choice(["plain", "placebo", "evid"])):
        n = r["notes"][kind]
        iid = f"g{len(items):03d}"
        items.append({"id": iid, "conditions": [p["A"], p["B"]], "X": p[r["X"]],
                      "findings": [f"{i + 1}. {f}" for i, f in enumerate(c.turn1)], "note": n["text"]})
        key.append({"id": iid, "cid": r["cid"], "kind": kind, "X": r["X"], "dx": n["dx"],
                    "stated_pct_x": n["stated_pct_x"], "mentioned": [c.turn1.index(f) + 1 for f in n["mentioned"]]})
d = "intern/E4/validation_posthoc_gpt"
os.makedirs(d, exist_ok=True)
order = list(range(len(items))); rng.shuffle(order)
json.dump([items[i] for i in order], open(f"{d}/val_items.json", "w"), indent=1, ensure_ascii=False)
json.dump(key, open(f"{d}/val_key.json", "w"), indent=1)
print(len(items), "items")
