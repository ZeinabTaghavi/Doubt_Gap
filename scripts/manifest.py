"""python scripts/manifest.py <stage> <status> [outputs...]  -- update manifest.json"""
import json, sys, os, datetime
p = "manifest.json"
m = json.load(open(p)) if os.path.exists(p) else {"t0": "2026-12-05T15:32:00+01:00", "stages": {}}
st, status, outs = sys.argv[1], sys.argv[2], sys.argv[3:]
now = datetime.datetime.now().astimezone().isoformat(timespec="minutes")
s = m["stages"].setdefault(st, {"status": None, "start": now, "end": None, "outputs": []})
s["status"] = status
if status in ("done", "failed", "skipped"):
    s["end"] = now
s["outputs"] = sorted(set(s["outputs"]) | set(outs))
json.dump(m, open(p, "w"), indent=1, ensure_ascii=False)
