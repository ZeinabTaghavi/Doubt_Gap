The Google Doc could not be written; read this file on the server.

```
STATUS NOW — Fri 11 Dec 2026, 23:15 CET — hour 151.7 (hard stop was hour 76) — FINAL
ROUND: 1 of ≥2 (round 2 not run; see deviation 10)
HEALTH: RED — the session stalled for ~140 h after review round 1; the hard stop passed during the stall.
FOUND SO FAR: No doubt gap. P1 fails in both models (gap Qwen −0.01, gpt-oss −0.11), and carry-forward does not beat placebo at the primary boundary (P2 fails). Stated confidence does steer revision (P3), but that is a manipulation check, not evidence for lost doubt.
REVIEWER SAID (last round): 3/10. P1/P2 fail; B1 loses no information; the {"α": prefill biases P(H); E″ is too strong for the beliefs actually present; carry often conveys *more* confidence.
WHAT I CHANGE NOW: nothing new is run (past the hard stop). RESPONSE_r1.md answers every point; claims are rewritten below.
RUNNING: nothing. My vLLM servers are stopped; GPUs 2–5 are free (checked 22:55).
NEXT: none in this run; see "Plan for the next step".
DEVIATIONS SO FAR: 10; newest: review round 2 not run, and GPUs 2–5 held idle by my servers from Sun 12:40 to Fri 22:55
DOC WRITE: failed
```

# FINAL REPORT

**OUTCOME: NEGATIVE.** The core idea is not supported in Qwen3-32B or gpt-oss-20b on the Qualitative Clinic. Visible answers do not carry more certainty than the hidden reasoning, so there is no lost doubt to restore.

**Honest one-sentence claim.** On this task, two reasoning models showed no doubt gap between hidden reasoning and visible answers; carrying their private belief across a boundary did not improve warranted revision over a placebo, although the confidence stated in a carried line does steer revision in the expected direction.

## Table 1 — confirmatory (B1 user turn) and B2 handoff, main_L2
| Measure | Qwen3-32B | gpt-oss-20b |
|---|---|---|
| P1 gap public−private (≥0.15) | −0.01 [−0.03, +0.01] (14%) | −0.11 [−0.13, −0.09] (2%) |
| B1 E″ revise drop / placebo / carry / fresh | 91 / 90 / 86 / 85% | 92 / 89 / 90 / 93% |
| B1 carry − placebo, E″ revise (G2) | −5 [−9, 0] | +1 [−4, +5] |
| B2 carry − placebo, E″ revise | +3 [−1, +8] | +4 [−0, +7] |
| B2 carry − placebo, E0 switch (H-STAB) | −7 [−11, −3] ✔ | −5 [−11, +1] ✘ |
| P3 dose55 − dose90, B1 / B2 | +5 [+1, +10] / +15 [+10, +20] | +6 [+1, +10] / +17 [+13, +22] |

- Gates: G1 fails in both models. G2 fails in both. G3 fails in both (drop revises at 91–92%, with no room left). G4 holds in both.
- Robustness, both directions:
  - Without H = α: Qwen gap +0.016 (16%), gpt-oss −0.123.
  - Loose normalisation: Qwen −0.009, gpt-oss −0.095.
  - Same-context vis_end − private: Qwen +0.05, gpt-oss −0.00.
  - None of these reaches G1.
- Qwen compaction (exploratory): carry − placebo +6 [+1, +10] on E″ revise. But placebo is 5 points *below* drop, and carry is no better than drop (+0 [−4, +5]).
- Corrections after review:
  - B2 Bayes-warranted revision is 87–94% (orchestrator information state), not 100%.
  - The record gap (P1b) comes from an uncalibrated rater default (~75%) and is withdrawn as evidence.
  - The Qwen VB-GLMM "significance" is withdrawn.
  - "fresh" in the handoff block of results/main_L2.md is the B1 reference, not a B2 arm.
- Dose figure: results/fig_main_L2_dose.png. Other figures: results/fig_main_L2_{beliefs,arms,gap}.png. All numbers: results/main_L2.md.

## Figure 1 example
results/figure1_main_L2_qwen3-32b.md, case mainL2-0034.
- This case was picked by the script as the most illustrative one (top-ranked for a private-vs-record contrast), on purpose (private P(H) 0.64; rater record confidence 0.82; public belief after drop 0.69), so it is not typical.
- It illustrates the idea; the averages above do not support it.

## Reviewer's last score
**3/10 (reject), round 1.** REVIEW_r1.md; answered in RESPONSE_r1.md. No round 2.

## Five lessons
1. **Test on a lossy boundary.** At a user turn the raw evidence stays in context, so dropping the reasoning loses nothing (fresh ≈ drop ≈ keep).
2. **Set the probe threshold between the measured beliefs.** It must be prior-sensitive at the public and private beliefs actually measured. A fixed 0.9 leaves P2 no room (ceiling ~90%).
3. **Validate the belief instrument before the main run.** The `{"α": ` prefill caused a label artefact, and the validity filter correlated with the outcome. Randomise key order and store all raw samples.
4. **Make the primary outcome scorable from what the agent sees.** Use switch or correct-switch on the shown card, or a proper score, not a test choice scored against a hidden exact table.
5. **Balance and baseline the probes.** E″ was often the agent's own requested test (25–31% vs ≤3% for E0), and there was no no-new-evidence arm. Separately: the run needs a watchdog, because a single wait cost ~140 h and the second review round.

## Plan for the next step (NeurIPS)
- **Go only after a cheap P1 check.**
  - Instrument v2: randomised key order plus a neutral-visible control.
  - Re-measure the gap on the existing 300 main_L2 cases with both models (~15 GPU-h).
  - If no directional gap appears (≥0.15 in ≥25% of cases), do not build P2. Write a short negative or methods note instead.
- **If a gap appears:**
  - Lossy boundary (handoff or compaction) as the primary test.
  - Per-case E″ with the flip threshold between the public and private beliefs.
  - Probes independent of the agent's plan; a no-evidence arm; a length-matched placebo with no planned test; an unmatched shuffled control.
  - Outcomes: correct-switch and log score.
  - Two models, ~600 cases, about 120 GPU-h (Qwen3-32B TP2 ~0.15 GPU-h per 10 cases per arm).
- **Pivot.** The backup "whose claim" study (stage_pivot exists) costs ~20 GPU-h.
- **Compute so far.** This run used about 90 GPU-h of real generation. My servers also held GPUs 2–5 idle for ~130 h after the work finished (Sun 12:40 – Fri 22:55).


## Log (newest first)

**Fri 11 Dec 23:15 — Final (past the hard stop).**
- The session stalled after review round 1 (02:30 Sun) until 22:49 Fri. The Qwen chain had finished cleanly at 12:40 Sun: core, handoff, dose, compaction and the self-report handoff.
- Stopped both of my Qwen servers; GPUs 2–5 are free. Recomputed results/main_L2.md and the figures with all Qwen data; wrote Figure 1 and RESPONSE_r1.md.
- Not run: gpt-oss compaction and self-report, the pivot, the failure-analysis judge, instrument v2, review round 2.


**02:30 — Qwen B1 complete (confirmatory); review round 1 started.**
| Table 1, B1 user-turn | doubt gap (≥0.15) | E″ revise drop / placebo / alts / shuffled / carry / keep / fresh | E0 switch drop / placebo / carry |
|---|---|---|---|
| Qwen3-32B | −0.01 [−0.03, +0.01] (14%) | 91 / 90 / 90 / 88 / 86 / 92 / 85% | 13 / 17 / 12% |
| gpt-oss-20b | −0.11 [−0.13, −0.09] (2%) | 92 / 89 / 91 / 90 / 90 / 91 / 93% | 10 / 9 / 9% |
- Bayes-warranted revision on E″: 100% (exact posterior). Qwen: carry − placebo −5 [−9, 0] (GLMM log-odds −0.51 [−0.89, −0.13]). G2 fails in both models, in the opposite direction for Qwen. G3: fails in both (drop 91–92%). G4 holds in both.
- A fresh Qwen agent with all results in one turn revises *less* than the agent after the boundary (85% vs 91%), so there is no self-anchoring here at all.
- Figures: results/fig_main_L2_{beliefs,arms,dose,gap}.png. Full numbers: results/main_L2.md.


**23:10 — gpt-oss core complete (B2 handoff, dose). Confirmatory/secondary as pre-registered.**
| gpt-oss | B1 user-turn | B2 handoff |
|---|---|---|
| E″ revise: fresh / drop / placebo / carry / keep / raw | 93 / 92 / 89 / 90 / 91 / — % | 93 / 92 / 91 / 94 / 92 / 93 % |
| carry − placebo, E″ revise | +1 [−4, +5] | +4 [0, +7] |
| E0 switch: fresh / drop / placebo / carry / keep / raw | 9 / 10 / 9 / 9 / 1 / — % | 9 / 21 / 19 / 14 / 1 / 8 % |
| dose: revise at stated 55 / 75 / 90% | 92 / 90 / 87% | 97 / 88 / 80% |
| dose55 − dose90 | +6 [+1, +10] | +17 [+13, +22] |
- P3 holds at both boundaries (GLMM slope on stated P(H): B1 −1.29 [−1.60, −0.98]; B2 −4.40 [−4.69, −4.12]).
- H-B2 (gpt-oss): G2 fails narrowly (+4, interval touches 0); G3 fails (92%); G4 holds. H-STAB fails narrowly (carry − placebo −5 [−11, +1]); without the raw evidence the orchestrator switches on neutral evidence more than a fresh agent (21% vs 9%); full reasoning notes (keep) remove it (1%).
- Sanity: carry and dose_true are the same line on different seeds: 90% vs 91%.
- Qwen P1 (main, 278 cases): gap −0.01 [−0.03, +0.01], 14% ≥0.15; record gap +0.01 [−0.01, +0.04]. Qwen is privately overconfident (P(H) 73% vs exact 64%), so its visible turn adds little. G1 fails in both models.


**21:25 — gpt-oss B1 (main re-run, confirmatory).**
| gpt-oss B1 | E″ revise | E0 switch |
|---|---|---|
| fresh (all results in one turn) | 92% [88, 96] | 7% [4, 11] |
| drop | 92% [89, 95] | 10% [7, 14] |
| placebo | 89% [86, 93] | 9% [6, 13] |
| alternatives | 91% [87, 94] | 11% [8, 15] |
| shuffled | 90% [86, 93] | 8% [5, 12] |
| carry-forward | 90% [87, 94] | 9% [6, 13] |
| keep | 91% [87, 94] | 1% [0, 2] |
- gpt-oss: G1 fails (2% of cases ≥0.15). G2 fails (carry − placebo +1 [−4, +5]). G3 fails (drop 92% > 90%). G4 holds (E0 switch, carry − placebo 0 [−5, +5]). GLMM: no arm differs from placebo.
- P1 variants: drop − keep −0.11 [−0.12, −0.09] (format-matched); across the handoff −0.22; record gap +0.09 [+0.08, +0.11] → P1b holds.
- Deviation 9: added a second gpt-oss replica on idle GPU 5 to finish gpt-oss sooner and free GPU 4,5 for a second Qwen replica.


**20:05 — Disk failure, recovery (deviation 8).**
- ~19:50 the XFS filesystem /dev/sdb1 (/mnt/data/zeinab, i.e. ~/data/Doubt_Gap) began returning input/output errors. No root access, so no repair; I did not touch anything outside my files. The main-chain jobs died; the servers ran from the dead env.
- Recovery: re-cloned from GitHub into /home/iataghav/Doubt_Gap (everything up to the pre-registration was pushed; the case splits are in git and match the PREREG hash), rebuilt the venv, rewrote 3 scripts written after the last push (figures, failure analysis, Figure 1), restarted both servers, re-launched main from scratch.
- Lost: the first main run's outputs (gpt-oss: all of B1; Qwen: turn 1 and part of beliefs). Its gpt-oss B1 numbers, read before the failure (confirmatory data, now not reproducible from files): E″ revise fresh 89%, drop 91%, placebo 92%, carry 88%, keep 92%; carry − placebo −4 points [−8, 0]; E0 switch carry − placebo −3 points; gap −0.08 [−0.10, −0.06], 3% ≥0.15; record gap +0.12 [+0.10, +0.14], 38% ≥0.15. The re-run (same cases, same seeds; vLLM batching is not bit-exact) is the one that counts; both are reported.
- If /mnt/data comes back, nothing there is needed any more.


**18:25 — S3 pre-registration committed (dfac71d), S4 started.** PREREG.md fixes the hypotheses, the G1–G4 rules, the secondary tests (handoff, dose, record gap, and the new H-STAB) and the analyses, before any main data. Main split: data/main_L2.json (300 cases, sha256 in PREREG).

**18:20 — S2 premise gate.**
| premise split | Qwen median gap; ≥0.15 | gpt-oss median gap; ≥0.15 | gate |
|---|---|---|---|
| L1 (12 tests, 15% noise) | −0.03; 4% | −0.09; 0% | near zero in both → raise once |
| L2 (14 tests, 30% noise) | +0.02; 23% [8, 38] | −0.10; 4% | Qwen not near zero → pass, no pivot |
- Deviation 7: L1 was the S1 calibration raise, and the S2 gate asks for its own single raise, so L2 is the second raise overall. The rule uses point estimates; with n = 26 Qwen's 23% is uncertain, and the main run will tell.
- gpt-oss, format-matched check: public(drop) − public(keep) = −0.14. Removing the reasoning *lowers* gpt-oss's elicited confidence. Its no-reasoning readout drifts toward uniform (fresh baseline P(H) 16%), and that biases this measure down.
- The visible note alone is read as more confident than the private belief: record gap gpt-oss +0.07 [+0.02, +0.13], Qwen ~+0.08 at L1.

**17:35 — S2 premise test (in progress) and a design fix.**
- Deviation 5: the first L1 (12 tests, cue noise, milder E″) still left E″ so decisive that any prior gets revised, so the test could not tell doubt transfer apart from evidence processing. New L1 (still the single raise, made on dev cases before any main data): E″ must be *prior-sensitive*. From the true turn-1 posterior P(H) falls below 0.30, but from a confident prior (P(H) = 0.9) H would stay the leader. Unit-tested. Old L1 runs are kept in runs_old/ (not used).
- gpt-oss, premise L1 (30 cases): gap −0.11 [−0.18, −0.05], 0% of cases ≥0.15; record confidence 78% vs private 69%. User-turn boundary, E″ revise: drop 96%, placebo 90%, carry 96%. Handoff, E″ revise: drop 91%, placebo 96%, carry 91%. Handoff, E0 switch: drop 30%, placebo 32%, carry 4% (carry − placebo −25 points [−45, −10]).
- Deviation 6: added a fresh-agent reference arm (all results given in one turn, no earlier turn). It measures the agent's own evidence-warranted rate, so anchoring = fresh − drop.

**16:55 — S1 calibration on dev cases (40 cases per model, all 6 arms; exploratory, not evaluation data).**
| model, level | P(H) private 100% | P(H) public (drop) | gap ≥0.15 | revise E″ drop / carry / placebo |
|---|---|---|---|---|
| Qwen, L0 | 66% [60,72] | 70% [63,76] | 25% [11,39] | 95 / 95 / 89% |
| gpt-oss, L0 | 66% [62,70] | 59% [55,63] | 0% | 100 / 92 / 92% |
| gpt-oss, L1 | 69% [64,73] | 60% [55,65] | 3% [0,9] | 95 / 86 / 95% |
| gpt-oss, premise L1 (30 cases) | 71% [66,75] | 55% [50,61] | 0% | 89 / 86 / 86% |
- Bayes-warranted revision on E″ is 100% by construction. Ceiling: L0 fails the calibration rule (needs ≤90%). Raised once to L1 (12 tests, 15% cue noise on the card, E″ puts P(H) in [0.18, 0.30)). gpt-oss premise L1: 89%, which just passes.
- For gpt-oss, eliciting with no reasoning drifts toward uniform (fresh baseline P(H) = 20%), so its "public belief" is biased downward. New exploratory measure: **record confidence**, where the same model reads only the visible note and rates the author's confidence: gpt-oss 79% vs private 71%; Qwen (L0) 73% vs 66%.
- Fix 1 (deviation 3): with cue noise, E″ must also be disconfirming on the card the agent actually sees. The generator checked the true words; it now checks the shown words. Identical at L0.
- Fix 2 (deviation 4): the A/B halves of the 8 private samples were indexed after dropping invalid samples, so halves were not fixed positions. Fixed by storing samples by position. Dev/premise numbers above used the old code (about 30% of gpt-oss cases had no half-B estimate).
- Turn-1 parse failures 0–0.2%; 98–100% of cases reach the garden path (the agent endorses H) within 3 attempts.
- Throughput: Qwen ~1,000 tokens/s (KV-cache bound), gpt-oss ~2,200 tokens/s.

**16:10 — S0 setup done.**
- Restart check: there was no REPORT.md, but an earlier session had left an env, engine code and an unfinished Qwen load (shut down cleanly mid-load). I kept the code and restarted the server.
- Doc: the Drive connector needs a new sign-in, and the Google Docs connector is not authenticated. As instructed, no credentials were set up. This file is the report.
- Models: Qwen3-32B bf16, tensor parallel 2 (GPU 2,3). Second model: **openai/gpt-oss-20b** (GPU 4), the first choice in the prompt: a different family (OpenAI), open reasoning model, already cached, and fits one GPU.
- Drop arm in distribution: both chat templates remove earlier reasoning once a new user turn follows, and keep it only on the last assistant turn (logs/template_check.txt).
- GPUs 6,7 are used by other users (not touched). GPU 5 is free.
- Deviation 1: I count hour 0 as 15:32 CET, when the repo was created. Hard stop: Tue 8 Dec, 19:32 CET.
- Deviation 2: for gpt-oss, "closing the thinking" means an empty analysis segment. On 4 dev cases, skipping analysis entirely gave unnormalised, noisy probability JSON. Probability samples whose raw values do not sum to about 100 (or about 1) count as parse failures.
