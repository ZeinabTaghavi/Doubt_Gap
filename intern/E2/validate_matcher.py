"""Matcher validation against hand labels on 40 development (pilot) notes. Usage: python intern/E2/validate_matcher.py"""
import json, os, sys
sys.path.insert(0, "/home/iataghav/Doubt_Gap/step3"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dg3.cases import load_cases  # noqa
from matcher import mentioned  # noqa
S3 = "/home/iataghav/Doubt_Gap/step3/"
cases = {c.cid: c for f in ("data/pilot.json", "data/pilot3.json") for c in load_cases(S3 + f)}
recs = {}
for m, run in (("gpt", "runs/pilot_gpt"), ("qwen3", "runs/pilot_qwen3")):
    for l in open(S3 + run + "/cases.jsonl"):
        r = json.loads(l); recs[(m, r["cid"])] = r
SET = sys.argv[1] if len(sys.argv) > 1 else "notes"   # "notes" (tuning set, 40) or "holdout" (30)
H = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "handlabels.json")))[SET]
tot = {}
errs = []
for h in H:
    c = cases[h["cid"]]; r = recs[(h["model"], h["cid"])]
    got = set(mentioned(r["turn1"]["visible"], c.turn1)); want = {c.turn1[i] for i in h["mentioned_idx"]}
    for f in c.turn1:
        k = ("tp" if f in got and f in want else "fp" if f in got else "fn" if f in want else "tn")
        for key in (h["model"], "all"):
            tot.setdefault(key, {"tp": 0, "fp": 0, "fn": 0, "tn": 0})[k] += 1
        if k in ("fp", "fn"):
            errs.append((h["model"], h["cid"], k, f))
for key, t in tot.items():
    rec = t["tp"] / (t["tp"] + t["fn"]); prec = t["tp"] / (t["tp"] + t["fp"]); acc = (t["tp"] + t["tn"]) / sum(t.values())
    print(f"{key}: recall {rec:.3f} precision {prec:.3f} accuracy {acc:.3f} {t}")
for e in errs:
    print("  ", *e)
