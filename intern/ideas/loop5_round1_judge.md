# Idea loop 5, round 1: judge (fresh sub-agent)

SCORE: 5/10

1. Main question. One step past E3 (from where the harm sits to how it works) and a reader-side fix when the note cannot be edited. But m = 0 only, handoff only, nothing new on where the rise comes from; a prefill inside hidden reasoning is not deployable by most harnesses (the deployable instruction is left to E6).

2. Novelty. Consider-the-opposite is classic (Lord et al. 1984); debiasing prompts for LLM anchoring/sycophancy are known. New: testing them against an effect E3 isolated, framed as displacement vs salience. Moderate.

3. Rigour.
- Ceiling: C−Ax already at 84% switching; 72% of qualifying cases switch 4/4. Any scaffold that raises switching generally shrinks A_r mechanically, so P1/P2 can hold with no mechanism.
- The opposite prefill can lower C−Ax (the reader argues for X itself) rather than raise C; the interaction cannot tell these apart.
- Displacement already doubtful: the 13-point recompute drop is YLC vs C; for C vs C−Ax, Qwen recomputes less after C−Ax (78% vs 82%).
- Truncation (62% for belief probes) is right, but decision probes were cut only 4–6%: a failed gate does not mean "the harm needed truncated reasoning"; the control prefill is confounded with the budget change.
- Power: SD 0.282 checks out (214 of 277 qualify), but binomial noise is only ~40–50% of the variance; realistic detectable effect 5–6 points: fine for full cancellation, weak for partial.

4. Feasibility. Prefill is a small change to llm.gen (forced-close path already builds the prefix); edits.py needs no GPU. Cost optimistic: E3 Qwen ~72 gen/min at ~1.1k tokens; with 8000-token budgets expect 15–20 h and KV-cache limits.

Changes:
1. Define "protects" by the effect on the harmful note: C under the scaffold minus C under control > 0, with C−Ax unchanged within ±5; lower the baseline (LR 1.5 counter-finding) or make logit belief after the moderate finding primary with a numeric threshold.
2. First, at no GPU cost, split the effect into biased calculation vs override using E3's gen_cache (full reasoning stored); re-aim the compute scaffold ("compute ignoring the colleague's reading"); drop the displacement framing.
3. Add a no-prefill arm, keep the decision budget ~3000; test the protective scaffold as a receiver-prompt instruction (fold E6 in); re-cost from E3's measured rate.
