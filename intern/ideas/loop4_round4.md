# Idea loop 4, round 4 (last): generator proposal (revised after the round 3 judge)

**1. One-line idea**
The first agent writes its own handoff note under a harness prompt: plain, state your confidence (conf), or list the evidence without arguing (evid). It writes with or without its hidden reasoning in view. Is the receiver as calibrated as one given the full record?

**2. What it tests and why it matters**
E1–E3 forwarded the turn-1 answer as the note; real harnesses tell a writer what to write. The benchmark is "full": the harness forwards all findings verbatim plus the diagnosis (E2's FL). Hypotheses it could falsify:
- H-harm: after a plain written note, the receiver is worse calibrated than after full.
- H-prompt: conf or evid closes that gap.
- H-reason: a writer that can see its hidden reasoning writes a better note.

**3. Design**
- Qwen3-32B writes and reads: E1's 277 valid cases, plus new cases up to about 400. gpt-oss-20b (319 cases) runs plain, plainR and full, for P4 only.
- Cells: plain, conf, evid, plainR (reasoning kept as E1's A block), full. Receivers as in E1's D.
- At m = 3, side branches add either the moderate finding (LR 2 against X) or the neutral one. Belief K = 3 on each branch; decisions S = 8 after the moderate finding and S = 4 after the neutral one.
- Co-primary outcomes:
  - Err: logit belief in X after the moderate finding minus logit exact Bayes. It splits into inflation on the neutral branch plus the shortfall of the update below log 2.
  - Switching after the moderate finding (Bayes-warranted in every case).
- Guard: the neutral Y rate stays within full + 8 points (90% upper bound).
- Pre-registered mediators:
  - stated percentage vs private belief;
  - findings mentioned (E2 matcher);
  - proX units (E3 labeller).
- The matcher and the labeller are re-validated (at least 0.9) on at least 40 hand-labelled development notes written under these prompts.
- Compliance, at least 90%: conf states a percentage for X; evid lists all findings and has zero proX units.

**4. Cost on 4 GPUs**
- Qwen: about 66 M tokens (5 cells × 400 cases × ~31k, plus notes), about 12 h.
- gpt-oss: about 24 M tokens, under 30 min, run first.

**5. Pre-registerable rules** (paired bootstrap; Holm over five; where two outcomes are named, both must pass)
- P1: plain is worse than full, with higher Err and lower switching. If P1 fails, STOP: plain notes already match the record.
- P2, P3: conf and evid are each non-inferior to full, and the guard passes. Margins:
  - Err: within +0.17 logits (a quarter of log 2);
  - switching: within −10 points, which is 40% of the expected gap (E1 D 50% vs E2 FL 75%).
- P4a, P4b: plainR − plain > 0 in switching, for Qwen and for gpt-oss (gpt-oss's own harm is A − B, 14 points).
- Power, from E1's per-case data:
  - switching SE is about 2.0 points, giving power 0.9 at a true difference of −3 points;
  - P4 detects about 7 points;
  - Err's SE is estimated on development cases. If power at a true +0.08 logits is below 0.8, K rises to 6 before the main data.

**6. Main risks and controls**
- Some notes may name Y: a sensitivity analysis keeps only the cases where every note names X.
- Relation to E3: if E3 puts the harm in the X arguments, evid should pass; if in the verdicts, conf should. E4's verdicts stand either way.
