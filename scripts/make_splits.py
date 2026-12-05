"""Build case splits. Usage: python scripts/make_splits.py <level>
level 0 = default difficulty; level 1 = raised once (more tests, cue noise)."""
import sys, time
sys.path.insert(0, ".")
from clinic.engine import Difficulty, build_split, save_split

LEVELS = {0: Difficulty(), 1: Difficulty(n_tests=12, cue_noise=0.15, n_turn1_tests=(4, 5), prior_sensitive=0.9),
          2: Difficulty(n_tests=14, cue_noise=0.30, n_turn1_tests=(5, 6), prior_sensitive=0.9)}
lvl = int(sys.argv[1]) if len(sys.argv) > 1 else 0
d = LEVELS[lvl]
for name, nf, nc, seed in [("dev", 8, 40, 101), ("premise", 10, 30, 202), ("main", 30, 300, 303)]:
    t = time.time()
    fams, cases = build_split(f"{name}L{lvl}", nf, nc, d, seed + 1000 * lvl)
    save_split(f"data/{name}_L{lvl}.json", fams, cases, d)
    print(name, len(cases), f"{time.time()-t:.1f}s")
