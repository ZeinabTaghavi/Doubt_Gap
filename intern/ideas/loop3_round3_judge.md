# Idea loop 3, round 3: judge (fresh sub-agent)

SCORE: 5/10

1. Main question. In part. P1 (C − YLC: the prose's effect with card numbers held equal) and P4 (FL − (O+F): harm with complete findings beside the note) are clean and useful; P4 answers the open question about forwarding raw findings (Step 2's raw-findings arm already points to harm). The headline "which part of the prose" depends on the tilt arm, which is weakly identified, so it will likely end "unresolved".

2. Novelty. Moderate (Kwon; Min & Chen close). New: exact-Bayes reference with numbers held equal; gpt-oss reading Qwen's notes; pre-registered recompute mediator.

3. Rigour.
- Notes are ~80 words; evaluative terms are mostly predicates ("favor ACD", "suggest PUD", "lean toward", "more indicative of"). Deleting them breaks sentences; deleting clauses removes finding mentions. The grammar stop rule will likely fire.
- Mirror control not matched: X-tilt terms outnumber Y-tilt terms. P2 is close to a manipulation check.
- Direction words (repeat the card) are lumped with strength words ("strongly", "highly specific", "definitive").
- Tilt share untested; its denominator may be near zero.
- The leftover (verdict, plan) again only inferred by elimination.
- ±0.08-logit inert band not reachable on ~104 notes.
- P5: R changes two things (numbers added, terms deleted); the neutral criterion does not say point estimate or CI.

4. Feasibility. Good on GPUs (~25 M tokens). Real cost is the editing pipeline and hand grading. ~30 of 277 notes contain a percentage not among the card values (about half stated confidences); misquote exclusions may pass 10% and select against the notes that overclaim most.

Three most important changes:
1. Replace deletion with grammar-safe neutral substitution: rewrite each finding mention into a fixed frame ("<finding> (card: a% vs b%)"). Separate cells for strength words and direction predicates; match mirror/placebo by tokens edited; grade grammar blind to cell.
2. Make the tilt a tested rule (C − (C−Tx) > 0 on all notes with X-tilt); report the share only if C − YLC clears a pre-set minimum, with a Fieller-type CI. Add a cell that removes the verdict and plan sentences.
3. Run the misquote census before pre-registration; give misquoted notes a corrected-numbers cell rather than excluding them. Widen the inert band on subsets. Split the repair into O−Tx and C+F; neutral criterion uses the CI's upper bound.
