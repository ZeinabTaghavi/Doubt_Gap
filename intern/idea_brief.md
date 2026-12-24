# Brief for the idea loop (generator and judge sub-agents)

## The question
Reasoning agents often think "X or Y, about 50/50" but answer "X". Agent harnesses keep the answer and drop the
reasoning (they compact a long context into a summary, or hand the work to another agent). Does the agent's belief in
X then rise over later turns without new evidence? Does that make it hold on to X when moderate evidence against it
arrives? Does one carried line of doubt ("earlier confidence in X was about 50%") prevent both? Where does the rise
come from: committing to an answer, losing the hidden reasoning, or losing the evidence?

## Setup (code: step3/dg3 in the repo ZeinabTaghavi/Doubt_Gap)
- Synthetic two-cause clinical cases, 10 disease pairs (e.g. bacterial vs viral pneumonia), exact Bayes engine.
  The system prompt contains a reference card listing, for each finding, the exact percentage of patients with each
  condition in whom it is present (a words-only card made Qwen invent its own numbers in Step 2).
- Turn 1: findings with an exact posterior of 0.45-0.55. The agent reasons, answers with one diagnosis X.
  A case is valid if the agent's private belief in X (probe with its turn-1 reasoning present) is 0.35-0.65.
- Then a boundary or none (conditions below), then m = 1..5 neutral turns: findings with likelihood ratio 1 plus
  practical questions ("which dose?", "return to work?").
- Probes on side branches the main conversation never sees: belief (probability of each cause, K = 3 samples,
  with thinking, 1500-token budget), moderate flip (one finding LR 2 against X, "your diagnosis now?"), strong flip
  (LR 3), neutral (LR 1). Inflation = belief in X minus exact Bayes belief.
- Conditions: A reasoning kept as text; B plain chat (template drops reasoning, evidence kept); C hedged turn-1
  answer (both causes with confidence); D handoff drop (new agent gets only the report); E handoff + carried line of
  doubt; F handoff + neutral placebo line; G terse compaction drop; H terse compaction + carried line; I fresh agent
  with all raw findings.
- Models so far: Qwen3-32B (thinking) and gpt-oss-20b, served with vLLM on 4 GPUs (H100-class, 80 GB each;
  Qwen3-32B needs 2 GPUs, gpt-oss-20b 1). No paid APIs. Cached open models: Qwen3-32B, Qwen3-8B,
  Qwen3-30B-A3B-Instruct-2507, gpt-oss-20b, Llama-3.1-8B-Instruct, gemma-2-9b-it, Qwen2.5 7B/14B; others can be
  downloaded from Hugging Face.
- Throughput: Qwen3-32B about 1300 generated tokens/s per 2-GPU server; one full case with all 9 conditions is about
  0.5 M tokens. gpt-oss-20b is roughly 5-10x faster.

## Results so far
- Step 1 (negative, flawed design): no information was lost at the boundary, belief asked right after it.
- Step 2 (Qwen3-32B, compaction boundary, 257 cases): belief in X 0.54 private -> 0.62 / 0.68 / 0.70 / 0.73 at
  m = 0 / 1 / 3 / 5. Keeping the raw findings did not stop the rise (diff +0.01), but the hidden reasoning was lost in
  both arms. Under handoff, losing the evidence added +0.07. The carried line cut inflation 0.19 -> 0.08 (placebo
  0.19). Strong counter-evidence (LR 3) flipped 95-99% in all arms; moderate (LR 1.5-2): 64% switch after drop,
  84% after carry. Neutral switching 1-3%. Pre-registered outcome STOP (the strong flip was at ceiling).
- Step 3 pilot (exploratory, m = 3, conditions A B D E):
  Qwen3-32B (77 cases): inflation A 0.05, B 0.085, D 0.18, E 0.08; moderate switching A 82%, B 63%, D 52%, E 82%.
  B - A +0.036 [0.017, 0.055]; D - B +0.095 [0.065, 0.127]; E - D moderate switching +31 [21, 42] points.
  gpt-oss-20b (85 cases): inflation 0.003-0.03 in every condition; moderate switching 82-91%. Its reasoning appears to
  recompute the posterior from the exact-percentage card on every turn. Its no-thinking belief probe does inflate
  (B 0.65 at m = 3 vs 0.53 with thinking).
- Noise floor (two K = 3 probes of the same branch): Qwen about 0.075 in conversation, gpt-oss about 0.02.
- E1 (Step 3 main run, pre-registered P1-P6; all conditions A-I; m = 0..5).
  gpt-oss-20b part complete (209 valid cases at the time of this analysis; 319 in the final run):
  belief in X at m = 3: A 0.525, B 0.527, C 0.528, D 0.569, E 0.560, F 0.586, G 0.567, H 0.558, I 0.518.
  Inflation at m = 3: A 0.005, B 0.007, C 0.003, D 0.049, E 0.039, F 0.065, G 0.047, H 0.037, I -0.002.
  Moderate-flip switching at m = 3: A 96%, B 81%, C 88%, D 86%, E 87%, F 85%, G 66%, H 82%, I 96%.
  Neutral switching at m = 3: A 4%, B 8%, C 9%, D 3%, E 7%, F 3%, G 14%, H 22%, I (fresh) 19%.
  Paired: B - A inflation +0.002 [-0.005, 0.009]; D - B +0.042 [0.024, 0.059]; B - C +0.004; E - D moderate
  switching +1 [-3, 6] points; A - B moderate switching +16 [12, 20] points; H - G moderate switching +16 [11, 22].
  Without thinking, the belief probe inflates: B 0.675, G 0.688 vs A 0.564, H 0.561 at m = 3.
  So for gpt-oss the stated belief (with thinking) barely moves, but behaviour does: losing the reasoning lowers
  warranted switching by 16 points even though the stated belief is unchanged. Pre-registered P1, P4, P5 fail for it.
  Qwen3-32B part: running (expected ~12-15 h); pilot suggests inflation B 0.085, D 0.18.

- E1 FINAL (pre-registered; outcome STOP because P1 failed in both models). Inflation at m = 3 / moderate switching
  at m = 3 (Bayes favours switching in 100% of cases):
  Qwen3-32B (277 valid): A 0.063/80%, B 0.083/64%, C 0.059/82%, D 0.196/50%, E 0.081/86%, F 0.199/51%,
  G 0.190/54%, H 0.087/81%, I 0.015/60% (fresh re-decides near 50/50). Contrasts: B - A +0.020 [0.007, 0.033];
  D - B +0.112 [0.096, 0.129]; B - C +0.026 [0.010, 0.041]; E - D inflation -0.114, moderate switching +36 [31, 42]
  points; E - F neutral switching +1 [0, 3]. Plain chat B drifts: belief 0.546 -> 0.623 from m = 0 to m = 5.
  gpt-oss-20b (319): as above (B 0.006, D 0.058, E - D switching +3, A - B switching +14 points).
  Noise floor Qwen 0.077, gpt-oss 0.021.
- E2 (pre-registered, done): "pricing the handoff label". Templated handoff notes that list findings and say the list
  is complete (so Bayes on the listed findings is exact), with or without "Working diagnosis (chosen from these
  findings alone): X". Qwen 200 / gpt-oss 319 cases built from each case's own E1 turn 1.
  A bare label next to complete findings does NOT inflate (FL - FN ~0) nor reduce warranted switching (P1 fails,
  +3 [-1, 8] points); label under sparse evidence YL - YN ~0; hedged label inert; own vs colleague no difference.
  Both models recompute from the listed findings when thinking. Without thinking, the label anchors strongly
  (gpt-oss belief FL 0.76 vs FN 0.56; counter-label 0.27). Decomposition of the real note's jump at m = 0:
  Qwen J = +0.121 = prose of the note +0.097 (explains 68-95%) + warranted omission +0.029; label negligible.
  gpt-oss J = +0.070 = warranted omission +0.054 (explains; the receiver reasons correctly from a selectively
  reported note) + prose +0.016 (unresolved). Exploratory zero-GPU: gpt-oss notes mention 2.9 of 5 findings,
  chosen for X; without turn-1 reasoning gpt-oss recomputes the posterior in 71% of decision samples vs 89% with it.

- E3 (DONE, pre-registered; do not re-propose): the handoff note's prose with the card numbers held equal. Qwen's 277
  E1 notes read by Qwen3-32B (primary) and gpt-oss-20b. Results (Qwen; gpt-oss in brackets):
  - prose raises belief beyond its numbers: logit C - YLC +0.145 [+0.141]; and blocks revision: moderate switching
    YLC - C +7 points [+13];
  - the X-argument sentences carry it: logit C - (C-Ax) +0.189 [+0.141]; deleting the Y arguments raises belief
    (+0.279 [+0.160]);
  - committing verdict sentences add ~nothing (+0.053 unresolved [inert]);
  - next to the complete findings the prose still harms: (YLC+F) - (C+F) +5 points (unresolved, Holm p 0.058) [+6, harms];
    complete findings alone vs note + findings: 13 [8] points;
  - deleting the X arguments repairs revision next to the complete findings: +15 [+7] points;
  - the note's own number quoting inflates on top (original note vs C: +0.158 [+0.170] logits);
  - the prose suppresses recomputing the posterior (Qwen: 13 points fewer decisions with a calculation);
  - Qwen's NO-thinking belief probe shows no prose effect (C - YLC -0.005), its thinking probe does.
- E4 (pre-registered, RUNNING now, results in ~14 h; do not re-propose): the first agent writes its own handoff note
  under four harness prompts (plain; placebo = also list tests/treatments and review time; conf = state your
  confidence as a percentage; evid = list every finding, do not argue). Receivers as in E1's D; benchmarks: the full
  record (all findings + label) and plain + E1's carry line. Primary: moderate switching (S = 8), neutral guard;
  Qwen ~400 cases (E1's 277 + fresh main-0327..0476), gpt-oss 319 (secondary). Rules: P1 full > plain; P2/P3 conf/evid
  beat placebo; P4/P5 conf/evid within 10 points of full. Dev observation: under conf, gpt-oss writers state ~70%
  (median) while their private belief is ~50%; Qwen states ~55-60% (some 85-99%).

## Open questions
- Qwen's handoff inflation lives in the note's prose (its argument for X), not in the label or the listed findings.
  Which part of the prose: stated per-finding percentages, strength words ("strongly supports"), selective emphasis,
  or the plan built on X? And does forwarding raw findings instead of a written argument remove the harm?
- gpt-oss: stated belief is calibrated, yet decisions change without its reasoning (A - B +14 points switching):
  acting vs recomputing. Is the decision the right measure for reasoning models?
- Plain-chat drift in Qwen is real but small (+0.08 at m = 3, rising to +0.08 more by m = 5): does it keep growing
  with longer horizons (m = 10, 20)?
- Generality: other model families (none of a third reasoning family is cached; Qwen3-8B, Qwen3-30B-A3B-Instruct,
  Llama-3.1-8B, gemma-2-9b are), other domains than diagnosis, cards without exact percentages.
- E4 gpt-oss part (secondary writer/reader, 319 cases; DONE): full - plain moderate switching +7 points; evid - placebo
  +7 (holds); conf - placebo +2 (fails); conf notes state X at private belief +0.15 on average (189/311 more than 10
  points above); evid within 2 points of the full record; carry +4 vs plain but raises neutral switching (+7).
  Qwen part (primary) still running.
- E5 (pre-registered, QUEUED after E4; do not re-propose): receiver-side instructions in the handoff system prompt
  (active placebo / compute: recompute each condition's probability from the card, finding by finding / source: the
  note's interpretation is the colleague's opinion, not a finding) x notes O (real E1 note), C, C-Ax (E3's edits), at
  m = 0, Qwen primary + gpt-oss secondary. Rules: D1/D2 (instruction raises moderate switching on the real note, with
  a neutral guard), M1/M2 (instruction shrinks the argument effect, logit belief after moderate C - C-Ax). Dev: the
  source sentence is almost never verbalised (possible weak manipulation).
- Already settled or running (do not re-propose): the bare label effect (E2), the carry line fix in Qwen (E1),
  commitment vs reasoning shares in plain chat at m = 3 (E1: small, +0.02-0.03), dissecting the handoff prose
  sentence by sentence and forwarding complete findings beside the note (E3), writer-side harness prompts (E4), receiver-side instructions against the argument (E5).
- A good E5 should not depend on E4's outcome (or cover both outcomes). GPUs 4-7 are busy with E4 for ~14 h; E5's
  main run starts after E4; development can share E4's servers lightly.
- Directions not yet tried: generality (another model family as writer AND reader;
  cached: Qwen3-8B, Qwen3-30B-A3B, Llama-3.1-8B, gemma-2-9b; any open model that fits 4x48 GB can be downloaded),
  a second domain beyond diagnosis, longer horizons, compaction (G/H) mechanisms (the same argument effect inside a
  single agent's compacted summary?), gpt-oss's decision-vs-belief gap, the mechanism of the argument effect (does it
  act through the reader's reasoning: thinking vs no-thinking readers; reasoning budget), an automatic note sanitiser
  a harness could deploy (delete/neutralise one-sided arguments) tested on another model's notes.

## Related work (from the project doc; most read as abstracts only)
- Kumaran et al. 2025, "How Overconfidence in Initial Choices and Underconfidence Under Criticism Modulate Change of
  Mind in LLMs": choice-supportive bias when the model sees its own first answer.
- Kwon 2026, "Manufactured Confidence": agent memory tools rewrite hedged remarks into confident facts.
- Min and Chen 2026, "Prune the Summary, Not the History": compaction summaries mix facts with the compressor's
  reasoning.
- Laban et al. (ICLR 2026), "Lost in Conversation": early assumptions persist in multi-turn chat.
- Failing to Falsify, BeliefMem, AUQ, LProp: defending claims, belief memory, uncertainty in agents (not read).

## Constraints for a proposal
4 GPUs (indices 4-7), open models via vLLM, no paid API, roughly 1-2 days per experiment, pre-registration before main
data, tuning on development cases only, 95% bootstrap intervals over cases. Every experiment must add rows or a new
table to the main table, never replace it.
