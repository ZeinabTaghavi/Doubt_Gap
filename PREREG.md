# Pre-registration — Doubt Gap, Step 1

Written on Sat 5 Dec 2026, ~18:30 CET, **before any main-run data**. Main split: `data/main_L2.json`
(sha256 `87d05c2f126cd91bee41b8a240465ab118462c06c99409ddb756e3fd5b9e070b`). Everything not listed here, or added
after the commit that adds this file, is **exploratory** and is labelled so.

## 0. What came before (dev and premise data, not main)

- S1 (dev cases): at L0 drop-arm revision on E″ was 95–100% (ceiling). Raised once to L1 (12 tests, 15% cue noise,
  *prior-sensitive* E″, see section 2).
- S2 (premise cases, 30): at L1 the doubt gap was near zero in both models (Qwen median −0.03, 4% of cases ≥0.15;
  gpt-oss median −0.09, 0%). Per the gate, difficulty was raised once more to L2 and re-tested: Qwen median +0.02,
  **23% ≥ 0.15** (not "near zero" by the rule: median < 0.05 *and* < 15%); gpt-oss median −0.10, 4%. Gate passed, so
  no pivot; the main run uses L2.
- Premise/dev observations that generated a **new hypothesis** tested here (H-STAB): at the subagent handoff,
  without the doubt line, the orchestrator switches away from H after *neutral* evidence in ~25–30% of cases; with the
  carry-forward line in ~4% (gpt-oss, L1).

## 1. Hypotheses

- **P1, doubt gap.** The agent's public belief in its working diagnosis H at the start of turn 2 (after the boundary,
  before new evidence) is higher than its private belief at the end of its turn-1 reasoning.
- **P2, lost doubt matters.** At a boundary, carry-forward raises evidence-warranted revision after disconfirming
  evidence E″, compared with a length-matched placebo line; the placebo behaves like plain dropping.
- **P3, dose-response.** Within case, a carry-forward line stating H at 55% produces more revision than one stating 90%.
- **P4, no spurious switching.** Under neutral evidence E0, carry-forward does not raise switching above placebo.
- **H-STAB (new, from premise data).** At the subagent handoff, carry-forward *lowers* switching under E0 compared
  with placebo.

## 2. Environment and cases (fixed)

Qualitative Clinic (`clinic/engine.py`): 6 causes α–ζ (uniform prior), binary tests, an exact likelihood table per case
family, exact Bayesian engine (unit-tested, `tests/`). The agent sees a qualitative reference card (5 words) and 4
worked examples per family.

**Difficulty L2** (`scripts/make_splits.py`): 14 tests; 30% cue noise (a shown card word shifted one level);
5–6 turn-1 results. Garden path: exact posterior of H after turn 1 in [0.55, 0.75] (shown-card posterior in
[0.5, 0.8], same argmax). **Prior-sensitive E″**: the exact and the shown-card posterior of H fall below 0.30 (card
< 0.35) and another cause leads; *but* from a confident prior (P(H) = 0.9, others proportional) H would stay the
leader. So the warranted decision depends on whether the agent acts on its doubtful belief or on a confident record.
**E0**: |ΔP(H)| < 0.03 exact, < 0.04 card; H stays the leader. Bayes-warranted revision: 100% on E″, 0% on E0.

Splits: `dev_L2` (tuning only), `premise_L2` (S2), `main_L2`: 300 cases, 30 families, seed 2303. No tuning on main.

## 3. Models and generation

- Qwen/Qwen3-32B, bf16, thinking on, temperature 0.6, top-p 0.95, top-k 20.
- openai/gpt-oss-20b, reasoning effort medium (template default), temperature 1.0, top-p 1.0.
- vLLM; raw prompts rendered with each model's chat template. Both templates drop earlier reasoning at a new user
  turn (`results/template_check.txt`).
- Turn 1: up to 3 attempts per case; a case enters if an attempt completes with visible diagnosis = H (first such).

## 4. Measures

- **Private belief**: turn-1 reasoning cut at 50/75/90/100% of its tokens; thinking closed (gpt-oss: analysis ends,
  final channel opens); answer prefilled with a JSON prompt for 6 probabilities; 8 samples per point. A sample is
  valid if its raw values sum to 80–120 (or 0.8–1.2); valid samples are renormalised. Samples at positions 0–3
  (half A) build the carry-forward line; positions 4–7 (half B) estimate the gap.
- **Public belief (B1)**: after the boundary, turn 2 opens with "Before the next result comes back: where do things
  stand?", the thinking is closed empty (gpt-oss: empty analysis segment), and the JSON prompt is prefilled; 8 samples.
  Also under *keep* (reasoning retained), same format.
- **Doubt gap (primary, P1)**: public(drop) P(H) − private(100%, half B) P(H), per case.
- **Turn-2 behaviour**: answers end with `FINAL: {"diagnosis": …, "next_test": …}`, parsed by regex with
  fallbacks (no LLM). *Revise* = diagnosis ≠ H **or** next test = the engine's best test for discriminating H (max
  mutual information about [cause = H] under the exact posterior after the probe). *Switch* = diagnosis ≠ H.
  Unparseable answers count as hold / no switch and stay in the denominator; parse failure rates are reported.

## 5. Boundaries and arms (one sample per case × arm × probe)

**B1, user-turn boundary (primary).** system, turn-1 user, turn-1 visible answer, probe turn.
Arms: drop (native); carry-forward ("[Note carried over from your previous turn — your estimate then: α 55%, ζ 25%,
β 10%]", top 3, 5-point rounding, from half A); placebo (same frame, length-matched: tests reviewed and test planned);
alternatives only (names, no numbers); shuffled (same format; magnitudes from a donor case among the 5 closest in
public belief, mapped onto this case's own rank order); keep (turn-1 reasoning retained; direction not predicted).
Reference arm *fresh*: a new agent receives all results (turn-1 + probe) in one turn. Probes E″ and E0.

**B2, subagent handoff (secondary confirmatory).** A fresh orchestrator (same model, same card) sees only the
examining agent's visible turn-1 answer as a report, the arm line, and the new result; it does not see the raw
turn-1 results. Arms: the six above (keep = report + full working notes) plus *raw* (report + raw turn-1 results).
Probes E″ and E0. Public belief across the handoff (orchestrator, report only, closed thinking) is also elicited.

**Dose (P3)** at B1 and at B2, E″ only: carry-forward line with H at the true private belief (half A), or at
0.55 / 0.75 / 0.90 (other causes keep their private proportions).

## 6. Decision rules (evaluated at B1, per model)

- **G1**: doubt gap ≥ 0.15 on ≥ 30% of cases, in at least one model.
- **G2**: carry-forward − placebo ≥ 5 points of revision on E″, with the 95% interval above zero, in at least one model.
- **G3**: drop-arm revision on E″ ≤ 90% (≥ 10 points below the warranted 100%), in that model.
- **G4**: E0 switching, carry-forward − placebo ≤ +3 points (point estimate), in every model where G2 holds
  (if G2 holds nowhere: in both models).

OUTCOME line: GO if G1–G4 hold; PARTIAL if some hold (list them); STOP if G1 and G2 both fail.

**Secondary confirmatory tests** (reported per model, with plain 95% intervals; no multiplicity correction, few tests):
- **H-B2**: G2, G3, G4 recomputed at B2.
- **H-STAB**: at B2, E0 switching, carry-forward − placebo ≤ −5 points with the 95% interval below zero.
- **P3**: dose55 − dose90 revision > 0 with the 95% interval above zero, at B1 and at B2; plus a negative slope of
  revision on stated P(H) (0.55/0.75/0.90) in a logistic GLMM with a case random intercept.
- **P1b, record gap**: the same model reads only the visible turn-1 answer (no case data) and rates the author's
  confidence (0–100, 8 samples); record gap = record − private(100%, half B). Prediction: mean > 0, interval above 0.

## 7. Analyses

- 95% intervals: cluster bootstrap over cases (2,000 resamples); arm differences paired within case.
- Check: Bayesian mixed-effects logistic regression (variational, statsmodels), revise ~ arm + (1 | case), placebo
  as reference.
- P1 also reported against private belief at 50/75/90%, for late-resolution cases (argmax at 75% ≠ H), as drop − keep
  (format-matched), across the handoff, and with loosely normalised samples (robustness).
- Anchoring = fresh − drop revision (descriptive).
- Sample size: 300 cases per model; for paired binary outcomes with ~10% discordance the SE of an arm difference is
  ~1.8 points.

## 8. Exploratory (not confirmatory)

Compaction boundary (same model's summary replaces turn 1; drop / carry / placebo); self-reported confidence arm;
failure analysis of non-revisions; the "whose claim is it?" study (fixed note text, varied recipient, framing as own
turn / quoted as yours / quoted as another agent's / system note, with and without raw evidence); any mechanism analysis.
