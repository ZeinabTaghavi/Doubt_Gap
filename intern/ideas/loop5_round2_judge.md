# Idea loop 5, round 2: judge (fresh sub-agent)

SCORE: 6/10

1. Main question. Straight at what a harness should do: a reader-side fix next to E4's writer-side prompts, independent of E4's outcome. But m = 0 only, handoff only, Qwen-only rules; nothing new on where the rise comes from; H-steer is not what P1/P2 test.

2. Novelty. Moderate to low: "recompute; treat the colleague's view as a hypothesis" is standard debiasing, the reader-side mirror of Min & Chen's pruning. New: testing it against an effect E3 isolated with frozen edits.

3. Rigour.
- The instruction bundles a procedure (list and combine), a discount ("hypothesis, not evidence") and a decision rule ("choose the more probable"); P1 can hold through any one, so H-steer stays untested.
- The neutral guard is miscalibrated: 46/277 cases have Bayes on the mentioned findings < 0.5 and 53 exact ties; a correct reader should switch there (YLC answers Y in 24% of them vs 1% after C); a working instruction could fail the 8-point guard.
- P2 hits the ceiling: C−Ax 84.5%, 72% of qualifying cases 4/4; the ±5 check needs a 90% CI ~±2.4 wide; the fallback (belief at m = 0) is taken before any decision and may not be covered by "before each decision".
- The placebo is not neutral ("safety" pulls toward the more dangerous condition) and not length-matched (8 vs 40 words).
- Counts and power check out: 214/277 qualify, ~305 with E4 cases, 80% power at ~4.4 points.

4. Feasibility. Good (edits.py regex, one system-prompt string). "List every finding" with 3000-token budget lengthens traces: expect 13–17 h; the none arm cannot reuse E3's cache.

Changes:
1. Split the instruction into compute-only and discount-only arms (or 2×2); pre-register the posterior parsed from each trace vs exact Bayes on the mentioned findings as the mediator.
2. Count only unwarranted neutral switching in the guard (cases where Bayes on the mentioned findings still favours X); for P2 use logit belief after the moderate finding or an LR 1.5 counter-finding.
3. Put real notes (O, or E4's plain notes) in the primary test, with E1's carry line as a benchmark arm; replace the placebo with a content-neutral, length-matched one.
