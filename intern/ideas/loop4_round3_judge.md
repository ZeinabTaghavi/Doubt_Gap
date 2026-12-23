# Idea loop 4, round 3: judge (fresh sub-agent)

SCORE: 5/10

1. Main question. Squarely about what a harness should do; plainR − plain tests the sender-side cost of losing the reasoning, but E1 shows Qwen's belief barely depends on the reasoning at write time (B vs A at m = 0: 0.546 vs 0.536).

2. Novelty. Moderate. Scoring writer prompts by warranted revision against a placebo and the carry benchmark is new; conf is the obvious answer to Kwon (E1 C 82% vs E 86% predicts it); evid is Min & Chen's "facts, not reasoning" (E2 FN predicts it: 78% moderate / 23% neutral).

3. Rigour.
- Guard anchored to carry's 2% neutral rate, yet Bayes favours Y on the neutral probe in 19% of Qwen cases and full-information receivers sit at 20–23% (I, FN).
- Carry's 86% moderate rate beats every full-information receiver (I 60%, FN 78%). An evid note that works as intended (calibrated receiver) fails both the margin and the guard, so a P2 failure cannot be read.
- gpt-oss will almost certainly hit the room-check STOP (D 84 [81, 87], threshold 77).
- Power claim checks out at a true difference of 0 (paired SE ~2.0–2.4 points at S = 8), but at a C-like −4.6 power falls to ~50–70%.

4. Feasibility. Good (E3Runner.decision_n accepts any S; terse_summary has the agent write its own note; edits/matcher give proX units and mentioned findings). ~46 M Qwen tokens, 5–9 h on two servers. Gap: the labeller was validated on turn-1 reports, not conf/evid notes.

Changes:
1. Re-anchor the benchmark: add a cell forwarding all findings verbatim; set the neutral guard against that cell or Bayes; make the belief log-odds update (moderate minus neutral vs log 2) co-primary.
2. gpt-oss for P3 only; state power at plausible effects and size S or n.
3. Re-validate the labeller and matcher on ≥40 hand-labelled development notes written under the new prompts; pre-register mediators (stated % vs private belief, findings mentioned).
