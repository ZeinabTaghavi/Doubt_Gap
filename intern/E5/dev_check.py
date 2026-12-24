"""E5 development check from a run's gen_cache: truncation (thinking cut at the budget) per arm and probe type,
thinking length, and manipulation-check rates. Usage: python intern/E5/dev_check.py <run dir>"""
import collections, json, re, sys
sys.path.insert(0, "/home/iataghav/Doubt_Gap/intern/E5")
from e5 import COLLEAGUE, CALC, OPINION
run = sys.argv[1]
st = collections.defaultdict(lambda: collections.Counter())
lens = collections.defaultdict(list)
for line in open(f"{run}/gen_cache.jsonl"):
    v = json.loads(line)["v"]
    t = v.get("tag", "")
    if t == "belief":
        kind = "belief"
        arm = "?"
    elif t.startswith("e5-"):
        parts = t.split("-")
        arm = parts[-2]
        kind = parts[-1].rstrip("0")
    else:
        continue
    rs = v.get("reasoning") or ""
    key = (arm, kind)
    st[key]["n"] += 1
    st[key]["forced"] += bool(v.get("forced"))
    st[key]["calc"] += bool(CALC.search(rs))
    st[key]["colleague"] += bool(COLLEAGUE.search(rs))
    st[key]["opinion"] += bool(OPINION.search(rs))
    lens[key].append(len(rs))
for k in sorted(st):
    c = st[k]
    n = c["n"]
    print(f"{k[0]:8s} {k[1]:7s} n={n:4d} cut={c['forced'] / n:.3f} calc={c['calc'] / n:.2f} "
          f"colleague={c['colleague'] / n:.2f} opinion={c['opinion'] / n:.2f} think_chars_median={sorted(lens[k])[n // 2]}")
