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

## Open questions
- Is the near-absence of inflation in gpt-oss a model property or an artefact of the exact-percentage card, which
  lets a reasoning model recompute the answer from scratch every turn?
- Is the rise a choice-supportive commitment effect (it exists in plain chat B) that harness boundaries amplify?
- Does the effect generalise beyond diagnosis, beyond 5 turns, to other compaction prompts, other model families?
- Does the stated belief (probe) match behaviour (switching)? In Qwen, moderate switching tracks inflation.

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
