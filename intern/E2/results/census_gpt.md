# E2 census of E1 handoff notes: intern/E1/runs/main_gpt

- valid E1 cases: 319
- turn-1 findings per case: mean 5.01; mentioned by the note: mean 2.91; none mentioned: 24 (8%); all mentioned: 63 (20%)
- full Bayes for X: quartiles [0.5, 0.526, 0.545]
- yoked Bayes for X (mentioned findings only): mean 0.572, quartiles [0.474, 0.545, 0.73]
- after the moderate probe, Bayes still favours X: full findings 0; yoked findings 105 (33%), exact tie 16; yoked Bayes after probe <= 0.40: 171 (54%)
- hedged notes (a number or explicit equivocation; unvalidated regex): 189 (59%)

EXPLORATORY (E1 data, D condition):
- hedged notes (n=189): D inflation at m = 0 +0.059, at m = 3 +0.042; warranted by omission (yoked - full Bayes) +0.034
- bare notes (n=130): D inflation at m = 0 +0.115, at m = 3 +0.080; warranted by omission (yoked - full Bayes) +0.083
- all notes (n=319): D inflation at m = 0 +0.082, at m = 3 +0.058; warranted by omission (yoked - full Bayes) +0.054
