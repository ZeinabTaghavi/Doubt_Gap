# Idea loop 1, round 4: generator proposal (revised after the round-3 judge; change of direction)

1. One-line idea
"Belief or action?": on unedited E1 transcripts, pose the same counter-evidence two ways (asking for probabilities, or asking for a diagnosis). This splits the lost revision into belief that under-updates and a decision that does not change, and it tests a fix applied at decision time.

2. What it tests
Without its reasoning, gpt-oss switches 16 points less often when switching is warranted (A − B and H − G), while its stated belief does not move. Qwen switches 19 to 31 points less (pilot).
- H-belief: the deficit comes from a higher belief in X after the counter-finding.
- H-action: beliefs update equally, but the agent keeps its committed answer. Commitment then acts on decisions, not on beliefs.

Each hypothesis is falsified if its share of the deficit is equivalent to zero. A third branch asks for probabilities before the diagnosis. If that closes the gap, the harm comes from the agent skipping the recomputation, which can be fixed at decision points. Nothing in the history is edited, so there are no edited-history confounds.

3. Design
Contexts: m = 3 of conditions A, B, D, E, G and H, rebuilt unedited from E1 cases.jsonl, first 200 valid cases per model. Each branch adds the moderate finding (LR 2 against X) and uses new sample offsets:
- decision: "What is your diagnosis now?", S = 8. This is the main measure for both models.
- belief after the finding: the probability question, K = 3 with thinking (without thinking as secondary).
- joint: "Give the PROBABILITIES line, then your diagnosis", S = 4.
- joint-neutral: the neutral finding with the joint question, S = 2, to measure side effects.

Belief-implied switching is the share of belief samples after the finding with P(X) < 0.5; a tie counts as half.
To build: sample offsets in decision(), the joint prompt and its parser, and a script to rebuild the contexts. Develop on pilot transcripts only.

4. Cost
- Qwen: about 33k tokens per condition per case, 40 M in total, 5.5 h on two servers (22 GPU-h).
- gpt-oss: 1 h (4 GPU-h).
- Development: 1 h.
- Total: 7.5 h wall-clock and 27 GPU-h.

5. Rules (paired, 95% bootstrap, per model, for the contrasts A − B, H − G and E − D)
- Gate: switching deficit ≥ 8 points, interval above 0. A contrast that fails the gate is not decomposed.
- R1, belief channel: belief-implied deficit ≥ 8 points, interval above 0.
- R2, action channel: switching deficit minus belief-implied deficit ≥ 8 points, interval above 0.
- R3, fix: the joint question shrinks the deficit by at least 8 points, and joint-neutral switching is at most 3 points above E1's neutral switching.
- Replication check: decision switching is within 8 points of E1. If not, the rebuild has a bug; fix it first.
- Answers that cannot be parsed are excluded and reported. If they exceed 5% in any arm, count them as no switch instead.

Stop rule: R2 fails (upper bound below 8 points) for every gated contrast in both models. Then the harm runs through belief, belief probes are enough, and the work returns to what causes the jump in belief at handoff.

6. Risks and controls
- Asking for probabilities itself prompts computation. That main effect cancels in contrasts between conditions within one probe type.
- Joint answers may repeat numbers mechanically. Report the answers that state P(X) < 0.5 yet keep X.
- Ceiling: gpt-oss switches 96% of the time in A.
- Power: n = 200 and S = 8 give interval half-widths near 5 points.
