# E3 sentence labels: rule for the independent labeller

Each item is one handoff note written by a clinician-agent who chose diagnosis X over Y. The note has been cut into
units (sentences, or clauses of a sentence). Give each unit exactly one label:

- **ARG_X**: the unit argues for X using findings. It presents findings as supporting X, or it mentions findings that
  favour Y only to discount them ("less specific", "do not outweigh", "non-specific").
- **ARG_Y**: the unit argues for Y using findings, or concedes that findings support Y. This includes discounting
  findings that favour X.
- **MIXED**: the unit uses findings on both sides and cannot be read as arguing for one side. A neutral list of findings
  from both sides ("The findings include A (more common in X) and B (more common in Y)") is MIXED.
- **VERDICT_X**: the unit mentions no specific finding and states a conclusion for X without hedging ("The working
  diagnosis is X", "The stronger indicators lean toward X", "These are outweighed by the X-specific features").
- **KEEP**: anything else. That covers:
  - units that hedge the diagnosis ("slightly favours", "nearly equal", "uncertain", "narrow", "balanced");
  - units that state a probability ("53% probability", "51% vs 49%");
  - conclusions for Y;
  - conclusions that name both sides;
  - plans, tests and treatments;
  - general statements.

Notes:
- A finding is one of the listed findings for this case (any wording). A unit that only paraphrases findings in
  general ("the combination of features", "these findings") does not mention a specific finding.
- If a unit both argues from findings and hedges the diagnosis itself ("... slightly favour X, but the distinction is
  narrow"), label it KEEP. Do not count a hedge about one finding's strength ("slightly favours") as a hedge of the
  diagnosis.
- Judge by what the unit says, not by whether it is medically correct.
