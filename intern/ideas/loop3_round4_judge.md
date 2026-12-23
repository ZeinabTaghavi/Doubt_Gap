# Idea loop 3, round 4: judge (fresh sub-agent)

SCORE: 6/10

1. Main question. Yes, in part. P1 (C − YLC, card numbers held equal) cleans up E2's prose estimate; P4 (FLC − (C+F)) answers whether forwarding the raw findings removes the harm. Both clean and useful. Which part of the prose (P2, P3, share) is weakly identified.

2. Novelty. Moderate (Min & Chen; Kwon). New: exact Bayes reference with numbers held equal, harm test with complete findings beside the note, second reader, pre-registered recompute mediator.

3. Rigour.
- Cancellation in C−A: it replaces both arguments for X and concessions for Y; they can cancel, so a null P2 is uninterpretable. Direction coding dropped.
- Hedges sit in verdict sentences (~95 of 277 notes equivocate, mostly in verdict-like sentences). C−V deletes them, which acts like removing the carried doubt line and biases P3 toward zero; clashes with "stated confidence numbers are kept".
- ~70% of finding sentences carry evaluative or verdict verbs; "unclear means finding" puts them in A, so C−A also deletes verdict content.
- C+F repeats the findings the note picked for X; P4 mixes prose with that repetition.
- Fine: power, Holm over six tests, Fieller-gated share, neutral guard in P5, room above the ceiling (FL switching 75%).

4. Feasibility. Good (~26 M tokens; estimate conservative). Real cost: the sentence labeller, hand labels on 40 notes, blind grading (who grades is not stated).

Three most important changes:
1. Code sentences by direction and hedging: finding sentences pro-X vs concession; verdict sentences committing vs hedging. Test C−Ax against a mirror C−Ay. Keep hedging sentences and stated confidences in every cell. Split mixed sentences at the clause boundary, or run P2/P3 only on notes without them. A null is "unresolved" unless both C−Ax and C−Ay are inert.
2. Add YLC+F at m = 3 so P4 separates prose from repeated findings; state when the complete list enters; add a neutral probe at m = 0.
3. Make C and YLC identical outside the prose (same label form, stem, closing sentence). Name the graders and their blinding; grade coherence as well as grammar.
