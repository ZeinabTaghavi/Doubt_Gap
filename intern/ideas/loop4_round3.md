# Idea loop 4, round 3: generator proposal (revised after the round 2 judge)

**1. One-line idea**
The first agent writes its own handoff note under one of four harness prompts: plain; a "thorough, well-organised" placebo; state your confidence (conf); or list the evidence without arguing (evid). It writes with or without its hidden reasoning in view. Does any prompt keep warranted revision within 10 points of the probed carry line?

**2. What it tests and why it matters**
E1–E3 forwarded the turn-1 answer as the note; real harnesses tell a writer what to write. Hypotheses it could falsify:
- H-prompt: conf or evid works as well as a carry line, which needs an extra probe.
- H-reason: a writer that can see its hidden reasoning writes a less harmful note. For gpt-oss this is its own harm (A − B 14 points).

**3. Design**
- Each model reads its own notes: Qwen3-32B (E1's 277 cases) and gpt-oss-20b (319). Turn 1, X and the private belief are reused.
- Cells:
  - plain;
  - placebo;
  - conf;
  - evid;
  - plainR (reasoning kept as E1's A block);
  - plain+carry (E1's line).
- Receivers as in E1's D.
- Primary outcome: the Y rate after the moderate finding at m = 3, S = 8. Bayes on all findings favours Y in every case. Guard: the neutral Y rate (S = 2).
- Secondary:
  - the belief log-odds update after the moderate finding, compared with log 2;
  - inflation at m = 0, split into omission (Bayes on the mentioned findings, E2 matcher) and prose.
- Compliance, at least 90% of 20 development notes:
  - conf states a percentage for X;
  - evid has zero proX units by E3's labeller;
  - placebo length within ±20% of evid's.
- Build: e4.py on E3's runner. A third family is deferred, because llm.py renders every non-Qwen3 model in gpt-oss format.

**4. Cost on 4 GPUs**
- About 28k tokens per cell per case.
- gpt-oss: about 48 M tokens, under 1 h on four servers, run first.
- Qwen: about 48 M tokens, about 9 h.

**5. Pre-registerable rules** (per model; paired bootstrap; Holm over P1–P3)
- Room check (gates P1–P2), anchored to each model's E1 E level minus 10 points: 76% for Qwen, 77% for gpt-oss.
  - plain's upper 95% bound must lie below that level, and plain+carry's lower bound at or above it.
  - If plain fails: STOP, because a written note does not harm.
  - If carry fails: P1–P2 are not interpreted.
- P1, P2: conf and evid are each non-inferior to plain+carry. The lower bound of the difference must be above −10 points (a quarter of E1's E − D), and the neutral Y rate must stay within plain+carry + 8 points (90% upper bound).
- P3: plainR − plain > 0. Not gated by the room check.
- Power, from E1's per-case data: the paired SE at S = 8 is about 2.4 points, so power is at least 0.97 at the margin after Holm. P3 detects about 7 points.
- Stop rule: drop any cell that still fails compliance after one revision.

**6. Main risks and controls**
- Notes that name Y: the neutral guard, plus a sensitivity analysis on cases where every note keeps X.
- The placebo may add argument: proX units are reported per cell.
- Relation to E3: if E3 puts the harm in the X arguments, evid should pass; if in the verdicts, conf should. E4's verdicts stand either way.
