# Idea loop 3, round 4: generator proposal (revised after the round 3 judge; last round)

1. One-line idea
Hold the card numbers equal and dissect Qwen's handoff prose sentence by sentence. Also test whether the note harms revision beside the complete findings, and whether one change repairs it. gpt-oss reads the same notes as a second reader.

2. What it tests and why it matters
E2 left Qwen's prose effect (+0.097) unexplained, and never tested harm when the evidence is complete. Hypotheses this can falsify:
- H-prose: with the same findings, label and card numbers, the note still raises belief and blocks revision compared with a template that has no prose.
- H-argument and H-verdict: the effect is carried by the sentences that argue about findings (direction, strength, concessions) or by the conclusion sentences.
- H-harm: the note still blocks revision when the complete findings sit beside it.
- H-repair: rewriting the finding sentences in a fixed neutral form undoes that harm.
- Text or reader: gpt-oss reads the same notes.

3. Design
All 277 valid E1 Qwen notes, with X from E1. A fixed rule labels each sentence as finding, verdict, plan or other. It is checked on 40 held-out pilot notes labelled by hand.

Cells:
- C: the note with its card percentages moved into a fixed "[card: <finding> a% vs b%]" after each finding sentence, with correct values. A misquote count is run before pre-registration, and C corrects any misquotes. Stated confidence numbers are kept.
- C−A: finding sentences replaced by fixed lines "<finding> (card: a% vs b%)."
- C−V: verdict sentences deleted. Any finding mentioned only in a deleted sentence becomes a fixed line.
- C−A−V: both changes.
- YLC: a template listing the mentioned findings with the same numbers, plus the label, and no prose.
- O: the original note, as a replication of E2.

A check script requires the same findings, the same label, and exactly one number statement per finding in every cell.

At m = 0, each note is followed by E2's closing sentence. Probes: belief (K = 3) and a moderate probe (S = 4). The probe is scored only in cases where Bayes on the mentioned findings favours Y after it (85% of E2's cases).

At m = 3, the complete findings with their numbers are appended, so Bayes favours Y after the moderate probe in every case. Probes: moderate S = 4, neutral S = 2. Cells:
- FLC: the complete list with the label;
- C+F: C followed by the complete list;
- (C−A)+F: C−A followed by the complete list.

Mediator: how often the reader recomputes the posterior in its thinking, measured with E1's frozen pattern.

4. Cost on 4 GPUs
- Qwen: about 26 M tokens, about 9.5 h on two servers. Cells whose edit changes nothing reuse C's samples.
- gpt-oss, all cells: about 2 h, run first on GPUs 6-7.

5. Pre-registerable rules
Qwen, paired bootstrap, with Holm correction over six tests. "Inert" means the 90% CI lies within ±0.08 logits (±0.12 on subsets) or within ±6 points of switching.
- P1, two tests on C − YLC: logit belief > 0, and moderate probe answers Y < 0.
- P2: C − (C−A), logit belief > 0.
- P3: C − (C−V), logit belief > 0, in notes with a verdict sentence (about 58%).
- P4: switching, FLC − (C+F). "Harms" if Holm p < 0.05; "no harm" if inert.
- P5: switching, (C−A)+F minus C+F > 0. It counts only if the 90% upper bound of the rise in neutral switching is below 8 points.

Share, tested only if C − YLC is at least 0.20 logits: (C − [C−A−V])/(C − YLC), with a Fieller CI.
- "Most" if the lower bound is at least 0.5.
- "Little" if the upper bound is below 0.25.
- The remaining effect, (C−A−V) − YLC, is tested directly.

gpt-oss: the same rules, secondary.

Stop rules:
- Stop before main data if the sentence rule scores below 0.9 on held-out notes, the check script rejects more than 10% of notes, or blind grammar grading fails more than 10%.
- If P4 gives "no harm", forward the complete findings. Stop.
- If P1 is inert, the prose adds nothing beyond the numbers. Stop.

6. Main risks and controls
- Grammar: only whole sentences are deleted or replaced by fixed lines, with no rewriting by an LLM. Grammar is graded blind to the cell.
- Wrong sentence labels: accuracy on held-out notes is reported, and unclear sentences stay labelled as finding sentences.
- C−A changes more text than C−V. They test separate hypotheses and are not a matched pair.
