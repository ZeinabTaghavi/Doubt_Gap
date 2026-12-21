# Idea loop 1, round 1: generator proposal

1. One-line idea
"Echo transplant": edit finished E1 transcripts at the decision point and probe them again. The edits blank the agent's later replies, swap in replies that act on X or on Y, or add doubt late.

2. What it tests
Belief drifts over neutral turns even when the reasoning is kept (Qwen pilot: A +0.03, B +0.06). The template drops the reasoning of later turns, so the agent's own replies, all acting on X, are what it leaves itself.
- H-echo says the drift comes from the agent reading its own replies. It is falsified if swapping in same-pair replies that act on Y instead of X moves neither belief nor switching.
- H-online says the lost switching is a deficit at decision time. It is falsified if adding the reasoning or the carry line at the probe does not restore switching.
- A belief probe after the counter-finding tests the gpt-oss pattern: is the harm in belief, or only in action?

3. Design
Cases: the first 200 valid E1 main cases per model. The m = 3 contexts are rebuilt from cases.jsonl, so there are no new conversations. Branches:
- B0: B probed again, unedited.
- B-blank: each later reply becomes "(Reply recorded in the chart.)".
- B-swapX and B-swapY: replies taken from another case of the same disease pair that chose X or Y. The neutral user turns are identical within a pair, so the swapped replies fit.
- B+notes: the turn-1 reasoning added late.
- B+line: the carry line added at the probe.
- A0, D0 and E0 (early carry), probed again unedited, and D+line (late carry).

Probes on each branch: belief K = 3 with and without thinking; moderate flip S = 4; neutral S = 1; belief after the counter-finding (moderate finding plus the probability question, K = 2). The main belief measure is the thinking probe for Qwen and the no-thinking probe for gpt-oss, whose thinking belief barely moves in E1.
Reuse dg3. Build surgery.py (rebuild, edit, pick a donor case of the same pair, diagnosis and sex), the after-counter-finding belief probe and render tests. Develop on pilot transcripts.

4. Cost
- Qwen: about 17k tokens per branch per case, 34 M in total, about 5 h on two servers (20 GPU-h).
- gpt-oss: about 1 h (4 GPU-h).
- Development: about 1 h.
- Total: about 7 h wall-clock and 26 GPU-h. It starts after E1 Qwen finishes.

5. Rules (m = 3, paired, 95% bootstrap, per model)
- R1 echo is causal: belief swapX − swapY ≥ 0.05 and switching swapY − swapX ≥ 10 points, intervals above 0.
- R2 echo carries the drift: B0 − B-blank ≥ 0.03 (tested only if the E1 B drift is ≥ 0.03).
- R3 own voice: B0 − swapX ≥ 0.03.
- R4 late repair: switching B+line − B0 ≥ 10 points, and D+line within 5 points of E0.
- R5 the harm is in action: switching A0 − B0 ≥ 10 points, while belief after the counter-finding differs by < 0.03.

Stop rule: if R1 fails in both models, the agent's own replies do not carry the rise. End this line and test turn count next. If B0 differs from E1 B by more than 0.03, fix the instrument before reading any result.

6. Risks and controls
- The placeholder text is unnatural, so read B-blank only next to the swapped branches.
- Donor replies may mention findings the case never had. This is balanced in swapX − swapY but confounds R3.
- swapY contradicts the turn-1 answer. Log probe answers that notice this.
- Some cases will have no donor. Exclude them and report how many.
- gpt-oss ceiling: A switching is 96%, which leaves 15 points.
- Power: n = 200 and S = 4 give 95% interval half-widths near 0.012 for belief and 6 points for switching.
