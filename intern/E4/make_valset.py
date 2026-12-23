"""E4 development: build the blind parser-validation set (labeller sees notes, condition names and the turn-1
findings; never the parser's output). Usage: python intern/E4/make_valset.py <notes.jsonl>... -> intern/E4/validation/"""
import json, os, random, sys
sys.path.insert(0, "/home/iataghav/Doubt_Gap/step3")
sys.path.insert(0, "/home/iataghav/Doubt_Gap/intern/E4")
from dg3.cases import load_cases, PAIRS_BY_ID
from e4 import note_meta
cases = {c.cid: c for f in ["step3/data/pilot.json", "step3/data/dev50.json", "step3/data/dev.json"] for c in load_cases(f)}
rng = random.Random(4)
items, key = [], []
for path in sys.argv[1:]:
    for line in open(path):
        r = json.loads(line)
        c = cases[r["cid"]]
        p = PAIRS_BY_ID[c.pid]
        other = rng.choice(["plain", "placebo", "evid"])
        for kind in ("conf", other):
            n = dict(r["notes"][kind]); n.update(note_meta(n["text"], c, r["X"]))  # current frozen parsers
            iid = f"n{len(items):03d}"
            items.append({"id": iid, "conditions": [p["A"], p["B"]], "X": p[r["X"]],
                          "findings": [f"{i + 1}. {f}" for i, f in enumerate(c.turn1)], "note": n["text"]})
            key.append({"id": iid, "cid": r["cid"], "kind": kind, "X": r["X"], "dx": n["dx"],
                        "stated_pct_x": n["stated_pct_x"], "mentioned": [c.turn1.index(f) + 1 for f in n["mentioned"]]})
os.makedirs("intern/E4/validation", exist_ok=True)
order = list(range(len(items))); rng.shuffle(order)
json.dump([items[i] for i in order], open("intern/E4/validation/val_items.json", "w"), indent=1, ensure_ascii=False)
json.dump(key, open("intern/E4/validation/val_key.json", "w"), indent=1)
print(len(items), "items")
