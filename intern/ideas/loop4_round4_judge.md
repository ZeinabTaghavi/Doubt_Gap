# Idea loop 4, round 4: judge (fresh sub-agent)

SCORE: 6/10

1. Main question. Tests what the sender should write (untried direction); complementary to E3 (E3 edits notes by rule; E4 asks whether a harness prompt gets the writer to produce such notes). P1 (plain worse than full) is close to certain (E1 D 50% vs E2 FL 75%). plainR carries little: Qwen m = 0 belief barely depends on the reasoning (A 0.536, B 0.546); gpt-oss's A − B harm happened at the decider, and its handoff harm is near ceiling (FL 90% vs D 86%), so P4b is almost sure to fail.

2. Novelty. Moderate: conf answers Kwon, evid is Min & Chen's facts-only summary; new is scoring them against exact Bayes and warranted revision, and comparing a self-stated confidence with E1's probed carry line.

3. Rigour.
- Err underpowered: paired logit SD 0.64–0.76 in E1, SE ≈ 0.035 at n = 400; power at a true +0.08 vs the +0.17 margin ~0.6–0.75 before the joint requirement. K = 6 shrinks only the probe-noise part. E1's carry line sits ~+0.14 logits above FL on the neutral branch, so conf could fail on Err while beating full on switching.
- Raw switching flatters full: full answers Y on the neutral probe 14% of the time; written notes ~0–2%.
- evid passes almost by construction if compliance means "lists all findings, no pro-X units"; excluding non-compliant notes is selection after treatment.
- No placebo: a pass cannot be credited to the prompt's content rather than effort or length.

4. Feasibility. Good (terse_summary, decision_n any S, E2 matcher, E3 labeller). 66 M tokens ≈ 7–8 h after E3 frees GPUs 4–7.

Changes:
1. One well-powered primary measuring discrimination (moderate vs neutral); Err secondary or margin a stated fraction of the plain − full gap (~0.65 logits); show joint power ≥ 0.8 from E1's paired SDs.
2. Replace plainR/P4 with a length-matched "thorough, well-organised note" placebo; drop gpt-oss or use it only to replicate P2/P3.
3. Intention to treat: analyse every note as written; compliance gates the prompt on development notes only; report completeness, stated % vs private belief and pro-X units as outcomes.
