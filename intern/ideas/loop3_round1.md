# Idea loop 3, round 1: generator proposal (after E1 and E2)

1. One-line idea
Cut parts out of each Qwen handoff note, one part at a time (pairs of notes that differ only in that part). Which part of the prose raises belief: the quoted percentages, the degree words or the plan? Does adding the complete findings to the note, or stripping it, restore revision?

2. What it tests and why it matters
E2 found that the prose carries Qwen's handoff jump: +0.097 over the same findings listed with the label. Two questions remain: which part of the prose does it, and does the note harm revision when the evidence is complete? A zero-GPU count of the E1 notes (correlational only) shows inflation of 0.162 when the note quotes card percentages (73% of notes) and 0.098 when it does not. Plans show little.

Hypotheses this can falsify:
- H-num: selective percentages make the argument look computed, so the reader stops recomputing.
- H-deg: one-sided weighting ("strongly supports X", "slightly favours Y").
- H-plan: the plan acts as a commitment.
- H-fix: complete findings cancel the prose.

If all three parts are inert, the persuasion is in the argument's structure, and no harness filter can remove it.

3. Design
Qwen3-32B, all 277 valid E1 cases. The note and X come from E1 turn 1.

Three deletion rules, fixed and checked on held-out pilot notes:
- N: the percentages;
- W: degree words, both strengthening ("strongly") and weakening ("slightly");
- P: the plan sentences.

A check script accepts an edit only if:
- it only deletes;
- the frozen matcher finds the same findings;
- the label is unchanged.

So all eight N×W×P notes share one exact-Bayes reference.

Cells:
- m = 0, belief (K = 3, with thinking):
  - all 8 N×W×P combinations, each note followed by E2's closing sentence. O is the note with nothing deleted and repeats E2's original-note cell.
  - YL: E2's cell with the note's findings listed plus the label.
- m = 3 (moderate probe S = 4, neutral probe S = 2):
  - FN: the complete findings, no note;
  - O+F: the note followed by the complete findings;
  - S+F: the stripped note (N, W and P all deleted) followed by the complete findings.

  With complete findings, Bayes always favours Y after the moderate probe, so less switching is harm.
- Secondary: gpt-oss-20b reads the same Qwen notes. Is the effect in the text or in the reader? Does its belief stay calibrated while its decisions move?

Reused: E1 notes and neutral turns, the E2 runner, matcher and probes. To build: the deletion rules, the check script, and e3.py.

4. Cost on 4 GPUs
- Per case, from E2's logs: about 3.6k tokens for each of 9 m = 0 cells and 17k for each of 3 m = 3 cells.
- About 20 M tokens for 277 cases, since an edit that changes nothing reuses O's samples.
- Qwen about 7 h (E2 ran 17 M in 6 h).
- gpt-oss about 1.5 h, run first on GPUs 6-7 while Qwen runs on GPUs 4-5.

5. Pre-registerable rules
Qwen, paired bootstrap, Holm over P1–P5.
- P1–P3: the main effect of deleting N, W or P on logit belief in X at m = 0. One verdict each:
  - "inflates" if deleting lowers belief (Holm p < 0.05);
  - "calibrates" if deleting raises it;
  - "inert" if the 90% CI lies within ±0.17 logits;
  - otherwise "unresolved".
- P4 (harm): moderate switching at m = 3, FN − (O+F) > 0.
- P5 (repair): (S+F) − (O+F) > 0, counted only if neutral switching rises by less than 5 points.

Secondary: share of the prose effect removed, (O − S)/(O − YL); interactions; equivalence test (±0.03) of O against E2's original-note cell.

Stop rules:
- Stop before main data if the check script rejects more than 10% of notes.
- If P4 fails, adding the findings is enough. Stop.
- If no part "inflates" and P5 fails, harnesses must forward the evidence or a calibrated confidence line, not the argument. Stop.

6. Main risks and controls
- Changed meaning: edits only delete, with no LLM rewriting; 40 development notes read by hand.
- Length: the plan deletion is the longest (about 19 words), the degree words the shortest (about 2); effects per deleted word are reported.
- Edits that change nothing (percentages are absent in 27% of notes): every case counts in the primary analysis; subsets where the edit applies are secondary.
- Power: with 277 cases the design detects about 0.13 logits and about 9 points of switching.
