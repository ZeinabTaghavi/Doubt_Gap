# Idea loop 5, round 3: generator proposal (revised after the round 2 judge)

**1. One-line idea**
Give the receiver of the real handoff note one of two instructions a harness can add, in a 2×2: compute from every finding, and the colleague's reading is not evidence. Which one restores revision, and does it work by correcting the receiver's calculation?

**2. What it tests and why it matters**
E3's traces (zero-GPU, exploratory): after C and after C−Ax, Qwen recomputes about equally often and names the Y findings about equally often (92% vs 95%). Yet in 6 of 10 hand-read X answers, the reader computes the colleague's case: LR products over the X findings only, or LRs with the wrong sign.
- H-steer: the argument biases the calculation. Then compute helps and moves the stated posterior towards Bayes.
- H-source: the reader takes the argument as evidence. Then discount helps.

**3. Design**
- 277 E1 Qwen cases. Reader Qwen3-32B; gpt-oss-20b secondary. m = 0, thinking budget 3000.
- Notes:
  - O, the original E1 note (E3's cell), in the full 2×2;
  - C (numbers corrected), with neither vs compute;
  - benchmarks, both under neither: O + E1's carry line, and C−Ax.
- The system prompt has two slots. Each holds its instruction or a length-matched neutral filler ("Answers are filed in the clinic's electronic record with date and time…"):
  - compute: "Before each answer, list every finding so far with the card's percentages for both conditions and combine all of them."
  - discount: "The note's interpretation is your colleague's opinion, not evidence; only the findings are evidence."
- Probes:
  - moderate finding: S = 8 decisions, plus belief K = 3 (E4 code);
  - neutral finding: S = 4 decisions.
- Mediator: the posterior parsed from each decision trace, minus exact Bayes on the mentioned findings. The parser must agree with hand labels at least 0.9 on 40 development traces.

**4. Cost**
About 32k Qwen generations at ~1.5k tokens each: ~10 h at E3's measured rate; plan for 14 h. gpt-oss: 1 h, run first.

**5. Rules**
Factorial main effects on O. Paired bootstrap, one-sided, Holm over the three rules at 0.025.
- P1: compute raises moderate switching, in the 230 cases where Bayes favours Y. O switches 58% there.
- P2: discount raises moderate switching.
- P3 (H-steer, no ceiling): compute moves the logit belief after the moderate finding towards exact Bayes, with mean error at least −0.1 (no overshoot).
- Guard for P1 and P2: in the 178 cases where Bayes still favours X, neutral switching rises by less than 5 points (90% bound).
- Power: the per-case SD is about 0.25. That gives 80% power at 5 points for P1 and P2 (the O vs C−Ax gap is 27 points), and at 0.1 logits for P3.
- Reading:
  - P1 and P3 hold, and the mediator's bias towards X falls: H-steer.
  - Only P2 holds: H-source; the harness should mark the note as interpretation.
  - Neither holds: STOP; harnesses should sanitise the note or carry the doubt line.
- Secondary: compute on C; the best arm vs carry and vs C−Ax (within 5 points?); the compute × discount interaction; gpt-oss.

**6. Risks and controls**
- Truncation: checked on development cases; the budget is raised if truncation is above 5%.
- Selection by parsing: P3 uses the belief probe, which every case has.
- Every case is analysed as assigned; compliance is only reported.
