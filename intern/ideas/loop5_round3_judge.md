# Idea loop 5, round 3: judge (fresh sub-agent)

SCORE: 6/10

1. Main question. Moves the harness question forward: a cheap deployable reader-side fix next to E4's writer-side prompts, independent of E4's outcome. Nothing on where the rise comes from outside the m = 0 handoff; Qwen the only primary reader. The mechanism claim (H-steer vs H-source) is where the design is weak.

2. Novelty. Moderate to low: "compute explicitly" and "an opinion is not evidence" are standard debiasing prompts; reader-side mirror of Min & Chen's pruning. New: aimed at the argument effect E3 isolated with frozen edits.

3. Rigour.
- Rules interpretable as harness results: O switches 58% on the 230 cases (room); guard fixed (178 cases where Bayes still favours X); neutral filler; power arithmetic checks out (~5 points, ~0.1 logits).
- Mechanism reading confounded: (a) on O, compute also corrects the note's misquoted numbers (E3 O − C +0.158 logits, as large as the argument effect +0.189), so P1 holds / P2 fails does not show H-steer; (b) both hypotheses predict compute helps ("only the findings are evidence" is half a compute instruction); (c) no reading given for the likely "both hold".
- C−Ax dropped from the instruction arms: a general deliberation boost cannot be told apart from removing the argument's specific harm.
- P3 close to a tautology (telling the model to compute Bayes moves stated belief toward Bayes under either hypothesis); "towards Bayes" undefined (signed or absolute?).

4. Feasibility. Good: E3's edits.py, E4's belief-after-moderate probe moved to m = 0, one system-prompt slot. ~32k generations matches E3's measured rate (~8.5 h wall); compute arms lengthen traces, so 14 h realistic; truncation check needed.

Changes:
1. Run compute × discount on C and C−Ax (numbers held equal); primary mechanism rule = instruction × argument interaction (does the instruction shrink (C−Ax) − C?) on logit belief after the moderate finding (no ceiling). Keep the 2×2 on O as the deployment rule.
2. Make the trace decomposition the discriminator and pre-register it: X answers split into biased calculation (H-steer) vs correct posterior then overridden (H-source); run it first at zero GPU cost on E3's O/C/C−Ax traces; write readings for all four P1/P2 outcomes.
3. Make discount a pure source statement (no procedure), length-matched; replace P3 with the error in the parsed calculation (pre-registered rule for unparseable traces), or at least absolute logit error.
