# Idea loop 5, round 4: judge (fresh sub-agent)

SCORE: 5/10

1. Main question. The deployment half (rule D: does a reader-side instruction restore warranted switching on the real notes?) moves the harness question forward and does not depend on E4. The mechanism half is what would lift it above a prompt test, but the instructions do not map onto the hypotheses, so the likely result is "both help" with no answer about the channel.

2. Novelty. Low to moderate: standard debiasing prompts; reader-side mirror of Min & Chen's pruning. New: E3's frozen edits with numbers held equal, plus the trace split. The judge reran the trace split (scratchpad decomp.py) on E3 data: it reproduces (X answers O / C / C−Ax 0.44 / 0.26 / 0.15, override ≤ 1%), but the regex parses only ~50% of traces.

3. Rigour.
- Good: M1/M2 use C vs C−Ax with numbers held equal; power for main effects (~0.10 logits) checks out; guards set.
- Main confound: instructions are not pure. Compute ("list every finding with the card's percentages and combine them") implicitly says only findings count (fixes H-source too); discount implicitly asks for a recalculation.
- A failed instruction may be a weak manipulation: no manipulation check, no active placebo.
- H-source as defined also produces biased calculations, so the trace split cannot separate the hypotheses.
- "Negative interaction means one channel" happens mechanically (Δ cannot fall much below 0); interaction MDE ~0.17 logits, about the whole effect.
- D's bar "above 0" too weak to recommend the instruction to harnesses.

4. Feasibility. Good: E3's edits.py and cells plus one system-prompt slot; 31k generations vs E3's 42.6k in ~8.5 h, so 13 h realistic.

Changes:
1. Distinguish hypotheses by where the error in a biased calculation comes from (pre-registered coding, run first on E3 traces at zero GPU): H-steer = misquoted card numbers / arithmetic errors in X's favour / Y-favouring findings left out; H-source = explicit weight given to the colleague's interpretation or strength words. Add manipulation checks (does the trace list all findings; does it mention the opinion).
2. Add a length-matched active placebo ("reason carefully before answering"); make compute a pure procedure; drop or power the interaction reading.
3. Turn D into a harness benchmark: real note + best instruction within 10 points of C−Ax (no instruction) and of the full record; neutral guard by the CI upper end; add one m = 3 cell (E3 found harm beside the complete findings at m = 3).
