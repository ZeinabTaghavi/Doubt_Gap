# Idea loop 4, round 2: judge (fresh sub-agent)

SCORE: 5/10

1. Main question. Squarely on "what should a harness do"; only plainR − plain addresses where the rise comes from. plain vs plain+carry largely repeats E1's H − G result (+27 points).

2. Novelty. Moderate. Scoring writer prompts by warranted revision, with a placebo and a probed-confidence benchmark, is new. conf is predictable from E1 C (82% vs E 86%); evid is the prompted version of E3's C−Ax.

3. Rigour.
- The outcome (moderate minus neutral Y rate) penalises uncertain receivers: E1's calibrated fresh agent I scores 60 − 20 = 40, carry 86 − 2 = 84; evid loses by construction.
- Non-inferiority underpowered: margin −6 points, paired SE ~2.5–3 points; with Holm over four tests power ~35–60% when a cell truly equals carry.
- The room-check STOP is not anchored (carry may add nothing because the prose overrides it); 12 points point estimate or bound unstated.
- The placebo may be a weak bar ("thorough" may invite more argument for X).

4. Feasibility. Qwen part easy (pipeline.conversation, terse_summary, E3 runner and labeller). Third family risky: dg3/llm.py renders non-Qwen3 models in gpt-oss format; Phi-4-reasoning-plus needs its own system prompt and long thinking; math-trained reasoners likely recompute from the card like gpt-oss, so the E − D ≥ 15 gate will likely fail. GPUs are 48 GB A6000s and busy with E3.

Changes:
1. Primary outcome: the Bayes-warranted Y rate after the moderate finding; neutral Y rate as a separate guard (≤ +8 over carry); add the belief log-odds update vs log 2.
2. Pre-register a power simulation from E1's per-case data; raise moderate S to 8, cut evid+conf, or justify a ~10-point margin (about a quarter of E − D).
3. Anchor the room check to E1's D and E levels with an interval bound; replace the third-family gate with an adapter/compliance/valid-share smoke test during E3; keep gpt-oss for P4 (A − B 14 points).
