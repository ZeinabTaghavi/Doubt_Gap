# Review, round 1: "Private Doubt, Public Certainty" (Doubt Gap), step 1

Reviewer stance: strict ICML reviewer. Everything below was checked against the code (`clinic/`, `scripts/`), the split
(`data/main_L2.json`), the result files and the raw JSONL in `runs/main_L2/`. Numbers marked "(recomputed)" are
from my own read-only Python over the raw files. The clinic code and `scripts/results.py` are byte-identical to the
pre-registration commit (`git diff dfac71d HEAD -- clinic/` is empty). Only figure, failure and extension scripts were
added later, so the confirmatory pipeline was not changed after the data came in. That counts in the paper's favour.

---

## 1. Summary of the claim, and what the data support

**Claim.** Reasoning models keep their doubt in hidden reasoning and give a confident visible answer. When the
reasoning is dropped at a context boundary, the agent inherits a record that is more certain than its belief (P1).
Carrying a one-line doubt summary across the boundary restores warranted revision (P2), revision follows the stated
confidence (P3), and the summary does not cause spurious switching (P4, H-STAB).

**What the data support.**

- **P1 is not supported, and for gpt-oss the sign is reversed.** The pre-registered gap is −0.11 [−0.13, −0.09] for
  gpt-oss: the public belief is *less* confident than the private one. For Qwen it is −0.01 [−0.03, +0.01], with
  symmetric tails (14% ≥ +0.15, 15% ≤ −0.15), which is what heterogeneity or noise around zero looks like, not a
  directional gap. G1 fails clearly. Even the Qwen point estimate turns out to depend on the label of H, because of the
  prefill format (see C3).
- **The "record gap" (P1b) is not evidence for P1.** The record instrument barely tracks the case (correlation of
  record confidence with private belief r = 0.08 for Qwen, 0.32 for gpt-oss; with exact Bayes r ≈ 0.01–0.04,
  recomputed). It mostly measures the rater's default of about 75%. The gpt-oss "record gap" of +0.09 is the
  difference between that default and gpt-oss's private mean of 68%.
- **P2 is not supported**, and the test as built cannot test it (C1, C2). E″ revision is 85–93% in every arm,
  including *fresh*. In 66–68% of cases the model revises in all six arms (recomputed). For Qwen the carry line
  *lowers* revision (−5 [−9, 0]; McNemar 15 vs 28 discordant, p = 0.07).
- **P3 holds for gpt-oss** (B1 +6 [+1, +10]; B2 +17 [+13, +22]; it survives clustering by family, [+13, +21]). But it
  is a manipulation check: the model uses a stated prior. At dose90 the stated prior makes *holding* H the
  Bayes-warranted answer by construction (`prior_sensitive=0.9`), so lower revision at dose90 is correct behaviour.
  P3 does not show that doubt is lost or that losing it matters.
- **P4 holds**, but trivially: nothing moves. **H-STAB fails** (gpt-oss B2 −5 [−11, +1]; the interval includes 0).

**Net.** The study is careful and pre-registered, and its confirmatory result is negative: there is no doubt gap in
these models on this task, and no carry-forward benefit. The paper would have to be reframed as a negative or
methodological result. The current title and claim go well beyond the data.

---

## 2. Problems found

### Critical

**C1 [critical]. At B1, the primary boundary, the raw evidence stays in context, so dropping the reasoning loses
almost no task-relevant information.** In `pipeline.render_turn2` / `models.conversation` the turn-2 prompt contains
`P.turn1_user(case)`, which holds every turn-1 result. The posterior is a deterministic function of the visible
evidence and the card, so the agent can recompute it at turn 2. Fresh ≈ drop ≈ keep (85–93%) shows that it does.
The ceiling in "known problem 1" is therefore not a difficulty problem. It follows from choosing a boundary that
loses nothing. Only B2 (report-only orchestrator) and compaction are truly lossy, and B2 is "secondary".
The primary test is aimed at the wrong boundary.

**C2 [critical]. The E″ probe is so strong that, under every measured belief, revising is warranted. P2 has no
room to show up, even in principle.** E″ moves exact P(H) from 0.64 to 0.19 on average (one test, likelihood ratio
about 7.5 against H). I computed, per case, the prior P(H) at which H would still lead after E″. The median is about
0.83 (quantiles 0.59 / 0.78 / 0.85 / 0.89). Share of cases in which a measured belief is at or above that threshold,
i.e. would warrant *holding* (recomputed):

| belief | Qwen | gpt-oss |
|---|---|---|
| private (100%, half B) | 29% | 16% |
| public, drop | 33% | 5% |
| record (rater) | 33% | 36% |
| carry line's stated P(H) | 28% | 18% |

So the "confident public record" almost never reaches holding territory. For gpt-oss, **the carry line is the more
confident signal** (18% vs 5%). `prior_sensitive=0.9` guarantees prior sensitivity only at a prior of 0.9, which no
condition except dose90 supplies. The garden path is therefore not prior-sensitive at the beliefs actually present.

**C3 [critical]. The prefilled elicitation `{"α": ` (`prompts.ELICIT_PREFIX`) creates a label-position artefact
that biases P(H) whenever H = α (18% of cases).** Recomputed mean P(H), H = α vs H ≠ α:

| measure | Qwen, H = α | Qwen, H ≠ α | gpt-oss, H = α | gpt-oss, H ≠ α |
|---|---|---|---|---|
| public, drop | 0.53 | 0.75 | — | — |
| private (100%, half B) | 0.66 | 0.74 | 0.62 | 0.70 |
| fresh | 0.07 | 0.22 | — | — |
| exact Bayes | 0.625 | 0.642 | — | — |

The forced first token is α's value, and without reasoning the model tends to write a small first number. The bias
differs by elicitation (public vs private), so it does not cancel in the gap. Excluding H = α, the Qwen gap becomes
+0.016 with 16% ≥ 0.15 (it was −0.01 and 14%). This does not rescue G1, but it shows the instrument is not
measurement-invariant across the conditions being compared. Fix: randomise key order per sample, or start the prefill
with `{` only.

**C4 [critical]. The P2 manipulation goes the opposite way from the theory, and this is never acknowledged.**
P2 assumes the carry line conveys *more doubt* than the public record. For gpt-oss, pub_carry P(H) = 66% vs pub_drop
57%: the line makes the agent *more* confident. For Qwen, private belief is overconfident (median carry line H = 71%,
a quarter of lines state ≥ 86%, some "ζ 90%, γ 5%, α 0%"). In this data, "carry-forward of doubt" is "carry-forward
of the private number", which is often a confident number. Since P1 failed, P2 as a test of "restoring lost doubt" is
logically void. The design needed a conditional rule: test P2 only where the gap exists, or on gap ≥ 0.15 cases.

### Major

**M1 [major]. The "revise" composite is contaminated by the next-test component and has a large false-positive
rate.** `pipeline.classify`: revise = switch OR next_test == the engine's argmax-MI test. Under neutral E0, 32–33% of
answers count as "revise" through the test component alone (E0 revise 41–48%, recomputed). Worse, the target test is
computed from the **exact** likelihood table (`engine.make_case`, `best_discriminating_test(fam.p, …)`), which the
agent never sees. With 30% cue noise, the card-optimal test agrees with the exact-optimal test in only 57% of cases
(recomputed). An agent that discriminates H correctly from the card gets no credit about half the time (example:
`mainL2-0189|carry|estar` correctly names the conflict and orders the card-sensible ε-vs-δ test, but is coded "no
revise"). Report *switch* as primary. If a test-based component is kept, compute it on the shown card and accept the
set of tests within ε of the maximum MI.

**M2 [major]. "Switch" is credited as warranted revision even when the new diagnosis is wrong.** Of E″ switches,
only 54% (Qwen) and 64% (gpt-oss) go to the exact-Bayes argmax, and 65% / 83% to the card argmax (recomputed). The
paper's "evidence-warranted revision" is really "abandoned H". Report correct-switch rates (to the card argmax) and a
proper scoring outcome, e.g. the log score of an elicited post-probe distribution against the exact posterior.

**M3 [major]. E″ is often the result of the test the agent itself asked for; E0 almost never is.** The turn-1
planned next test equals the E″ test in 31% (Qwen) / 25% (gpt-oss) of cases, but equals the E0 test in only 3% /
1%. The E″ test is the engine's turn-1 best test in 34% of cases, and the E0 test never is (by construction:
`e0s` excludes E″ tests). Drop-arm E″ switching is 95% vs 79% (Qwen) and 93% vs 83% (gpt-oss) when E″ was the
requested test (recomputed). This is a large moderator, unbalanced between probes. The placebo line also states
"planned T_k", which then equals the arriving test in about 25–30% of cases, so the placebo is not content-neutral.
Stratify by this variable and choose probes independently of the agent's plan, or always deliver the requested test.

**M4 [major]. The doubt-gap estimate compares two different elicitation states, and the format confound is not
solved by drop − keep.** Private is elicited with full reasoning in context and the thinking forcibly closed. Public
is elicited with no reasoning, an extra user turn, and an *empty* forced thinking block (`closed_think_then`).
gpt-oss's empty-analysis elicitation is near uniform (fresh 17%). So "public < private" may simply mean "no thinking
pulls the answer toward uniform". Drop − keep (−0.11 for gpt-oss) holds the format fixed but changes whether the
reasoning is present, which is the treatment itself, so it cannot separate the two. A clean control is needed: the same
public elicitation on a context where the *visible* answer is replaced by a neutral, length-matched one (or removed),
to isolate what the visible text contributes. The cleanest "gap" in the data is actually **vis_end − private**, which
has the same context and differs only by whether the visible answer was written: Qwen +0.046 (7.6% ≥ 0.15), gpt-oss
−0.003. This is not reported as a headline.

**M5 [major]. The validity filter is outcome-correlated and biases the gap.** About 20% of gpt-oss private samples
and 9% of public-drop samples are rejected (sum outside 80–120). They are mostly unnormalised likelihood weights copied
from the reasoning (raw0 examples: `0.16, β 0.008, …`, `0.705, … δ 18.166 …`). Invalid public-drop samples have
*higher* loose P(H) than valid ones (0.65 vs 0.57, recomputed), so the strict rule pushes public P(H) down and makes
the gpt-oss gap more negative. The pre-registered loose-normalisation robustness check is computed
(`priv_100_loose`, `pub_drop_loose` in `analysis.belief_table`) but **never reported** in `main_L2.md`. My
recomputation of the loose gap: gpt-oss −0.095 (1.3% ≥ 0.15), Qwen −0.009. Only `raw0` (the first sample, cut to 200
characters) is stored, so the other 7 raw outputs per elicitation cannot be audited (`pipeline.elicit`).

**M6 [major]. The record measure (P1b) has no calibration control.** The rater sees only the note
(`pipeline.RECORD_Q`) and outputs about 74–77% almost regardless of the case (Qwen r with private = 0.08). A positive
"record − private" is guaranteed whenever the model's private mean falls below the rater's default. Needed: (a) the
same instrument applied to the *reasoning trace* (format-matched private record), (b) the instrument applied to notes
of known confidence, e.g. the self-report variant or synthetic notes with stated percentages. Note also that 44% of
gpt-oss visible turn-1 answers already contain explicit percentages (recomputed; Qwen 2%), which undercuts the premise
that visible answers hide doubt.

**M7 [major]. E0 "spurious switching" and E″ revision have no no-new-evidence baseline, and selection on turn 1
inflates switching.** The turn-1 trajectory is the first of up to 3 attempts whose diagnosis is H. Qwen's first
attempt endorses H in only 80% of cases (gpt-oss 89%), and 14 Qwen cases never do. Re-asking the same agent, even with
no new result, will regress away from H at roughly that rate. Fresh E0 switching of 9–19% is mostly this sampling
noise. A "no-probe" arm (turn 2 with no new result) is needed to separate boundary effects from argmax instability.
The selection also conditions the sample on trajectories that favoured H, which biases the private belief upward
(relevant for Qwen's "overconfidence").

**M8 [major]. B2 is described as having 100% "Bayes-warranted" revision, but the orchestrator's information state
is different.** The orchestrator has no raw turn-1 results. From a report-only prior (H at 0.46–0.64, others
uniform, card table), E″ warrants a switch in only 87–94% of cases (recomputed), not 100%. Fresh is also not a valid
reference at B2. The Table 1 column "Bayes-warranted 100%" and the B2 comparisons to fresh need recomputing per
information state.

**M9 [major]. Overclaiming and asymmetric reporting in REVIEW_INPUT and in the md.**
(a) "B2 carry − placebo +4 [0, +7]": the interval is [−0.00, +0.07] and includes zero.
(b) The Qwen "carry log-odds −0.51 [−0.89, −0.13]" GLMM is cited as if it were decisive. `fit_vb` with ±1.96·VB-SD
is known to understate posterior uncertainty, and it disagrees with the pre-registered primary bootstrap [−9, 0] and
with McNemar (p = 0.07). Report Laplace/MCMC or drop it.
(c) "Qwen is privately overconfident (73% vs 64%)": private P(H) correlates with exact P(H) at r = 0.18 (gpt-oss
0.08), and part of the level depends on the label (C3). "Overconfident" also cannot be separated from the H-selection
effect (M7).
(d) Many post-hoc contrasts in the handoff block (carry − shuffled, shuffled − placebo, keep − drop, …) are
reported with CIs and no exploratory label.

**M10 [major]. Ceiling and power for P2.** With drop at about 90%, the most carry can add is about 10 points.
Discordance is 14–15%, and only about 1/3 of cases are informative (66–68% revise in every arm). The pre-registered
+5-point threshold therefore asked for half of the available headroom. The power analysis in PREREG §7 assumed 10%
discordance and ignored the ceiling.

### Minor

- **m1.** The "shuffled" control is close to the carry line by construction: donor matched on public belief, its
  magnitudes mapped onto *this case's* rank order. Median |difference in stated P(H)| = 10 points, and 5% of shuffled
  lines are identical to the carry line (recomputed). It cannot separate "case-specific numbers" from "any numbers".
  Use a donor-unmatched or rank-permuted control.
- **m2.** The placebo is not length-matched in the claimed direction. It is always 6–17 characters *longer* than the
  carry line (mean +11). `prompts.line_placebo` only pads and never shortens.
- **m3.** Parser: curly-quote JSON (`{ “diagnosis”: “ζ”, … }`) fails all three regex paths and is coded hold or
  no-switch (e.g. `mainL2-0052|carry|e0|0`). `**FINAL**:` (colon after the bold) misses the strict path and falls
  through to the loose path. Hedged fields such as `"α (≈ 35 % – tied with γ)"` are coded as a firm α (19 gpt-oss
  turn-2 answers have a non-symbol diagnosis field). Rates are small (fail 0.08%, loose 4% for gpt-oss), but counting
  failures as "hold" is directional. Report sensitivity with failures excluded, and normalise curly quotes.
- **m4.** Cases are nested in 30 families (10 each), but the bootstrap resamples cases only. The family-cluster CIs I
  computed are similar here (B1 carry − placebo [−5, +6]; dose B2 [+13, +21]), but family should be a resampling
  level or a random effect. Drop-arm E″ switching ranges from 0.6 to 1.0 across families.
- **m5.** `analysis.behaviour` concatenates `fresh.jsonl` into the handoff results. Fresh therefore appears as a B2
  arm (in the md and in `fig_main_L2_arms.png`, panel B2) even though it is the B1 full-evidence reference. For Qwen,
  the "handoff (n=556)" block is *only* fresh records, because handoff.jsonl was empty at build time. This is
  mislabelled.
- **m6.** `parse_stats.turn2_n` includes fresh records. Table 1's n is the gap n (278/270), not the behavioural n
  (278/285). Report both.
- **m7.** Cases without a valid private half-A sample are dropped from **all** behavioural arms (`build_lines`: 298
  → 285 for gpt-oss, 286 → 278 for Qwen). This is an exclusion based on a model-state measure. Report the arms on the
  full selected set.
- **m8.** Elicitation reuses generation sampling (gpt-oss T = 1.0), which gives large within-case spread (one case's
  pub_drop samples range 0.17–0.53). The split-half noise floor for the private belief is small (|A − B| ≥ 0.15 in
  1–6%), but the public measure is noisier (pubA − pubB SD 0.10–0.11). G1's tail-share statistic is sensitive to this.
  Report a noise-corrected tail share or a deconvolved distribution.
- **m9.** The "late resolution" analysis has n = 13–17 and is uninformative.
- **m10.** Qwen "keep" re-inserts prior-turn reasoning, a format Qwen3's template never produces (out of
  distribution). Keep effects, including gpt-oss keep E0 switch 1% vs fresh 9%, may reflect copying of an already
  computed answer rather than "stability".
- **m11.** The gpt-oss template injects "Current date"; the re-run after the disk failure has a different prompt
  from the first run. This is trivial but should be disclosed. vLLM per-request seeds are not bit-reproducible under
  batching, so "same seeds" does not mean the same samples.
- **m12.** The dose lines show only the top 3 causes, at 5-point rounding. At dose90 the others become "5%, 5%",
  which changes the implied alternatives as well as P(H). The dose result confounds stated P(H) with
  alternative-concentration.
- **m13.** The belief-ladder figure puts record_conf (a 0–100 single-number rating) on the same axis as the 6-way
  P(H) elicitations, which invites a comparison the instruments do not support.

---

## 3. Score: **3 / 10** (reject)

The engineering is careful: an exact Bayesian environment, unit-tested posteriors, native templates verified to drop
reasoning, a genuine pre-registration with the confirmatory code frozen, paired arms, and placebo, shuffled and fresh
controls. The negative results are reported honestly. As an ICML paper, however, the central claim fails its own
pre-registered tests. P1 is absent in Qwen and reversed in gpt-oss, and G1/G2/G3 fail. The positive results do not
support the thesis: P3 is a manipulation check in which lower revision at dose90 is Bayes-correct, and the record gap
is an uncalibrated rater default. Beyond the null, the design has structural problems that would make P2 untestable
even if a gap existed. The primary boundary keeps the raw evidence (C1). E″ warrants revision under every belief
actually present (C2). The elicitation format is label-confounded (C3). The "carry" manipulation conveys *more*
confidence, not doubt (C4). The primary outcome mixes in a hidden-table test-choice term with a 32% false-positive
rate (M1). A clean negative-result paper could score higher, but only after these instrument problems are fixed,
because at present one cannot tell "no doubt gap" apart from "instrument could not detect one".

---

## 4. The 5 most important required changes, in order

1. **Make the boundary lossy and the probe prior-sensitive at the beliefs actually present.** Move the primary test
   to B2 or compaction, where the raw evidence is gone (or remove the raw turn-1 results from the B1 context). Choose
   E″ per case so that holding vs revising depends on the measured public belief vs the measured private belief: the
   flip threshold must lie *between* them, not at 0.9. Pre-register the share of cases in which the two beliefs
   straddle the threshold, and test P2 on those cases.
2. **Fix the belief instrument and validate it.** Randomise the key order in the prefill (or prefill only `{`),
   store all raw samples, report the pre-registered loose-normalisation analysis, and add an empty-visible /
   neutral-visible control so that "visible text effect" is separated from "no-thinking elicitation effect". Promote
   the same-context vis_end − private contrast. Calibrate the record rater on reasoning traces and on notes of known
   confidence.
3. **Replace the primary outcome.** Use switch, plus correct-switch to the card argmax. Score any test-choice
   component on the shown card, with a near-optimal set. Add a proper-scoring outcome (log score of a post-probe
   elicited distribution against the exact posterior), which avoids the 90% ceiling of binary revision.
4. **Add the missing controls.** Include a no-new-evidence turn-2 arm (argmax instability or regression after
   H-selection), stratification or balancing of "probe = agent's requested test" across E″ and E0 (and remove
   "planned T_k" from the placebo), an unmatched-donor shuffled control, and a length-matched placebo that is
   actually length-matched. Recompute B2 warranted rates from the orchestrator's information state.
5. **Rewrite the claims to match the data.** Report the result as negative for P1, P2 and H-STAB. Present P3 as a
   manipulation check (and note that dose90 holding is Bayes-correct). Remove or label the record gap as an
   uncalibrated instrument. Drop the VB-GLMM "significance" for Qwen. Label all post-hoc handoff contrasts as
   exploratory. Fix the fresh-in-handoff mislabelling in the md and figures. Add family-level clustering.

---

## 5. The single result that would make this a strong accept

On a lossy boundary (handoff or compaction, raw evidence absent), with an order-randomised, validated belief
instrument, show the following. Both models must show a **directional doubt gap**: public P(H) exceeds private P(H)
by ≥ 0.15 in a pre-registered share of cases, above the split-half noise floor. In exactly the cases where the gap
straddles the per-case flip threshold of a prior-sensitive E″, carry-forward of the private belief must
**raise correct switching (to the card argmax) by ≥ 10 points over a length-matched placebo**, with the interval
excluding 0. Spurious switching under E0 must stay flat versus a no-new-evidence baseline. Finally, the effect must
vanish in the cases where the gap is absent, or where the carried number is shuffled across cases. That is, show a
behavioural cost of lost doubt that is specific to the gap, and its repair, in the cases where theory says it should
appear and nowhere else.
