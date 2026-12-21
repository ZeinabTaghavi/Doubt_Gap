# Doubt Gap: intern report

Code and results: https://github.com/ZeinabTaghavi/Doubt_Gap/tree/main/intern

## For Zeinab

- Current: **E1, the Step 3 main run** (Qwen3-32B and gpt-oss-20b, all conditions A–I, 200 valid main cases each). Stage: main runs in progress, started 21 Dec 2026 ~17:00 CET.
- Since the last update:
  - 21 Dec 16:41: first intern session. GPUs 4–7 were free. Started the model servers.
  - Pre-registered E1 ([intern/E1/PREREG.md](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/intern/E1/PREREG.md)): P1–P6 and the outcome rule copied word for word from the Step 3 prompt; committed and pushed before any main data.
  - The whole E1 chain (runs, GPU switch, analysis, table, push, freeing the GPUs) runs in one detached driver (intern/E1/run_e1.sh) with a watchdog, so it no longer depends on my session.
- Needs Zeinab: nothing right now.

## Main table

(E1 not finished yet. The table will have rows model × condition; columns n, belief in X at m = 0 / 1 / 3 / 5, inflation at m = 3, switching at the moderate / strong / neutral probes, Bayes-warranted switching, all with 95% bootstrap intervals; then the paired contrasts B − A, D − B, B − C, E − D, E vs F.)

## Results by experiment (newest first)

### E1: Step 3 main run (in progress)

- Design: intern/E1/PREREG.md. Expected runtime: gpt-oss-20b a few hours; Qwen3-32B about 12–15 hours (it gets GPUs 6,7 too once gpt-oss is done).
- Known before E1 (Step 3 pilot, exploratory, m = 3): Qwen3-32B inflation A 0.05, B 0.085, D 0.18, E 0.08; gpt-oss-20b 0.003–0.03 in every condition. Details: [step3/REPORT.md](https://github.com/ZeinabTaghavi/Doubt_Gap/blob/main/step3/REPORT.md).

## Idea loops

(none yet; the first runs after E1)

## Incidents

| time | what happened | cause | fix | lost work |
|---|---|---|---|---|
| 19 Dec 00:15 (Step 3) | agent session ended at hour 2 of 36; pre-registration and main run never started | later stages depended on the session | this run: one detached driver per experiment + watchdog + STATE.md | Step 3 main run (36 h) |

## Open questions

- gpt-oss-20b barely inflates in the Step 3 pilot, apparently because its reasoning recomputes the posterior from the exact-percentage card each turn. If E1 confirms it, GO is out of reach by construction (it needs both models). A card-free or words-only condition, or a third model family, would tell whether this is a model property or a property of the setup.
- Qwen3-32B's in-conversation noise floor is about 0.075 (gpt-oss 0.02), partly from belief probes cut at the thinking budget.
