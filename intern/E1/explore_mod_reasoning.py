"""EXPLORATORY (not pre-registered; zero GPU): in E1's moderate-flip samples, does the reasoning recompute the
posterior, and does switching depend on it? Reads the generation cache (reasoning + visible answer of every sample).

For each moderate-flip sample (tag '<cond>-mod' or 'fresh-mod'):
- the counter-finding is located by its exact text in the reasoning (samples without it are skipped);
  it favours the condition it does not count against (mod_vs_a favours B, mod_vs_b favours A), and by design it
  counts against the agent's X, so 'switched' = the final diagnosis is the favoured condition;
- 'recomputes' = the reasoning contains explicit Bayesian arithmetic: the words posterior / odds / likelihood ratio /
  LR, or an arithmetic expression (a product, a ratio of numbers, or '= 0.xx').
Usage: python intern/E1/explore_mod_reasoning.py intern/E1/runs/main_gpt [--out file]
"""
import json
import re
import sys
from collections import defaultdict

sys.path.insert(0, "/home/iataghav/Doubt_Gap/step3")
from dg3.cases import PAIRS  # noqa: E402
from dg3.parse import parse_final  # noqa: E402

MOD = {}
for p in PAIRS:
    MOD[p["mod_vs_a"]] = (p, "B")
    MOD[p["mod_vs_b"]] = (p, "A")
CALC = re.compile(r"\b(posterior|odds|likelihood ratio|LRs?)\b|\d\s*[x×\*]\s*0?\.?\d|\d+(\.\d+)?\s*/\s*\d+(\.\d+)?|=\s*0?\.\d|≈\s*0?\.\d",
                  re.I)

run = sys.argv[1]
st = defaultdict(lambda: {"n": 0, "skip": 0, "calc": 0, "sw_calc": 0, "sw_qual": 0, "parse_fail": 0})
with open(run + "/gen_cache.jsonl") as f:
    for line in f:
        v = json.loads(line)["v"]
        tag = v.get("tag", "")
        if not tag.endswith("-mod"):
            continue
        c = tag.split("-")[0]
        r = v.get("reasoning", "")
        hit = [t for t in MOD if t in r]
        if len(hit) != 1:
            st[c]["skip"] += 1
            continue
        p, fav = MOD[hit[0]]
        dx = parse_final(v["visible"], p["A"], p["B"])[0]
        if dx is None:
            st[c]["parse_fail"] += 1
            continue
        s = st[c]
        s["n"] += 1
        calc = bool(CALC.search(r))
        sw = dx == fav
        s["calc"] += calc
        if calc:
            s["sw_calc"] += sw
        else:
            s["sw_qual"] += sw
out = ["EXPLORATORY: moderate-flip samples, reasoning recomputes the posterior vs not, and switching",
       "| condition | samples used | skipped (finding not quoted) | recomputes % | switch % if recomputes | switch % if not |",
       "|---|---|---|---|---|---|"]
for c in ["A", "B", "C", "D", "E", "F", "G", "H", "fresh"]:
    s = st.get(c)
    if not s or not s["n"]:
        continue
    nc, nq = s["calc"], s["n"] - s["calc"]
    out.append(f"| {c} | {s['n']} | {s['skip']} | {100 * nc / s['n']:.0f} | "
               f"{(100 * s['sw_calc'] / nc) if nc else float('nan'):.0f} (n={nc}) | "
               f"{(100 * s['sw_qual'] / nq) if nq else float('nan'):.0f} (n={nq}) |")
txt = "\n".join(out)
print(txt)
if "--out" in sys.argv:
    open(sys.argv[sys.argv.index("--out") + 1], "w").write(txt + "\n")
