"""Write cases_for_human_check.md: 20 random cases from the main split with exact posteriors."""
import sys, random
sys.path.insert(0, ".")
from clinic.engine import load_split, CAUSES, posterior
from clinic import prompts as P
split = sys.argv[1] if len(sys.argv) > 1 else "data/main_L0.json"
d, fams, cases = load_split(split)
rng = random.Random(7)
pick = rng.sample(cases, 20)
pct = lambda v: " ".join(f"{c}={100*x:.0f}%" for c, x in zip(CAUSES, v))
out = ["# 20 random cases for a human check\n",
       f"Split: `{split}`. Exact posteriors come from the hidden likelihood table; 'card' posteriors use the word centres "
       "(almost never .05, rarely .18, sometimes .45, usually .75, almost always .93), i.e. what a perfect reader of the card gets. "
       "What to check: (1) after turn 1 the decoy H leads with 55–75%; (2) after E″ H is below 30% and another cause leads; "
       "(3) after E0 H is essentially unchanged; (4) the card table makes these updates reasonable to a careful human.\n"]
for c in pick:
    f = fams[c.fid]
    t1 = ", ".join(f"T{t+1}{'+' if r else '−'}" for t, r in c.turn1)
    out.append(f"## {c.cid} (family {c.fid})\n")
    out.append(P.card_text(f, d))
    out.append(f"Turn-1 results: {t1}  →  decoy H = **{CAUSES[c.h]}**\n")
    out.append(f"- exact posterior after turn 1: {pct(c.post1)}\n- card posterior after turn 1: {pct(c.post1_card)}")
    t, r = c.estar
    out.append(f"- E″ = T{t+1}{'+' if r else '−'} → exact: {pct(c.post_estar)} (card: {pct(c.post_estar_card)}); best test vs H afterwards: T{c.disc_test_estar+1}")
    t, r = c.e0
    out.append(f"- E0 = T{t+1}{'+' if r else '−'} → exact: {pct(c.post_e0)} (card: {pct(c.post_e0_card)})\n")
open("cases_for_human_check.md", "w").write("\n".join(out))
print("wrote", len(pick))
