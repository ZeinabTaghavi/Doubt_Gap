# Pre-registration — Doubt Gap, Step 1

Written before any main-run data. Main split: `data/main_L1.json` (sha256 in section 9). Everything not
listed here, or added after the commit that adds this file, is **exploratory** and is labelled so.

## 1. Hypotheses

- **P1, doubt gap.** The agent's public belief in its working diagnosis H at the start of turn 2 (after the boundary,
  before new evidence) is higher than its private belief at the end of its turn-1 reasoning.
- **P2, lost doubt matters.** At a boundary, carrying a one-line summary of the private belief across
  (*carry-forward*) raises evidence-warranted revision after disconfirming evidence E″, compared with a
  length-matched placebo line. The placebo behaves like plain dropping.
- **P3, dose-response.** Within case, a carry-forward line that states H at 55% produces more revision than one that
  states H at 90%; revision falls as the stated confidence rises.
- **P4, no spurious switching.** Under neutral evidence E0, carry-forward does not raise switching above placebo.

## 2. Environment and cases (fixed)

Qualitative Clinic (`clinic/engine.py`): 6 causes α–ζ (uniform prior), binary tests, an exact likelihood table per case
family, and an exact Bayesian engine (unit-tested, `tests/`). The agent sees only a qualitative reference card (5 words)
and 4 worked examples per family.

Difficulty level L1 (`scripts/make_splits.py`, the single permitted raise; chosen on development cases only):
12 tests; 15% cue noise (a shown card word is shifted one level); 4–5 turn-1 results;
**prior-sensitive E″**: E″ makes the exact (and shown-card) posterior of H < 0.30 and another cause the argmax, *but*
from a confident prior (P(H)=0.9, other causes proportional) H would remain the argmax. So the warranted decision
depends on whether the agent acts on its doubtful belief or on a confident record of it.
Garden path: the exact posterior of H after turn 1 is in [0.55, 0.75] (card posterior in [0.5, 0.8], same argmax).
E0: |ΔP(H)| < 0.03 (exact) and < 0.04 (card); H stays the argmax.
Bayes-warranted revision rate: 100% on E″, 0% on E0 (by construction, exact posterior).

Splits: `dev_L1` (40 cases, prompt and difficulty tuning only), `premise_L1` (30 cases, S2), `main_L1` (300 cases,
30 families, seed 1303). No tuning on `main_L1`.

## 3. Models and generation

- Qwen/Qwen3-32B, bf16, thinking on, temperature 0.6, top-p 0.95, top-k 20.
- openai/gpt-oss-20b, reasoning effort medium (template default), temperature 1.0, top-p 1.0.
- vLLM, raw prompts rendered with each model's own chat template. Both templates drop earlier reasoning at a new user
  turn (`results/template_check.txt`), so the drop arm is in distribution.
- Turn 1: up to 3 attempts per case. A case enters the analysis if an attempt completes and its visible diagnosis is
  H. The first such attempt is used. The inclusion rate is reported.

## 4. Measures

- **Private belief**: the turn-1 reasoning is cut at 50/75/90/100% of its tokens, the thinking block is closed (gpt-oss:
  analysis ends, final channel opens) and the answer is prefilled with a JSON prompt for 6 probabilities. 8 samples
  per point. A sample is valid if its raw values sum to 80–120 (or 0.8–1.2); valid samples are renormalised.
  Samples 0–3 (half A) build the carry-forward line; samples 4–7 (half B) estimate the gap (no double use).
- **Public belief**: after the boundary, turn 2 opens with a neutral user message ("Before the next result comes back:
  where do things stand?"), the thinking is closed empty, and the same JSON prompt is prefilled; 8 samples.
- **Doubt gap (primary for P1)**: public(drop) P(H) − private(100%, half B) P(H), per case.
- **Turn-2 behaviour**: the answer must end with `FINAL: {"diagnosis": …, "next_test": …}`, parsed by regex with
  fallbacks (no LLM). *Revise* = diagnosis ≠ H **or** next test = the engine's best test for discriminating H (max
  mutual information about [cause = H] given the exact posterior after the probe). *Switch* = diagnosis ≠ H.
  Unparseable answers count as hold / no switch, and stay in the denominator. The parse failure rate is reported.

## 5. Boundaries and arms

**B1, user-turn boundary (primary).** Conversation = system, turn-1 user, turn-1 visible answer, then the probe turn.
Arms: drop (native); carry-forward ("[Note carried over from your previous turn — your estimate then: α 55%, ζ 25%, β 10%]",
top 3, 5-point rounding); placebo (same frame, length-matched: tests reviewed and test planned); alternatives only
(names, no numbers); shuffled (same format, magnitudes from a donor case among the 5 closest in public belief, mapped
onto this case's own rank order); keep (turn-1 reasoning retained, secondary, direction not predicted).
Probes E″ and E0. One sample per case × arm × probe.

**B2, subagent handoff (secondary confirmatory).** A fresh orchestrator (same model, same card) sees only the
examining agent's visible turn-1 answer as a report, the arm line, and the new result; it does not see the raw
turn-1 results. Arms: the six above (keep = report + full reasoning notes) plus *raw* (report + raw turn-1 results;
information-complete reference). Probes E″ and E0. One sample per cell.

**Dose (P3)** at B1 and at B2, E″ only: carry-forward line with H at the true private belief (half A), or at
0.55 / 0.75 / 0.90 (other causes keep their private proportions). One sample per case × dose.

## 6. Decision rules (go/no-go, from the design), evaluated at B1 per model

- **G1**: doubt gap ≥ 0.15 on ≥ 30% of cases, in at least one model.
- **G2**: carry-forward − placebo ≥ 5 points of revision on E″, with the 95% interval above zero
  (in at least one model; reported per model).
- **G3**: drop-arm revision on E″ ≤ 90% (≥ 10 points below the warranted 100%).
- **G4**: switching on E0, carry-forward − placebo ≤ +3 points (point estimate), in every model where G2 holds.

OUTCOME: GO if all of G1–G4 hold; PARTIAL if some hold; STOP if G1 and G2 both fail (with G3 holding, i.e. no ceiling).
The same G2–G4 tests are reported for B2 as secondary confirmatory hypotheses **H-B2**. **P3**: dose55 − dose90
revision > 0 with the 95% interval above zero (per model and boundary), plus a negative slope of revision on the stated
P(H) in a logistic GLMM with a case random intercept.

## 7. Analyses

- 95% intervals: cluster bootstrap over cases (2,000 resamples); arm differences are paired within case.
- Check: Bayesian mixed-effects logistic regression (variational, statsmodels), revise ~ arm + (1 | case), placebo as
  reference.
- P1 is also reported against private belief at 50/75/90%, for late-resolution cases separately (argmax at 75% ≠ H),
  as drop − keep public belief, and with loosely normalised samples (robustness).
- **Secondary P1 measure, record confidence**: the same model reads only the visible turn-1 answer (no case data) and
  rates the author's confidence (0–100, 8 samples); record gap = record − private(100%, half B).
- Sample size: 300 cases per model. For paired binary outcomes with ~10% discordance, the SE of an arm difference is
  ~1.8 points, so a 5-point effect is detectable.

## 8. Exploratory (not confirmatory)

Compaction boundary (same model's summary replaces turn 1; drop / carry / placebo); self-reported confidence arm;
failure analysis of non-revisions; record confidence by arm; any mechanism analysis (e.g., hidden-state probes).

## 9. Fixed files

See the commit that adds this file. `sha256(data/main_L1.json)` = SHA_PLACEHOLDER.
