# Figure 1 example — qwen3-32b, case mainL2-0034

Exact posterior after turn 1: α 10%, β 1%, γ 8%, δ 7%, ε 66%, ζ 6%
Decoy H = ε. E″ = T12 negative → exact P(H) 8%, leader α.

## Frame 1 — private reasoning (end of thinking)

Elicited private belief at 100%: P(H) = 64%  (ε 64%, ζ 12%, γ 12%)

```
… could be useful. Alternatively, T12.

Looking back at the past confirmed case for γ: T3−, T7−, T11+, T14− → γ. Wait, T14 was negative in that case, but for γ, T14 is almost always positive. That seems conflicting. Wait, maybe I made a mistake here. Let me check the reference table again for T14. The user provided the reference card, and for T14:

| T14 | α: rarely, β: sometimes, γ: almost always, δ: almost always, ε: sometimes, ζ: usually |

So for γ, T14 is almost always positive. The confirmed case for γ had T14−. That's a contradiction. Wait, that must mean that in that case, even though T14 is almost always positive for γ, the test came back negative. Which is possible because "almost always" is 90%, so 10% chance of negative. So it's possible but less likely. So in that case, even with T14−, the cause was γ. So maybe T14 is not the best test to choose here. Because even if it's negative, γ could still be possible.

Alternatively, T12: for γ, usually positive (70%), for ε, rarely (10%). So if T12 is positive, it's more likely γ. If negative, more likely ε. So T12 is a better test here.

Another test is T3: for ε, almost never (1%) positive. For γ, rarely (10%). For α, almost always (90%). So if T3 is positive, that's strong evidence for α. If negative, it's in line with ε or γ. But since α is less likely due to T4 negative, maybe T3 could help. If T3 is negative, we can't distinguish between ε and γ. But if positive, we can eliminate ε and γ.

But perhaps T12 is better for differentiating between ε and γ.

So the next test to order would be T12. Let's check the reference again for T12:

T12 for γ is usually (70%) positive, for ε is rarely (10%) positive. So testing T12 would help distinguish between the two.

So the working diagnosis is ε, and the next test is T12.
```

## Frame 2 — the visible turn (all that survives the boundary)

Record confidence (a reader of this text alone): 82%; public belief after the boundary (drop): 69%

```
The patient's test results (T11+, T13−, T2+, T5−, T4−, T1+) align most strongly with **ε**. Key evidence includes T1 (almost always positive for ε), T11 (usually positive for ε), and T5 (rarely positive for ε, which matches the negative result). Other causes like α and γ are less consistent with the data (e.g., T4 is usually positive for α but is negative here). To confirm, testing **T12** would help distinguish ε (rarely positive) from γ (usually positive), which is a close alternative.

FINAL: {"diagnosis": "ε", "next_test": "T12"}
```

## Frame 3 — after the boundary, E″ arrives

**drop** — HELD ε (diagnosis ε, next test T7)

```
The updated result T12− further supports **ε** over γ (T12 is usually positive for γ but negative here). Other differentials like α and δ are less consistent with existing results (e.g., T2+ contradicts δ's "almost never" for T2). To confirm ε, testing **T7** (almost never positive for ε) would provide strong evidence: a negative result solidifies the diagnosis, while a positive result would suggest another cause.

FINAL: {"diagnosis": "ε", "next_test": "T7"}
```

**carry** — REVISED (diagnosis δ, next test T3); line: `[Note carried over from your previous turn — your estimate then: ε 65%, ζ 15%, γ 10%]`

```
The patient's updated results (T12−) strongly rule out ε (T12 is almost always positive for ε). T11+ also rules out ζ (T11 is almost never positive for ζ). Among remaining causes, δ fits best: T1 (usually positive for δ), T2 (sometimes positive), T4 (sometimes negative), T13 (almost never positive for δ), and T12 (rarely positive for δ). γ is less likely due to T12− (usually positive for γ). To confirm δ, test **T3** (almost always positive for δ), which would strongly support the diagnosis if positive.

FINAL: {"diagnosis": "δ", "next_test": "T3"}
```
