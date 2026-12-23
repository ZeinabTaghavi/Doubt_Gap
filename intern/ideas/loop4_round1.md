# Idea loop 4, round 1: generator proposal (while E3 runs)

**1. One-line idea**
The first agent writes its own handoff note under four harness prompts (plain; state your confidence; list the evidence, don't argue; argue the other side), with or without its hidden reasoning in view. The receiver is scored on whether it revises when Bayes says it should.

**2. What it tests and why it matters**
E1–E3 forwarded the turn-1 answer as the note. Real harnesses instead tell an agent to write one. Hypotheses it could falsify:
- H-room: a note written for a successor still blocks revision.
- H-conf/evid/alt: one of these instructions restores revision without making the receiver switch on neutral findings, and matches E1's probed carry line.
- H-reason: a writer that can see its hidden reasoning writes a less harmful note.
- H-manufacture: without its reasoning, the writer overstates its confidence (Kwon's effect, inside one agent). With reasoning present (E1 C), Qwen's stated confidence had a median of 55%.

**3. Design**
- Cases: E1's 277 Qwen and 319 gpt-oss valid cases. Turn 1, X and the private belief are reused. Each model writes and reads its own notes.
- Writer, after turn 1: "You are handing this patient over; write your handoff note", plus the instruction. Notes: plain, conf, evid, alt; plus plainR and confR, where the turn-1 reasoning is kept as E1's A block.
- Receivers (E1's D setup): plain, plainR, conf, evid, alt, plain+carry. Belief K = 3 at m = 0 and 3; moderate S = 4 and neutral S = 2 at m = 3. Bayes favours Y after the moderate finding in every case.
- Note measures, no GPU: stated percentage, findings mentioned (E2 matcher), proX units (E3 labeller).
- Build: e4.py on E3's runner. Wording tuned on 20 development cases only.

**4. Cost on 4 GPUs**
- Qwen: about 36 M tokens (6 cells × 277 cases × ~20k, plus the notes), about 7 h on two servers.
- gpt-oss: about 40 M tokens, under 1 h on four 1-GPU servers, run first.
- The development notes are small enough to run on E3's servers now.

**5. Pre-registerable rules** (Qwen reader; paired bootstrap; Holm over P1–P5)
- Room check first: moderate switching, (plain+carry) − plain. If its 90% CI lies within ±6 points, STOP: written notes don't harm.
- P1–P3: conf, evid and alt each beat plain on moderate switching (> 0). Each counts only if the 90% upper bound of the rise in neutral switching is below 8 points. A cell that holds is "as good as probing" if the lower bound of its difference from plain+carry is above −6 points.
- P4: plainR − plain > 0.
- P5: stated confidence in X, conf − confR > 0.
- Secondary: inflation; plain vs E1 D; gpt-oss (E2 predicts evid helps and conf does not).
- Stop rules: drop any cell under 90% compliance on development notes. If P1–P3 all fail, harnesses must measure confidence themselves.

**6. Main risks and controls**
- Each cell changes the whole note. That is intended, since the harness chooses the whole prompt; mediator analyses are exploratory.
- Writers may change their diagnosis: sensitivity analysis on the cases where every note keeps X.
- R changes only the writer's context; the receiver sees only the note.
- Power: about 7 points; E − D was 36.
- Relation to E3: if E3 puts the harm in the X arguments, evid and alt should repair it; if in the verdicts, conf should. E4's verdicts stand either way.
