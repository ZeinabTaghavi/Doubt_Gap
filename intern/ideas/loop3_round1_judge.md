# Idea loop 3, round 1: judge (fresh sub-agent)

SCORE: 6/10

1. Main question. It goes straight at E2's open result: the +0.097 prose effect in Qwen's handoff notes. It also asks a question harness builders care about: does forwarding the complete findings, or stripping the note, give back revision (P4/P5)? Those m = 3 cells are the strongest part. The N×W×P factorial measures only belief at m = 0, so it can show where belief rises but not when that rise harms revision.

2. Novelty. Moderate. S+F is close to Min and Chen's advice to prune the summary; W is close to Kwon's finding that memory tools turn hedges into confident claims. New: a component ablation scored against exact Bayes, every edit sharing the same reference, no LLM rewriting.

3. Rigour.
- N is clean: in 98% of notes the percentages sit inside parentheses, so deleting them is mechanical.
- W does not test H-deg. It deletes about 0.9 adverbs per note, in both directions (deleting "slightly favours Y" strengthens Y). The real tilt is in claims W leaves alone: "less specific", "definitive marker", "more indicative" appear in 56% of notes.
- P applies to only about 43% of notes; analysing all cases dilutes it by more than half. A commitment effect should build over neutral turns, not show at m = 0.
- The ±0.17-logit "inert" margin is about 40% of the whole prose effect (about 0.40 logits).
- "No harness filter can remove it" overstates what S+F can show.

4. Feasibility. Good: ~23M tokens before reuse, consistent with E2; runner, matcher, closing sentence and probes exist. About a day on 4 GPUs.

Changes that would raise the score:
1. Redefine W and P: a frozen, sign-coded list of evaluative words (comparatives included), deleting only wording that tilts toward X. Make P secondary or test it at m = 3. Add a moderate-flip probe to the m = 0 cells so every part is scored on revision as well as belief.
2. Tighten the verdict rules: inert margin relative to the prose effect (about ±0.08 logits); primary analysis on cases where an edit applies; (O − S)/(O − YL) a primary rule with a fixed threshold; use FL rather than FN as the P4 comparator.
3. Test the mechanism behind H-num: pre-register the receiver's recompute rate in its thinking as the mediator; add a templated cell that completes the card percentages for every finding the note mentions, to separate "numbers" from "selective numbers".
