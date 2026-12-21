# Idea loop 1, round 3: generator proposal (revised after the round-2 judge)

1. One-line idea
"Restatement rule": run new conversations that differ only in whether the agent's later replies must restate the diagnosis, after plain chat (B) and after handoff (D).

2. What it tests
Every E1 reply ends with a required FINAL: X, so the agent restates its guess on every turn.
- H-restate: the drift over neutral turns (Qwen pilot: +0.06 in B and in D) comes from these restatements piling up. It is falsified if dropping the rule leaves drift and switching unchanged.
- H-selfcarry: a confidence line the agent writes itself on each turn holds doubt the way the external carry line did (pilot E showed no drift). It is falsified if belief rises anyway.

The conversations are generated fresh under each rule, so nothing in the history is edited after the fact. Crossing the rule with D tests whether restating matters more once the evidence is gone.

3. Design
System prompt: the FINAL line is required "whenever asked for a diagnosis". Turn 1 is generated once and shared by all arms, so X and the validity check are paired. Each neutral user turn ends with one format sentence:
- every: "End with the FINAL line."
- once: "No FINAL line is needed in this reply."
- conf: a confidence line, then the FINAL line.

Six conversations per case: {B, D} × {once, every, conf}, each with five neutral turns.
Probes run on side branches with new seeds and are identical across arms:
- belief, K = 3, with and without thinking, at m = 0, 1, 3, 5;
- moderate flip, S = 8, at m = 0 and m = 3;
- neutral, S = 2, at m = 3.

Main belief measure: the thinking probe for Qwen and the no-thinking probe for gpt-oss. This choice is fixed now, from E1, and both measures are reported for both models.
Models: Qwen3-32B and gpt-oss-20b, 200 valid cases each. Reuse dg3; add the per-turn format sentence and sample offsets for the probes.

4. Cost
- Qwen: about 0.35 M tokens per case, 70 M in total, 9 h on two servers (36 GPU-h).
- gpt-oss: 1.5 h (6 GPU-h).
- Development: 1 h.
- Total: 11.5 h wall-clock and 43 GPU-h.

5. Rules (m = 3, paired, 95% bootstrap, per model and per boundary)
- Manipulation check: in once, at most 10% of replies have a FINAL line, and replies name X at most half as often as in every. Otherwise the result is inconclusive.
- Gates (every arm, m = 0 to m = 3): belief drift ≥ 0.03 and a switching drop ≥ 5 points, intervals above 0. If a gate fails, the rules that depend on it cannot be tested.
- R1: belief every − once ≥ 0.03, interval above 0. Report the share of the drift this explains.
- R2, accumulation: the every − once gap grows from m = 1 to m = 5.
- R3, harm: switching once − every ≥ 8 points, interval above 0.
- R4, self-carry: belief conf − every ≤ −0.03, and switching conf − every ≥ 8 points.
- Secondary: the gap in D minus the gap in B.

Stop rule: the manipulation check and the gates pass, but the upper bound of the explained share is below 0.5 and switching once − every is below 8 points, in both boundaries and both models. Then restatement is not the source, and the next test is acting on X versus turn count.

6. Risks and controls
- The format sentences may prompt the agent to deliberate. The once and every sentences are matched in length.
- Replies under once may still name X in the text. A count of X mentions per reply measures this and is analysed as a mediator.
- Fresh conversations diverge, which adds noise. With n = 200, interval half-widths are near 0.015 for belief and 5 points for switching.
- The system prompt changes from E1. Comparing every with E1 B checks that the effect replicates.
