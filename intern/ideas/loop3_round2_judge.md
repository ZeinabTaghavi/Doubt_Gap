# Idea loop 3, round 2: judge (fresh sub-agent)

SCORE: 6/10

1. Main question. Moves it forward a little: splits E2's +0.097 prose effect; P4 (does the note harm revision with complete findings present?) and P5 (does stripping repair it?) are the most useful. Qwen only: dropping gpt-oss as a second reader loses the text-vs-reader test. Step 2 already suggests P4 holds.

2. Novelty. Moderate (T close to Kwon; S+F close to Min and Chen). New: one exact-Bayes reference for all edits; a pre-registered mediator (recompute rate).

3. Rigour.
- H-num premise wrong: of 277 notes, ~31% quote percentages for X findings only, ~40% for both sides, 27% none. C mostly adds numbers; C − O cannot separate selective numbers from more numbers or corrected misquotes.
- N deletes every percentage, but 26 notes (9%) contain non-card numbers, several stated posteriors (47-55%): hedges; deleting them pushes belief the other way.
- Deleting T terms leaves broken sentences; no length- or grammar-matched placebo deletion; hand check scores direction, not fluency.
- The leftover cause (verdict sentences) is only inferred by elimination; notes mention 4.55 of 5 findings, so "which findings it picks" is weak.
- No equivalence margin behind "if P4 fails, the findings are enough".
- Inert bands and Holm are well chosen.

4. Feasibility. Good; 29 M tokens in ~10.5 h matches E2. But E2 has FL and YL for only 200 Qwen cases, not 277; O needs a new moderate-probe run.

Changes that would raise the score:
1. Re-scope H-num: P3 on notes that already quote X-side numbers (C adds only Y-side ones). Limit N and C to card percentages; leave stated confidence numbers alone; misquotes in a separate cell.
2. Control T and test the leftover cause directly: a length-matched placebo deletion of non-evaluative words, or a mirror deletion of Y-tilt terms; grade grammar in the hand check. Add a cell deleting the verdict sentences, or a YLC cell (listed findings, card numbers for both sides, label) so C − YLC prices the prose with numbers held equal.
3. Bring back gpt-oss as a second reader of the same edited Qwen notes (~1.5 h). Equivalence margin on P4. Settle the case count (200 vs 277).
