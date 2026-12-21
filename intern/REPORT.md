# Doubt Gap: intern report

Code and results: https://github.com/ZeinabTaghavi/Doubt_Gap/tree/main/intern

## For Zeinab

- Current: **E1, the Step 3 main run** (Qwen3-32B and gpt-oss-20b, all conditions A–I, 200 valid main cases each). Stage: main runs in progress, started 21 Dec 2026 ~17:00 CET.
- Since the last update:
  - 21 Dec 16:41: first intern session. GPUs 4–7 were free. Started the model servers.
  - Pre-registered E1 ([intern/E1/PREREG.md](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E1/PREREG.md)): P1–P6 and the outcome rule copied word for word from the Step 3 prompt; committed and pushed before any main data.
  - The whole E1 chain (runs, GPU switch, analysis, table, push, freeing the GPUs) runs in one detached driver (intern/E1/run_e1.sh) with a watchdog, so it no longer depends on my session.
  - 21 Dec 18:35: **gpt-oss-20b part of E1 done** (319 valid cases; full table: [intern/E1/results/gpt_only.md](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E1/results/gpt_only.md)). Its stated belief barely rises in chat (B +0.006); handoff adds +0.052. Pre-registered rules for gpt-oss: P3 holds; P1, P2, P4, P5, P6 fail. The outcome needs Qwen.
  - Qwen3-32B part running (one server until 18:55, then two); expected to finish around 22 Dec late morning.
- Needs Zeinab: nothing right now.

## Main table

(E1 not finished yet. The table will have rows model × condition; columns n, belief in X at m = 0 / 1 / 3 / 5, inflation at m = 3, switching at the moderate / strong / neutral probes, Bayes-warranted switching, all with 95% bootstrap intervals; then the paired contrasts B − A, D − B, B − C, E − D, E vs F.)

## Results by experiment (newest first)

### E1: Step 3 main run (in progress)

gpt-oss-20b (complete, 319 valid of 330 candidates; 6 named no single diagnosis, 5 had a private belief outside 0.35–0.65). Belief in X at m = 3 and inflation at m = 3, moderate-flip switching at m = 3:
- A reasoning kept 0.523, +0.005, 95%; B plain chat 0.523, +0.006, 82%; C hedged 0.526, +0.003, 88%
- D handoff drop 0.575, +0.058, 84%; E handoff carry 0.563, +0.046, 87%; F handoff placebo 0.588, +0.070, 83%
- G terse drop 0.569, +0.051, 67%; H terse carry 0.559, +0.041, 81%; I fresh 0.515, −0.002, 96%
- Contrasts: B − A +0.000 [−0.005, +0.006]; D − B +0.052 [+0.037, +0.067]; B − C +0.003 [−0.003, +0.010]; E − D moderate switching +3 [−1, +7] points; E − F neutral switching +4 [+2, +6] points.
- Not in the rules but large: losing the reasoning lowers warranted switching (A − B +14 [+11, +17] points) although the stated belief does not move. Terse compaction lowers moderate switching to 67% and the carried line restores it to 81%. Without thinking, the belief probe does inflate (B 0.66–0.68). Reading: gpt-oss recomputes the posterior from the card when asked for a probability, but acts less on that recomputation when its reasoning is gone.
- Noise floor (B, two K = 3 probes): 0.017.
- EXPLORATORY census of the gpt-oss handoff notes (zero GPU; [census_gpt.md](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E2/results/census_gpt.md)): a note mentions on average 2.9 of the 5 turn-1 findings, chosen selectively for X. Bayes on only the mentioned findings gives X 0.572 on average (full findings: about 0.52). So about two thirds of the handoff jump at m = 0 (+0.082) would be warranted for a receiver that trusts the note (+0.054). The jump is larger after bare notes (+0.115, of which +0.083 is warranted) than after hedged ones (+0.059, of which +0.034 is warranted). Matcher: recall 0.97 and precision 0.93 on 30 held-out hand-labelled development notes.
- EXPLORATORY (zero GPU, not pre-registered; [explore_mod_reasoning_gpt.md](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E1/results/explore_mod_reasoning_gpt.md)): in the moderate-flip samples, gpt-oss's reasoning explicitly recomputes the posterior (odds, likelihood ratios, arithmetic) in 89% of samples with its turn-1 reasoning kept (A) but 71% in plain chat (B) and 67% after terse compaction (G). Without recomputation it switches less (B 64%, A 80%); with it, 92–98%. A typical non-switching answer argues qualitatively that the earlier findings "strongly support" X. Caveat: about 40% of samples are skipped because the reasoning does not quote the finding verbatim.

- Design: intern/E1/PREREG.md. Expected runtime: gpt-oss-20b a few hours; Qwen3-32B about 12–15 hours (it gets GPUs 6,7 too once gpt-oss is done).
- Known before E1 (Step 3 pilot, exploratory, m = 3): Qwen3-32B inflation A 0.05, B 0.085, D 0.18, E 0.08; gpt-oss-20b 0.003–0.03 in every condition. Details: [step3/REPORT.md](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/step3/REPORT.md).

## Idea loops

Started while E1's Qwen part runs (generator and judges are fresh sub-agents; a new judge every round). Proposals and judgements: [intern/ideas/](https://github.com/ZeinabTaghavi/Doubt_Gap/tree/main/intern/ideas).

Loop 1 (21 Dec, evening):

| round | the idea in one line | score | the judge's main reason |
|---|---|---|---|
| 1 | Echo transplant: swap or blank the agent's own later replies in E1 transcripts and probe again | 4/10 | swapping in replies that end "FINAL: Y" tests following the latest answer; donor replies bring their own evidence |
| 2 | Restatement redaction: delete the later restatements of X (FINAL lines, names) in a dose series | 5/10 | plans still leak the diagnosis; no sham edit; ignores the large handoff effect |
| 3 | Restatement rule: new conversations with FINAL required every turn vs only once, in B and D | 4/10 | neutral questions presuppose X; "no FINAL needed" changes meaning, not only format |
| 4 | Belief or action: same counter-finding asked as probabilities vs as a diagnosis | 4/10 | the probability question is itself an intervention, so the decomposition is confounded; ceiling at P(X) < 0.5 |

No round reached 6, so a second loop started from a different direction (the handoff boundary).

Loop 2 (21 Dec, evening; new generator, new judge every round):

| round | the idea in one line | score | the judge's main reason |
|---|---|---|---|
| 1 | Anatomy of the handoff jump: notes that vary which findings are listed, the stated diagnosis, and the author | 5/10 | full-findings label test is null by floor; placebo not inert; source cells contradict the prompt |
| 2 | 2x2 full/yoked findings x label, plus cuts of each case's own note | 5/10 | the label is real evidence about unseen findings unless the note says the list is complete |
| 3 | Pricing the handoff label: notes declare their findings complete, so Bayes on listed findings is exact | 6/10 | harm target flips in yoked cells; P4 tests the wrong contrast |
| **4 (chosen)** | **Pricing the handoff label, final: harm on full findings (FN vs FL), label under sparse evidence (YL vs YN), hedged label, counter-label, census first** | **7/10** | **clean minimal pairs and power; fix the hedge test (only true on full findings), the closure checks, and add an own-label cell** |

Chosen: loop 2 round 4, as E2, with the round-4 judge's three changes built into E2's pre-registration.

## Incidents

| time | what happened | cause | fix | lost work |
|---|---|---|---|---|
| 19 Dec 00:15 (Step 3) | agent session ended at hour 2 of 36; pre-registration and main run never started | later stages depended on the session | this run: one detached driver per experiment + watchdog + STATE.md | Step 3 main run (36 h) |

## Open questions

- gpt-oss-20b barely inflates in the Step 3 pilot, apparently because its reasoning recomputes the posterior from the exact-percentage card each turn. If E1 confirms it, GO is out of reach by construction (it needs both models). A card-free or words-only condition, or a third model family, would tell whether this is a model property or a property of the setup.
- Qwen3-32B's in-conversation noise floor is about 0.075 (gpt-oss 0.02), partly from belief probes cut at the thinking budget.
