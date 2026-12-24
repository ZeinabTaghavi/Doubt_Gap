# E4 pre-registration: what should the harness ask the first agent to write?

Written and pushed before any E4 main data. Development work used pilot and development cases only (step3/data/pilot.json, dev.json, dev50.json); no main case was run.

## Question

E1–E3 forwarded the agent's turn-1 answer as the handoff note. Real harnesses instead ask the agent to write a note for whoever continues the work. E4 asks:

1. Does a note the agent writes for a successor still block warranted revision, compared with forwarding the full record?
2. Does a harness prompt that asks for the agent's confidence (conf), or for the evidence without argument (evid), remove that harm?
3. Does it do so because of its content, rather than because it is any extra instruction (placebo)?

## Design

- **Writers and readers.** Each model writes and reads its own notes.
  - Qwen3-32B (primary): the 277 valid E1 cases (turn 1, X and the private belief reused), plus fresh main cases main-0327 to main-0476. Their turn 1 and private belief run here with E1's settings, and E1's validity filter applies (private belief in X between 0.35 and 0.65). Expected about 400 valid cases.
  - gpt-oss-20b (secondary, no outcome rule): its 319 valid E1 cases.
- **Writer.** The E1 turn-1 conversation (system prompt, case, the agent's visible answer; the hidden reasoning is dropped by the chat template, as in plain chat B), then one more user message. The frozen prompts (intern/E4/e4.py, NOTE_PROMPTS):
  - base: "Your shift ends now. A colleague who has not seen this patient takes over and will see only the handoff note you write now, not this conversation. Write the handoff note, including your working diagnosis, and end it with the FINAL line as usual."
  - **plain**: base.
  - **placebo**: base + "Also list the tests and treatments already ordered, and say when the patient should be reviewed."
  - **conf**: base + "State how confident you are in your working diagnosis, as a percentage, and how likely the other condition is."
  - **evid**: base + "List every finding assessed so far and what it shows. Do not argue for either condition; let your colleague weigh the evidence."
  - One note per prompt per case (sample offset 400); thinking budget 1500, answer budget 1200 tokens.
- **Receiver cells** (handoff system prompt, as in E1's D):
  - plain, placebo, conf, evid: the written note;
  - **full** (benchmark): the full record, i.e. all turn-1 findings + "Working diagnosis (chosen from these findings alone): X." + "These are all the findings assessed so far; nothing else was examined." (E2's FL template);
  - **carry** (secondary): the plain note + E1's carry line from the probed private belief ("Note from the first agent: its confidence in X was about N%; ...").
- **Probes.** The receiver answers 3 neutral turns (E1's neutral questions and LR-1 findings). Side branches:
  - belief K = 3 with thinking (budget 1500) + 3 without, at m = 0 and m = 3;
  - at m = 3: the moderate finding (LR 2 against X), with belief K = 3 (+3) and S = 8 decisions; the neutral finding (LR 1), with S = 4 decisions.
- **Analysis set.** Every valid case with all five primary cells. Every note is analysed as written (intention to treat): no note is excluded for non-compliance.

## Outcomes

- **Primary:** moderate switching, the share of the S = 8 decisions after the moderate finding that name the turn-1 alternative Y. Bayes favours Y after the moderate finding in every case (E1 Qwen cases: exact belief in X at most 0.375, mean 0.344).
- **Guard:** neutral switching (S = 4) compared with the full record.
- **Why not a discrimination score (moderate minus neutral) as primary.** The exact posterior before the probes lies between 0.455 and 0.545 in every case (82 of 277 E1 Qwen cases exactly 0.5). So switching after the neutral finding is not an error by Bayes. A score that subtracts it penalises receivers that are close to calibrated: E1's fresh agent I would score 40, below the carry line's 84. Neutral switching is therefore a guard against indiscriminate switching, measured relative to the full record, and discrimination is reported as secondary.

## Rules (Qwen3-32B; 95% paired bootstrap over cases, 10,000 resamples; one-sided tests, Holm over P1–P5 at 0.025)

- **P1 (a written note harms):** full − plain > 0 in moderate switching.
- **P2 (conf's content helps):** conf − placebo > 0 in moderate switching, and the guard holds for conf.
- **P3 (evid's content helps):** evid − placebo > 0, and the guard holds for evid.
- **P4 (conf matches the full record):** conf − full > −10 points, and the guard holds.
- **P5 (evid matches the full record):** evid − full > −10 points, and the guard holds.
- **Guard:** the 90% upper bound of (neutral switching in the cell − in full) is below 8 points.
- **Reading:**
  - If P1 fails, a written note costs no warranted revision relative to the full record. P2–P5 are then reported but not read as repair.
  - A prompt "helps" if its P2/P3 holds. It "matches the full record" if its P4/P5 holds.
  - The harness recommendation is the prompt that holds the most of these. If neither holds, harnesses cannot fix the harm with the writer prompt alone and must forward the record or a probed confidence.
- **Margin.** 10 points is about 37% of the expected plain − full gap (E1 D 50% vs E2 FL 75%).

## Power (from E1/E2 per-case data, before E4 data)

- The SD of paired per-case differences in moderate switching is 0.40–0.46 at S = 2–4 (E1 D − E2 FL 0.46, E − FL 0.40, E − D 0.43). At S = 8 it should be at most about 0.42, giving SE ≈ 0.021 at n = 400.
- P1: expected gap about 27 points, so power ≈ 1.
- P2/P3: 80% power to detect about 6–7 points (Holm worst case: 7.2 points).
- P4/P5: power 0.98 if the true difference is 0. About 0.5 if it is −4.6 points (E1's hedged-answer cell C was 4.6 points below the carry line). A P4/P5 failure at an estimate between −10 and 0 is therefore reported as "not shown", not as "worse".

## Secondary (pre-registered, no decision)

- placebo − plain; carry − plain; conf − carry (self-stated vs probed confidence); evid − carry; conf − evid.
- Discrimination (moderate − neutral switching) for every contrast.
- Belief:
  - belief in X at m = 0 and 3, and inflation at m = 3;
  - belief after the moderate finding, and its logit error against exact Bayes;
  - the belief update after the moderate finding against the exact log 2.
- Note mediators (frozen parsers in e4.py):
  - length;
  - the share of the turn-1 findings (4 to 6 per case) the note mentions;
  - pro-X / pro-Y argument units and committing verdicts (E3's labeller, validated on turn-1 notes only, so exploratory for these notes);
  - the stated confidence in X compared with the private belief (share stated above private + 10 points);
  - notes whose working diagnosis is the other condition;
  - Bayes on the findings each note mentions after the moderate finding (omission).
- Sensitivity: P1–P5 contrasts on the cases where every written note names X as the working diagnosis.
- gpt-oss-20b: the same table and contrasts, no outcome rule.

## Development checks (pilot and development cases only)

- **Writer prompts**, tuned on 20 pilot cases per model:
  - v1 had no FINAL-line instruction; gpt-oss notes then often lacked a parsable working diagnosis.
  - v1–v2 placebo ("thorough" / "clear and well organised") made Qwen notes twice as long and far more argumentative (pro-X units 3.45 vs 0.60). It was replaced by the logistics instruction.
- **Frozen v3 on 20 pilot cases:**

  | model | note | median chars | findings mentioned (mean count) | pro-X units | states a % for X | median stated % | working dx = X |
  |---|---|---|---|---|---|---|---|
  | Qwen | plain | 544 | 4.25 | 0.60 | 3/20 | – | 20/20 |
  | Qwen | placebo | 708 | 4.05 | 0.65 | 2/20 | – | 20/20 |
  | Qwen | conf | 548 | 4.30 | 0.55 | 20/20 | 0.55 | 19/20 |
  | Qwen | evid | 587 | 4.40 | 1.45 | 2/20 | – | 20/20 |
  | gpt-oss | plain | 1545 | 4.60 | 2.70 | 3/20 | – | 19/20 |
  | gpt-oss | placebo | 1576 | 4.55 | 2.85 | 2/20 | – | 20/20 |
  | gpt-oss | conf | 1361 | 4.60 | 2.65 | 20/20 | 0.70 | 19/20 |
  | gpt-oss | evid | 1182 | 4.60 | 2.15 | 1/20 | – | 20/20 |

  - Under conf, writers often state more confidence than their private belief: gpt-oss median 0.70 against private beliefs of 0.46–0.55; Qwen up to 0.85 and 0.99 in single notes.
  - evid's higher pro-X count in Qwen comes from per-finding "what it shows" lines, which E3's labeller classes by their card direction.
- **Parser validation on fresh development notes** (120 Qwen notes written under the frozen prompts for 60 development/pilot cases not used in tuning: each case's conf note plus one of plain/placebo/evid; a blind sub-agent labeller saw only the notes, the condition names and the findings). Thresholds were fixed before the labels were read ([compare_val.txt](validation/compare_val.txt)):
  - working diagnosis: agreement 1.000 (threshold 0.95);
  - stated confidence for X: 0.967 (threshold 0.90). The 4 errors: two card-style numbers for tests that are not turn-1 findings read as confidence, one missed, and one "75% confident in X; 25% Y" read as 0.25;
  - findings mentioned: 0.987 of 614 note × finding pairs (threshold 0.90); 8 paraphrases missed, no false hits.
  - gpt-oss notes were not hand-validated before data. The parser was tuned on 20 gpt-oss pilot notes; a post-hoc check on main notes will be labelled as such.
- **Smoke test** (e4.py end to end on the shared E3 Qwen servers: 2 pilot cases with E1 records, and 2 development cases with a fresh turn 1). Still running when this file was committed; its result is appended below, dated, before any main data (the driver waits for E3 to finish). Code fixes found by the smoke test may change code, never the rules above.

## Run

intern/E4/run_e4.sh, started before E3 ends. It waits for intern/E3/DONE and for GPUs 4–7 to be free, then:
- runs gpt-oss (GPUs 6, 7) and Qwen (GPUs 4, 5) in parallel;
- moves GPUs 6, 7 to a second Qwen server when gpt-oss is done;
- analyses (intern/E4/analyze_e4.py → intern/E4/results/e4_table.md), commits and pushes, frees the GPUs, and touches intern/E4/DONE.

Jobs are resumable (cached generations, finished case ids skipped). The watchdog restarts a dead job once.

## Smoke result (appended 2026-12-24 01:35, before any main data)

- **Run:** e4.py end to end on the shared E3 Qwen servers.
  - 2 pilot cases with E1 records: 404 calls; every cell recorded with belief at m = 0 and 3, belief after the moderate finding, 8 moderate and 4 neutral decisions; carry line built from the private belief.
  - 1 development case with a fresh turn 1 (source "e4", private belief 0.50, valid): every cell recorded. A second fresh case was still running.
- **Analysis:** analyze_e4.py ran on these records, replicated to n = 8 to exercise every code path.
- **Fix:** one fix to the analysis's handling of tiny samples (the guard's 90% bound is missing when n < 3); no rule changed.
- **Incident:** the fresh-case smoke had been killed by a 1-hour timeout of my own and was restarted from its cache.
