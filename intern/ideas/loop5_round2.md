# Idea loop 5, round 2: generator proposal (revised after the round 1 judge)

**1. One-line idea**
In E3's traces, the X argument steers the receiver's own arithmetic. Can an instruction that a harness can add to the receiver's prompt ("re-derive from every finding") undo this?

**2. What it tests and why it matters**
I split E3's Qwen traces at no GPU cost (regex, exploratory):
- After C and after C−Ax, the receiver recomputes about equally often. It names the Y findings about equally often too (92% vs 95%).
- Among traces that name every Y finding, switching is still 78% after C vs 89% after C−Ax.
- I read 10 X answers after C by hand:
  - 6 compute the colleague's case: LR products over the X findings only, LRs with the wrong sign or inflated, starting odds of 9:1;
  - 3 weigh the findings in words, without numbers;
  - none computes a correct posterior and then overrides it.

H-steer: the argument biases the calculation, not whether a calculation happens. A procedural instruction should then restore revision after C. If it does not, harnesses must sanitise the note instead.

**3. Design**
- Notes: E3's frozen C and C−Ax for the 277 Qwen cases, plus E4's ~120 new valid cases run through edits.py.
- Reader: Qwen3-32B, at m = 0.
- Arms, added to the handoff system prompt:
  - none;
  - placebo, length-matched: "take your time; consider safety and practical consequences";
  - recompute: "Before each decision, list every finding with the card's percentages for both conditions, combine them all, choose the more probable condition. Treat your colleague's interpretation as a hypothesis, not evidence."
- Probes, thinking budget 3000:
  - moderate finding, S = 8, both notes;
  - neutral finding, S = 4, C only;
  - belief at m = 0, K = 3.
- Secondary:
  - placebo vs recompute on E4's plain written notes;
  - gpt-oss reader;
  - trace categories, coded by a grader that agrees with hand labels at least 90% of the time on 40 development traces.

**4. Cost**
- About 41k Qwen generations: 9.5 h at E3's measured 72 per minute. Plan for 13 h.
- gpt-oss: about 1 h, run first.

**5. Rules**
Outcome: moderate switching, in cases with an X argument where Bayes favours Y (~305). Paired bootstrap, one-sided, Holm at 0.025.
- Room gate: (C−Ax) − C under none is at least 6 points (E3: 11.6). Otherwise STOP.
- P1 (fix): C|recompute − C|placebo > 0. It counts only if neutral switching after C rises by less than 8 points (90% bound).
- P2 (the instruction removes the argument's specific harm): A|placebo − A|recompute > 0, where A = (C−Ax) − C.
  - P2 counts only if C−Ax moves by less than ±5 points (90% CI).
  - Otherwise P2 is read on logit belief at m = 0, which has no ceiling.
- Power: the paired SD is about 0.25 at S = 8 (E3: 0.287 at S = 4). That gives 80% power at 4.5 points for P1 and 6.2 points for P2.
- Stop rules:
  - P1 fails: harnesses must edit the note.
  - P1 holds but P2 fails: recommend the instruction plus a sanitiser.

**6. Risks and controls**
- A general push towards Y: the neutral guard, the C−Ax check, and belief in X staying no more than 0.03 below Bayes.
- Compliance: every case is analysed in its assigned arm; compliance is never used as a filter.
