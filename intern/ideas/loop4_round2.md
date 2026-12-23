# Idea loop 4, round 2: generator proposal (revised after the round 1 judge)

**1. One-line idea**
The first agent writes its own handoff note under one of several harness prompts: plain; a length-matched "thorough, well-organised" placebo; state your confidence; list the evidence without arguing; or both. It writes with or without its hidden reasoning in view. Can any prompt keep revision as well as the probed carry line?

**2. What it tests and why it matters**
E1–E3 forwarded the turn-1 answer as the note; real harnesses tell a writer what to write. Hypotheses it could falsify:
- H-room: a note written for a successor still blocks revision.
- H-prompt: a writer prompt matches E1's carry line and beats the generic placebo.
- H-reason: a writer that can see its hidden reasoning writes a less harmful note.

**3. Design**
- Each model reads its own notes:
  - Qwen3-32B: E1's 277 cases, turn 1 reused.
  - A third reasoning family replaces gpt-oss, which has no room (D 84%, E 87%). First choice Phi-4-reasoning-plus (14B, one A6000, needs download); fallback Magistral-Small-2509 (24B, two A6000s). The model is kept only if E − D ≥ 15 points on 40 development cases; it then runs about 250 valid main cases.
- Cells:
  - plain;
  - placebo;
  - plainR (turn-1 reasoning kept as E1's A block);
  - conf;
  - evid;
  - evid+conf;
  - plain+carry (E1's line).
- Receivers as in E1's D. Belief K = 3 at m = 0 and 3; moderate S = 4 and neutral S = 2 at m = 3.
- Outcome: the moderate minus the neutral Y rate at m = 3, on notes whose working diagnosis is X. Other notes are reported separately.
- Compliance, at least 90% of development notes:
  - conf cells: a percentage for X that parses;
  - evid cells: zero proX units by E3's labeller;
  - placebo: median length within ±20% of evid's.
- Build: e4.py on E3's runner, plus an adapter for the new model.

**4. Cost on 4 GPUs**
- Qwen: about 41 M tokens (7 cells × 277 × ~20k, plus notes), about 7.5 h.
- Third family: about 45 M tokens with the pilot, about 2-3 h for Phi or about 6 h for Magistral.
- The download and the adapter can be done during E3.

**5. Pre-registerable rules** (per model; paired bootstrap; Holm over P1–P4)
- Room check: (plain+carry) − plain must be at least 12 points. Otherwise STOP for that model: a written note removes the harm.
- P1–P3 (conf, evid, evid+conf), intersection-union. A cell holds if it is non-inferior to plain+carry (lower 95% bound above −6 points) and also beats the placebo.
- P4: plainR − plain > 0.
- Secondary:
  - omission (Bayes on the mentioned findings minus full Bayes) and prose (belief minus Bayes on the mentioned findings);
  - placebo − plain;
  - stated percentage vs private belief.
- Stop rules:
  - a cell that still fails compliance after one revision on development cases is dropped;
  - if no third family has room, only the Qwen verdicts stand, and the third family is reported as a generality null.

**6. Main risks and controls**
- Keeping only notes that name X selects on the treatment: the analysis is repeated on all cases.
- Each cell changes the whole note. That is intended, since the harness chooses the whole prompt; mediator analyses are exploratory.
- Adapter errors: smoke test on 5 development cases.
- Power: about 7 points.
- Relation to E3: if E3 puts the harm in the X arguments, evid should repair it; if in the verdicts, conf should. E4's verdicts stand either way.
