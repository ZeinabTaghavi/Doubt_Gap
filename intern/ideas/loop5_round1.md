# Idea loop 5, round 1: generator proposal (while E4 runs)

**1. One-line idea**
Can the receiver think its way out? Start its reasoning with a fixed sentence (compute-first, consider-the-opposite, or a placebo). Which one cancels the harm that E3 traced to the X arguments?

**2. What it tests and why it matters**
E3 found where the harm sits, not how it works.
- H-displace: the argument replaces the reader's own calculation (the prose cut recomputing by 13 points). If so, compute-first cancels it.
- H-one-sided: the argument makes one side salient (deleting the Y arguments added +0.28 logits). If so, consider-the-opposite cancels it.
- If neither cancels it, the argument acts inside or after the calculation, and only editing the note works. A zero-GPU hint: Qwen decisions that recompute still switch 70% after C vs 81% after C−Ax.

Each outcome points to a harness action. E5 does not depend on E4's outcome.

**3. Design**
- Notes: E3's frozen C and C−Ax for the 277 Qwen cases, plus E4's ~120 new valid cases run through edits.py.
- Readers: Qwen3-32B (primary), gpt-oss-20b (secondary). m = 0.
- 3 modes × 2 notes. In every probe, the thinking starts with a frozen prefill of about 25 words:
  - control: "think through this patient step by step";
  - compute: "first compute each condition's probability from the card, every finding";
  - opposite: "first make the strongest case for {Y}, then {X}, then weigh".
- Thinking budget 8000 tokens. E3's 1500-token budget cut off 61% of Qwen belief probes.
- Probes: the moderate finding, with S = 8 decisions and belief K = 3; the neutral finding, with S = 4.
- To build: a prefill path in llm.gen, a runner, and a parser for the posterior computed in the reasoning (at least 0.9 agreement on 40 development traces).

**4. Cost**
- Qwen: about 36k generations, about 7 h at 85/min; plan for 10 h.
- gpt-oss: 0.5 h, run first.

**5. Rules**
Outcome: moderate switching, in cases with an X argument where Bayes favours Y (about 310). Argument effect A_r = (C−Ax) − C in mode r. Paired bootstrap, one-sided 0.025, Holm.
- Gate: A_control > 0. Otherwise STOP: the harm needed truncated reasoning.
- P1 (displacement): A_control − A_compute > 0.
- P2 (one-sidedness): A_control − A_opposite > 0.
- Verdicts: "protects" also needs the logit-belief interaction to go the same way (a ceiling check). "Inert" if the 90% CI lies within ±5 points.
- Power: E3's per-case SD is 0.287 at S = 4, mostly binomial noise. At S = 8 the interaction SE is about 0.016, which gives 80% power at 4.9 points (40% of E3's 11.6).
- Stop rules:
  - Both inert: harnesses must sanitise the note; this line ends.
  - A scaffold protects and neutral switching rises by less than 8 points (90% bound): E6 tests it as an instruction on E4's notes.
- Secondary: compute mode split into biased calculation vs override (own posterior below 0.5, yet answers X); gpt-oss.

**6. Risks and controls**
- Ceiling (C−Ax at 85%): the belief check.
- The opposite prefill names Y: the interaction is primary, and the neutral guard applies.
- Before data, on development cases: a calculation in at least 95% of compute traces; truncation below 5%.
