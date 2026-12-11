# Response to review round 1 (REVIEW_r1.md, score 3/10)

Context: the session sat idle for about 140 h after the review came back (Sun 6 Dec 02:30 CET). When it resumed (Fri 11 Dec 22:49 CET), the hard stop (Tue 8 Dec 19:32 CET) had passed. No new runs were possible, so I make no change that needs new model calls. Every point is answered below. I checked C3 and M3 myself before the stall; both are confirmed.

| # | Verdict | Answer |
|---|---|---|
| C1 B1 loses no information | **Accepted; not possible in time** | Correct: the raw turn-1 results stay in the B1 context. The primary test of the next step must sit on a lossy boundary (B2 or compaction). Recorded as lesson 1. |
| C2 E″ too strong for measured beliefs | **Accepted; not possible in time** | Correct: prior_sensitive=0.9 only bites at a prior of 0.9. The next design picks E″ per case so that the flip threshold lies between the measured public and private beliefs. |
| C3 `{"α": ` prefill bias | **Accepted (verified); not possible in time** | Verified: Qwen pub_drop 0.53 (H=α) vs 0.75 (H≠α). Gap without H=α: Qwen +0.016 (16% ≥0.15), gpt-oss −0.123 (2%). G1 still fails either way. The fix (randomised key order, permutation stored) is the first item of the next step. |
| C4 carry raises confidence | **Accepted** | Correct: for gpt-oss, pub_carry 66% vs pub_drop 57%. P2 as a test of "restoring lost doubt" is void where P1 is absent. Stated in the final claim. |
| M1 revise contaminated | **Accepted (reporting)** | The final report quotes *switch* next to revise. The card-based test target is not computed (not possible in time). |
| M2 wrong-target switches | **Accepted; not possible in time** | Correct-switch rates were not computed for the final report; this is in the plan. |
| M3 E″ = requested test (31% / 25% vs ≤3%) | **Accepted (verified)** | A large confound. The next design delivers probes independently of the agent's plan and removes "planned T_k" from the placebo. |
| M4 format confound | **Accepted** | vis_end − private is now reported (Qwen +0.05, gpt-oss −0.00). The neutral-visible control was not run. |
| M5 validity filter | **Accepted** | Loose gaps are reported in the final report (gpt-oss −0.095, Qwen −0.009). The conclusion is unchanged. |
| M6 record uncalibrated | **Accepted** | The record gap is relabelled "uncalibrated, not evidence for P1". |
| M7 no no-evidence baseline | **Accepted; not possible in time** | Without this baseline, E0 switching can't be split into boundary effects and argmax instability. Said so in the report. |
| M8 B2 warranted rate | **Accepted** | The B2 Bayes-warranted rate is 87–94%, not 100%; corrected in the final report. |
| M9 overclaiming | **Accepted** | "+4 [0, +7]" is now written as "[−0.00, +0.07], includes 0". The VB-GLMM for Qwen is dropped as evidence. Handoff contrasts other than carry − placebo and dose are labelled exploratory. "Overconfident" is softened. |
| M10 ceiling / power | **Accepted** | Recorded as a lesson. |
| m1 shuffled too close | Accepted | Next design: an unmatched donor. |
| m2 placebo longer | Accepted | Next design: exact length matching. |
| m3 parser | Accepted | Rates are tiny (≤0.5% fail); not re-scored. |
| m4 family clustering | Accepted | The reviewer's family-cluster CIs agree with mine (B1 [−5, +6]; dose B2 [+13, +21]). Cited. |
| m5 fresh in the handoff block | Accepted | In results/main_L2.md, "fresh" under handoff is the B1 reference, not a B2 arm; flagged in the report. The code is not changed. |
| m6, m7 n / exclusions | Accepted | Both ns are reported. Arms on the full set were not re-run. |
| m8 elicitation noise | Accepted | Noted. |
| m9 late resolution | Accepted | Dropped from claims. |
| m10 Qwen keep out of distribution | Accepted | Noted as a caveat on the keep arms. |
| m11 date injection / seeds | Accepted | Disclosed. |
| m12 dose lines | Accepted | P3 is described as a manipulation check, with this confound. |
| m13 belief figure | Accepted | Noted. |

Round 2 was not run: the hard stop passed during the stall. The prompt asked for at least 2 rounds; this is a deviation (no. 10).
