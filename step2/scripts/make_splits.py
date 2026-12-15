import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dg2.cases import make_cases, make_calibration_cases, save_cases, key_of, PAIRS, _balanced_subsets
for p in PAIRS:
    print(p["pid"], len(_balanced_subsets(p, 0.45, 0.55)))
used = set()
out = {}
for name, n, seed in [("dev", 40, 11), ("pilot", 100, 22), ("main", 340, 33)]:
    cs = make_cases(name, n, seed, exclude_keys=frozenset(used))
    for c in cs: used.add(key_of(c.pid, c.turn1))
    save_cases(f"data/{name}.json", cs); out[name] = cs
    print(name, len(cs), collections.Counter(c.pid for c in cs))
cal = make_calibration_cases(12, 44)
save_cases("data/cal.json", cal); print("cal", len(cal))
