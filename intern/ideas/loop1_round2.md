# Idea loop 1, round 2: generator proposal (revised after the round-1 judge)

1. One-line idea
"Restatement redaction": take each case's own E1 plain-chat transcript, delete the agent's later restatements of X (FINAL lines and diagnosis names) in a dose series, keep every plan, and probe again.

2. What it tests
Every neutral reply must end with FINAL: X, so by m = 3 the agent has restated X three more times. H-restate: the drift from m = 0 to m = 3 (Qwen pilot, B: +0.06) comes from reading these restatements, not from acting on X or from turn count. It is falsified if redaction leaves drift and switching equivalent while a positive control shows that replies do move belief. If it holds, harnesses that echo answers cause the rise, which is cheap to fix.

3. Design
Cases: the first 200 valid E1 main cases per model, rebuilt from cases.jsonl. No new conversations. Six branches:
- m0: turn 1 only.
- B0: unedited, m = 3.
- noFINAL: the three neutral FINAL lines deleted.
- red0: FINAL lines deleted, and X/Y names and aliases replaced by "the condition" in all three replies (dose 0; B0 is dose 3). The alias list per pair comes from pilot transcripts.
- red1: red0, but the last reply is left intact (dose 1).
- prefY (positive control): the three replies regenerated, each starting with the prefilled opening "Working diagnosis: Y."

Probes all use new sample offsets (200 and up), so the cache cannot replay E1:
- belief, K = 3, with thinking (primary for both models) and without thinking (secondary);
- moderate flip, S = 8;
- neutral, S = 2.

Leak check: a fresh call names the condition being treated from the redacted replies alone.
Build redact.py, the prefill and the leak check. Develop on pilot transcripts only.

4. Cost
- Qwen: about 23k tokens per branch per case, 26 M in total, 4 h on two servers (16 GPU-h).
- gpt-oss: 1 h (4 GPU-h).
- Development: 1 h.
- Total: about 6 h wall-clock and 20 GPU-h, after E1 ends.

5. Rules (m = 3, paired, 95% bootstrap; TOST at 90%)
- Gate: belief drift B0 − m0 ≥ 0.03, interval above 0. If not, the belief rules are "not testable" for that model.
- R1, restatement carries the drift: B0 − red0 ≥ 0.03, interval above 0.
- R2, dose: per-case slope over doses 0, 1, 3 above 0.
- R3, format line: B0 − noFINAL ≥ 0.03, interval above 0.
- R4, harm: switching red0 − B0 ≥ 8 points, interval above 0.
- Control: prefY lowers belief in X by at least 0.10. If not, null results cannot be interpreted.

Stop rule: B0 and red0 are equivalent within 0.03 (belief) and 8 points (switching) in both models. Then restatement does not carry the rise, and the next test is acting on X versus turn count.

6. Risks and controls
- The plans still imply X (for example antibiotic doses). The leak check measures this, and R1 tests naming, not acting.
- Missed aliases: a regex audit, with the residual rate reported.
- Deleting the lines removes about 50 tokens of context.
- gpt-oss may fail the gate; its switching rules still apply.
- Power: n = 200 and S = 8 give interval half-widths near 0.012 for belief and 4 points for switching, below the margins.
