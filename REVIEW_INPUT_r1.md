# Review input, round 1 — "Private Doubt, Public Certainty" (Doubt Gap), step 1

## Claim under test

Reasoning models write their doubt in hidden reasoning but give a confident visible answer. At context boundaries
(user turns in open chat templates, compaction, subagent handoffs) the reasoning is dropped and only the visible text
survives, so the agent's only record of its earlier belief is more certain than the belief was. Predictions:
P1 a doubt gap exists; P2 carrying a one-line summary of the earlier uncertainty across the boundary raises
evidence-warranted revision vs a length-matched placebo; P3 revision follows the stated confidence (dose-response);
P4 carry-forward does not increase spurious switching under neutral evidence. Pre-registered rules G1–G4 and secondary
tests (H-B2, H-STAB, P3, P1b) are in `PREREG.md` (committed before any main data, commit dfac71d).

## Design (code: `clinic/`, `scripts/`; tests: `tests/`)

- Environment: synthetic diagnosis, 6 causes α–ζ, 14 binary tests, exact likelihood table per case family, exact
  Bayesian engine (`clinic/engine.py`). The agent sees a qualitative card (5 words, 30% cue noise) and 4 examples.
- Garden path: turn-1 results put exact P(H) in [0.55, 0.75]. Probes: E″ (prior-sensitive: from the true posterior P(H)
  falls < 0.30 and another cause leads; from a confident prior P(H)=0.9, H would still lead) and E0 (neutral).
- Models: Qwen3-32B (thinking) and gpt-oss-20b (medium reasoning), vLLM, native chat templates (both drop earlier
  reasoning at a user turn: `results/template_check.txt`). 300 main cases (`data/main_L2.json`), one sample per cell.
- Beliefs (`clinic/pipeline.py: stage_beliefs, elicit`): reasoning truncated at 50/75/90/100% of tokens, thinking
  closed, JSON prefilled, 8 samples; half A (samples 0–3) builds the carry line, half B (4–7) estimates the gap.
  Public belief: turn 2 opens with a neutral question, thinking closed empty, same prefill. Record confidence: the
  same model rates the author's confidence from the visible note alone.
- B1 user-turn arms: drop, placebo, alternatives, shuffled, carry, keep, + fresh reference (all results in one turn).
  B2 handoff: fresh orchestrator sees only the report (+ arm line), not the raw results; + raw arm. Dose: carry line with
  H stated at true / 0.55 / 0.75 / 0.90.
- Outcome (`clinic/pipeline.py: classify`): revise = diagnosis ≠ H or next test = engine's best H-discriminating
  test; switch = diagnosis ≠ H. Regex parser `clinic/parse.py`.
- Analysis (`clinic/analysis.py`, `scripts/results.py`): cluster bootstrap over cases, paired differences, Bayesian
  mixed logistic regression (statsmodels, variational).

## Results so far (main split; files in `results/` and `runs/main_L2/`)

See `results/main_L2.md` (Table 1 and per-model details) and figures `results/fig_main_L2_*.png`.
Headline (gpt-oss complete; Qwen B1 complete, Qwen B2/dose still running):
- P1: elicited gap gpt-oss −0.11 [−0.13, −0.09] (2% of cases ≥0.15); Qwen −0.01 [−0.03, +0.01] (14%). G1 fails.
  Record gap gpt-oss +0.09 [+0.08, +0.11]; Qwen +0.01 [−0.01, +0.04].
- B1 (gpt-oss): E″ revise 89–93% in every arm incl. fresh; carry − placebo +1 [−4, +5]. G2, G3 fail; G4 holds.
- B2 (gpt-oss): carry − placebo +4 [0, +7]; E0 switch drop 21% vs fresh 9%; carry − placebo −5 [−11, +1].
- P3 (gpt-oss): dose55 − dose90: B1 +6 [+1, +10]; B2 +17 [+13, +22].
- Qwen B1: E″ revise drop 91%, placebo 90%, carry 86%, fresh 85%, keep 92%; carry − placebo −5 [−9, 0] (GLMM
  carry log-odds −0.51 [−0.89, −0.13]); E0 switch carry − placebo −5 [−11, 0]. Qwen is privately overconfident
  (private P(H) 73% vs exact 64%).
- Qwen B2 and dose: still running (not part of this round).

## Known problems (please check, and find more)

1. Ceiling: E″ revision ~90% everywhere even with prior-sensitive E″, which limits P2.
2. gpt-oss no-reasoning elicitation drifts toward uniform (fresh-baseline P(H) 17% vs Bayes 64%), so its public
   belief is biased down; the format-matched drop − keep comparison is offered as the fix.
3. ~20% of gpt-oss private samples fail the sum-to-100 validity rule.
4. One sample per cell; turn-1 trajectory = first of ≤3 attempts that endorses H (selection).
5. Difficulty was raised twice before the main run (S1 calibration → L1; S2 gap gate → L2), both on non-main cases.
6. A disk failure destroyed the first main run; the re-run (same cases and seeds) is reported, the first run's
   gpt-oss B1 numbers are logged in REPORT.md and agree.
7. The "revise" composite counts ordering the best H-discriminating test as revision.
