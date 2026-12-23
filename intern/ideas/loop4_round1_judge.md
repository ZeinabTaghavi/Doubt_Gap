# Idea loop 4, round 1: judge (fresh sub-agent)

SCORE: 6/10

1. Main question. Squarely on "what should a harness do": from forwarding the turn-1 answer (E1–E3) to the realistic case where the agent writes its own note; plainR vs plain is a sender-side test of losing the reasoning. Adds little on where the rise comes from; two arms are largely predictable (conf ≈ a self-stated carry line; P5 already measured: E1 B vs A at m = 0, 0.546 vs 0.536).

2. Novelty. Moderate. Scoring sender instructions by the receiver's revision against exact Bayes is new; the instructions themselves are classic debiasing.

3. Rigour. Room check and neutral guard good; whole-prompt comparisons legitimate. But P1–P3 test only against plain (weakest bar); non-inferiority to plain+carry only secondary. No placebo instruction (longer, more careful note). "Answers Y" against Bayes on all findings mixes omission with prose. Notes under alt/conf naming Y or both make switching ill-defined; compliance undefined. gpt-oss has no room (D 84%, E 87%).

4. Feasibility. Good (pipeline.conversation accepts any text; terse_summary already has the agent write its own note; E2 matcher and E3 labeller give note measures). ~40 M Qwen tokens, 5–8 h on two servers.

Changes:
1. Non-inferiority to plain+carry as the primary test; add an evid+conf cell; make P5 secondary or drop it.
2. Add a length-matched placebo instruction; pre-register compliance (conf: parsable % for X; evid: zero proX units by E3's labeller).
3. Define the outcome per note (notes whose working diagnosis is not X reported separately; moderate minus neutral Y rate); add Bayes on the findings each note mentions; replace gpt-oss with a third reasoning family that has room.
