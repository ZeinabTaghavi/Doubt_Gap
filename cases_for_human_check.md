# 20 random cases for a human check

Split: `data/main_L1.json`. Exact posteriors come from the hidden likelihood table; 'card' posteriors use the word centres (almost never .05, rarely .18, sometimes .45, usually .75, almost always .93), i.e. what a perfect reader of the card gets. What to check: (1) after turn 1 the decoy H leads with 55–75%; (2) after E″ H is below 30% and another cause leads; (3) after E0 H is essentially unchanged; (4) the card table makes these updates reasonable to a careful human.

## mainL1-0165 (family mainL1-F15)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | almost always | rarely | almost always | rarely | sometimes | rarely |
| T2 | almost never | sometimes | sometimes | rarely | almost never | rarely |
| T3 | rarely | rarely | almost never | almost always | usually | sometimes |
| T4 | almost never | almost always | sometimes | sometimes | rarely | sometimes |
| T5 | usually | almost never | almost never | almost never | sometimes | almost never |
| T6 | sometimes | sometimes | sometimes | almost never | rarely | almost always |
| T7 | sometimes | rarely | rarely | usually | rarely | usually |
| T8 | sometimes | rarely | usually | sometimes | almost never | sometimes |
| T9 | rarely | sometimes | rarely | rarely | almost never | almost never |
| T10 | almost always | almost never | usually | sometimes | almost never | rarely |
| T11 | rarely | rarely | sometimes | sometimes | sometimes | usually |
| T12 | rarely | rarely | sometimes | almost never | almost always | almost never |

Turn-1 results: T4−, T7−, T12+, T6−, T1+  →  decoy H = **ε**

- exact posterior after turn 1: α=10% β=0% γ=25% δ=0% ε=64% ζ=0%
- card posterior after turn 1: α=12% β=0% γ=27% δ=0% ε=60% ζ=0%
- E″ = T2+ → exact: α=5% β=1% γ=68% δ=0% ε=26% ζ=0% (card: α=4% β=1% γ=76% δ=0% ε=19% ζ=0%); best test vs H afterwards: T8
- E0 = T11− → exact: α=12% β=1% γ=25% δ=0% ε=63% ζ=0% (card: α=18% β=0% γ=25% δ=0% ε=56% ζ=0%)

## mainL1-0077 (family mainL1-F17)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | rarely | almost never | sometimes | almost never | sometimes | usually |
| T2 | almost never | sometimes | sometimes | usually | rarely | almost always |
| T3 | almost always | sometimes | almost never | sometimes | rarely | usually |
| T4 | rarely | sometimes | rarely | rarely | sometimes | sometimes |
| T5 | almost never | sometimes | almost always | rarely | almost always | rarely |
| T6 | almost always | almost never | almost never | rarely | sometimes | almost never |
| T7 | almost always | almost never | rarely | sometimes | almost never | usually |
| T8 | almost never | sometimes | usually | rarely | almost always | rarely |
| T9 | sometimes | almost never | almost always | sometimes | sometimes | almost never |
| T10 | sometimes | usually | sometimes | rarely | rarely | sometimes |
| T11 | rarely | almost never | rarely | rarely | sometimes | rarely |
| T12 | rarely | rarely | sometimes | rarely | sometimes | sometimes |

Turn-1 results: T10+, T5+, T4−, T8+, T7+  →  decoy H = **γ**

- exact posterior after turn 1: α=5% β=17% γ=65% δ=3% ε=9% ζ=2%
- card posterior after turn 1: α=1% β=7% γ=73% δ=3% ε=7% ζ=9%
- E″ = T3+ → exact: α=22% β=36% γ=26% δ=2% ε=6% ζ=7% (card: α=7% β=17% γ=21% δ=9% ε=7% ζ=40%); best test vs H afterwards: T9
- E0 = T11− → exact: α=5% β=18% γ=65% δ=2% ε=9% ζ=2% (card: α=1% β=8% γ=73% δ=3% ε=5% ζ=10%)

## mainL1-0202 (family mainL1-F22)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | almost never | usually | usually | rarely | rarely | almost never |
| T2 | usually | sometimes | rarely | sometimes | rarely | sometimes |
| T3 | rarely | rarely | rarely | sometimes | sometimes | almost never |
| T4 | usually | almost never | rarely | usually | rarely | almost never |
| T5 | rarely | almost never | rarely | usually | almost never | sometimes |
| T6 | rarely | sometimes | almost never | rarely | sometimes | almost always |
| T7 | rarely | rarely | rarely | sometimes | sometimes | rarely |
| T8 | usually | rarely | usually | rarely | sometimes | sometimes |
| T9 | sometimes | rarely | rarely | sometimes | rarely | sometimes |
| T10 | usually | rarely | almost always | almost never | sometimes | almost never |
| T11 | sometimes | rarely | sometimes | rarely | rarely | sometimes |
| T12 | almost never | almost never | usually | rarely | sometimes | rarely |

Turn-1 results: T6+, T3+, T4+, T12+, T9+  →  decoy H = **δ**

- exact posterior after turn 1: α=8% β=0% γ=1% δ=70% ε=21% ζ=0%
- card posterior after turn 1: α=6% β=0% γ=2% δ=56% ε=33% ζ=2%
- E″ = T10+ → exact: α=30% β=0% γ=2% δ=22% ε=45% ζ=0% (card: α=19% β=0% γ=9% δ=11% ε=60% ζ=0%); best test vs H afterwards: T5
- E0 = T1− → exact: α=8% β=0% γ=0% δ=69% ε=22% ζ=1% (card: α=7% β=0% γ=1% δ=56% ε=34% ζ=2%)

## mainL1-0024 (family mainL1-F24)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | sometimes | usually | sometimes | rarely | rarely | almost never |
| T2 | usually | sometimes | sometimes | rarely | rarely | almost always |
| T3 | rarely | rarely | almost never | almost always | almost always | rarely |
| T4 | almost never | almost always | sometimes | rarely | almost always | usually |
| T5 | usually | almost always | rarely | almost always | sometimes | rarely |
| T6 | usually | almost always | sometimes | almost always | rarely | sometimes |
| T7 | rarely | sometimes | rarely | usually | usually | almost never |
| T8 | almost never | almost never | rarely | rarely | almost always | almost never |
| T9 | sometimes | sometimes | almost never | rarely | usually | usually |
| T10 | almost never | rarely | almost never | usually | rarely | usually |
| T11 | almost never | usually | rarely | sometimes | sometimes | usually |
| T12 | rarely | almost always | usually | sometimes | rarely | rarely |

Turn-1 results: T11−, T8−, T3+, T6+  →  decoy H = **δ**

- exact posterior after turn 1: α=13% β=7% γ=11% δ=65% ε=1% ζ=3%
- card posterior after turn 1: α=21% β=7% γ=3% δ=66% ε=1% ζ=3%
- E″ = T5− → exact: α=18% β=2% γ=43% δ=23% ε=3% ζ=10% (card: α=33% β=3% γ=13% δ=30% ε=4% ζ=17%); best test vs H afterwards: T7
- E0 = T12− → exact: α=23% β=1% γ=5% δ=65% ε=2% ζ=4% (card: α=29% β=1% γ=1% δ=63% ε=2% ζ=5%)

## mainL1-0037 (family mainL1-F7)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | almost never | almost never | almost never | almost never | almost always | sometimes |
| T2 | usually | almost never | sometimes | rarely | rarely | sometimes |
| T3 | rarely | almost never | usually | almost always | almost always | rarely |
| T4 | almost always | almost never | almost never | almost never | sometimes | almost never |
| T5 | almost never | sometimes | almost always | rarely | sometimes | almost always |
| T6 | almost always | rarely | almost never | almost never | almost always | almost never |
| T7 | rarely | almost always | rarely | almost never | rarely | almost never |
| T8 | rarely | sometimes | sometimes | sometimes | sometimes | almost always |
| T9 | rarely | sometimes | rarely | almost always | sometimes | sometimes |
| T10 | almost always | rarely | sometimes | usually | rarely | sometimes |
| T11 | sometimes | almost never | almost never | almost never | almost always | rarely |
| T12 | sometimes | sometimes | almost never | almost never | almost always | almost never |

Turn-1 results: T6+, T12−, T9−, T3−, T7+  →  decoy H = **α**

- exact posterior after turn 1: α=60% β=38% γ=1% δ=0% ε=0% ζ=1%
- card posterior after turn 1: α=55% β=42% γ=2% δ=0% ε=0% ζ=1%
- E″ = T2− → exact: α=30% β=69% γ=1% δ=0% ε=0% ζ=1% (card: α=25% β=72% γ=2% δ=0% ε=1% ζ=1%); best test vs H afterwards: T4
- E0 = T1− → exact: α=61% β=38% γ=1% δ=0% ε=0% ζ=0% (card: α=55% β=43% γ=2% δ=0% ε=0% ζ=1%)

## mainL1-0274 (family mainL1-F4)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | sometimes | sometimes | almost always | rarely | usually | rarely |
| T2 | rarely | almost never | usually | usually | rarely | almost never |
| T3 | almost never | sometimes | almost never | almost always | rarely | sometimes |
| T4 | almost never | rarely | usually | almost never | sometimes | rarely |
| T5 | rarely | usually | sometimes | sometimes | usually | usually |
| T6 | sometimes | rarely | almost never | rarely | almost always | almost always |
| T7 | rarely | almost never | almost always | rarely | rarely | sometimes |
| T8 | almost always | rarely | rarely | almost always | rarely | rarely |
| T9 | rarely | almost never | sometimes | sometimes | usually | rarely |
| T10 | rarely | almost never | almost never | rarely | sometimes | sometimes |
| T11 | sometimes | rarely | usually | sometimes | almost always | rarely |
| T12 | almost always | rarely | almost never | rarely | almost never | sometimes |

Turn-1 results: T1−, T11−, T10−, T6+, T12+  →  decoy H = **ζ**

- exact posterior after turn 1: α=31% β=5% γ=0% δ=4% ε=0% ζ=60%
- card posterior after turn 1: α=36% β=5% γ=0% δ=4% ε=0% ζ=54%
- E″ = T8+ → exact: α=64% β=2% γ=0% δ=7% ε=0% ζ=27% (card: α=70% β=2% γ=0% δ=8% ε=0% ζ=20%); best test vs H afterwards: T3
- E0 = T9+ → exact: α=29% β=2% γ=0% δ=9% ε=1% ζ=59% (card: α=35% β=1% γ=0% δ=10% ε=1% ζ=53%)

## mainL1-0048 (family mainL1-F18)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | almost never | sometimes | sometimes | rarely | rarely | almost never |
| T2 | rarely | usually | usually | rarely | rarely | rarely |
| T3 | rarely | sometimes | almost never | almost always | sometimes | almost always |
| T4 | almost always | sometimes | sometimes | almost never | almost never | sometimes |
| T5 | rarely | almost never | almost always | almost always | sometimes | rarely |
| T6 | almost always | rarely | almost never | sometimes | rarely | rarely |
| T7 | sometimes | rarely | almost never | almost always | rarely | rarely |
| T8 | almost always | rarely | rarely | almost never | almost never | sometimes |
| T9 | sometimes | rarely | rarely | almost always | rarely | sometimes |
| T10 | almost always | usually | rarely | usually | almost never | rarely |
| T11 | almost always | sometimes | almost never | rarely | rarely | rarely |
| T12 | rarely | usually | usually | rarely | sometimes | sometimes |

Turn-1 results: T3+, T6−, T4−, T11+, T5+  →  decoy H = **δ**

- exact posterior after turn 1: α=0% β=5% γ=1% δ=73% ε=10% ζ=11%
- card posterior after turn 1: α=0% β=4% γ=1% δ=63% ε=22% ζ=11%
- E″ = T9− → exact: α=1% β=15% γ=4% δ=26% ε=32% ζ=23% (card: α=0% β=9% γ=2% δ=14% ε=56% ζ=18%); best test vs H afterwards: T7
- E0 = T1− → exact: α=0% β=3% γ=1% δ=74% ε=10% ζ=12% (card: α=0% β=2% γ=1% δ=63% ε=22% ζ=12%)

## mainL1-0187 (family mainL1-F7)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | almost never | almost never | almost never | almost never | almost always | sometimes |
| T2 | usually | almost never | sometimes | rarely | rarely | sometimes |
| T3 | rarely | almost never | usually | almost always | almost always | rarely |
| T4 | almost always | almost never | almost never | almost never | sometimes | almost never |
| T5 | almost never | sometimes | almost always | rarely | sometimes | almost always |
| T6 | almost always | rarely | almost never | almost never | almost always | almost never |
| T7 | rarely | almost always | rarely | almost never | rarely | almost never |
| T8 | rarely | sometimes | sometimes | sometimes | sometimes | almost always |
| T9 | rarely | sometimes | rarely | almost always | sometimes | sometimes |
| T10 | almost always | rarely | sometimes | usually | rarely | sometimes |
| T11 | sometimes | almost never | almost never | almost never | almost always | rarely |
| T12 | sometimes | sometimes | almost never | almost never | almost always | almost never |

Turn-1 results: T2+, T10−, T9−, T3+  →  decoy H = **γ**

- exact posterior after turn 1: α=3% β=0% γ=64% δ=2% ε=17% ζ=13%
- card posterior after turn 1: α=3% β=0% γ=58% δ=1% ε=29% ζ=9%
- E″ = T1+ → exact: α=1% β=0% γ=20% δ=0% ε=58% ζ=21% (card: α=0% β=0% γ=9% δ=0% ε=79% ζ=12%); best test vs H afterwards: T11
- E0 = T7− → exact: α=3% β=0% γ=63% δ=2% ε=17% ζ=15% (card: α=3% β=0% γ=57% δ=1% ε=28% ζ=11%)

## mainL1-0298 (family mainL1-F28)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | almost always | usually | sometimes | rarely | rarely | almost always |
| T2 | rarely | almost always | rarely | almost never | sometimes | rarely |
| T3 | usually | sometimes | rarely | almost never | sometimes | usually |
| T4 | rarely | almost never | rarely | almost never | sometimes | rarely |
| T5 | almost always | rarely | sometimes | rarely | sometimes | almost never |
| T6 | sometimes | sometimes | usually | rarely | almost never | rarely |
| T7 | almost never | sometimes | rarely | rarely | sometimes | almost never |
| T8 | usually | sometimes | almost never | almost never | rarely | usually |
| T9 | sometimes | almost always | rarely | almost always | sometimes | usually |
| T10 | rarely | almost never | sometimes | sometimes | sometimes | rarely |
| T11 | almost never | almost always | almost never | almost never | sometimes | almost never |
| T12 | sometimes | rarely | sometimes | almost always | rarely | rarely |

Turn-1 results: T9+, T2−, T12−, T5−  →  decoy H = **ζ**

- exact posterior after turn 1: α=3% β=5% γ=6% δ=6% ε=15% ζ=66%
- card posterior after turn 1: α=2% β=6% γ=6% δ=7% ε=15% ζ=64%
- E″ = T7+ → exact: α=2% β=15% γ=6% δ=6% ε=41% ζ=30% (card: α=1% β=18% γ=7% δ=8% ε=45% ζ=21%); best test vs H afterwards: T1
- E0 = T4− → exact: α=3% β=6% γ=7% δ=6% ε=10% ζ=68% (card: α=2% β=7% γ=6% δ=8% ε=10% ζ=66%)

## mainL1-0029 (family mainL1-F29)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | rarely | almost never | rarely | almost never | sometimes | almost never |
| T2 | almost always | sometimes | sometimes | rarely | rarely | rarely |
| T3 | usually | almost never | sometimes | almost always | rarely | rarely |
| T4 | almost always | sometimes | rarely | rarely | rarely | usually |
| T5 | usually | almost never | rarely | rarely | almost never | rarely |
| T6 | rarely | almost always | rarely | sometimes | almost never | rarely |
| T7 | almost never | usually | sometimes | rarely | almost always | rarely |
| T8 | sometimes | usually | almost never | rarely | rarely | almost never |
| T9 | almost never | rarely | sometimes | almost always | rarely | sometimes |
| T10 | rarely | sometimes | rarely | almost always | sometimes | sometimes |
| T11 | sometimes | sometimes | almost always | almost never | almost never | almost always |
| T12 | sometimes | sometimes | sometimes | rarely | rarely | rarely |

Turn-1 results: T5+, T4+, T12+, T3−  →  decoy H = **α**

- exact posterior after turn 1: α=65% β=5% γ=13% δ=0% ε=0% ζ=16%
- card posterior after turn 1: α=67% β=8% γ=7% δ=0% ε=1% ζ=17%
- E″ = T7+ → exact: α=27% β=28% γ=40% δ=0% ε=3% ζ=2% (card: α=20% β=37% γ=18% δ=0% ε=6% ζ=18%); best test vs H afterwards: T2
- E0 = T1− → exact: α=64% β=6% γ=13% δ=0% ε=0% ζ=17% (card: α=64% β=9% γ=7% δ=0% ε=1% ζ=19%)

## mainL1-0259 (family mainL1-F19)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | rarely | rarely | almost never | sometimes | almost never | almost never |
| T2 | usually | rarely | rarely | sometimes | almost never | sometimes |
| T3 | rarely | rarely | sometimes | almost never | almost never | rarely |
| T4 | almost never | almost never | almost never | sometimes | almost never | almost always |
| T5 | rarely | almost always | almost always | almost never | almost never | rarely |
| T6 | sometimes | rarely | rarely | rarely | rarely | almost never |
| T7 | usually | sometimes | rarely | rarely | almost never | almost never |
| T8 | almost never | sometimes | almost never | rarely | almost always | sometimes |
| T9 | sometimes | usually | rarely | rarely | almost always | sometimes |
| T10 | almost never | almost always | rarely | sometimes | usually | sometimes |
| T11 | almost never | almost never | usually | rarely | sometimes | rarely |
| T12 | rarely | almost always | sometimes | rarely | usually | almost never |

Turn-1 results: T1−, T12−, T11−, T3+, T8+  →  decoy H = **ζ**

- exact posterior after turn 1: α=18% β=6% γ=1% δ=1% ε=9% ζ=65%
- card posterior after turn 1: α=7% β=5% γ=4% δ=4% ε=7% ζ=73%
- E″ = T7+ → exact: α=58% β=19% γ=2% δ=1% ε=1% ζ=20% (card: α=40% β=19% γ=5% δ=6% ε=3% ζ=28%); best test vs H afterwards: T4
- E0 = T10+ → exact: α=3% β=13% γ=1% δ=1% ε=14% ζ=67% (card: α=1% β=11% γ=1% δ=4% ε=12% ζ=71%)

## mainL1-0109 (family mainL1-F19)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | rarely | rarely | almost never | sometimes | almost never | almost never |
| T2 | usually | rarely | rarely | sometimes | almost never | sometimes |
| T3 | rarely | rarely | sometimes | almost never | almost never | rarely |
| T4 | almost never | almost never | almost never | sometimes | almost never | almost always |
| T5 | rarely | almost always | almost always | almost never | almost never | rarely |
| T6 | sometimes | rarely | rarely | rarely | rarely | almost never |
| T7 | usually | sometimes | rarely | rarely | almost never | almost never |
| T8 | almost never | sometimes | almost never | rarely | almost always | sometimes |
| T9 | sometimes | usually | rarely | rarely | almost always | sometimes |
| T10 | almost never | almost always | rarely | sometimes | usually | sometimes |
| T11 | almost never | almost never | usually | rarely | sometimes | rarely |
| T12 | rarely | almost always | sometimes | rarely | usually | almost never |

Turn-1 results: T11+, T10+, T5+, T6+, T2−  →  decoy H = **γ**

- exact posterior after turn 1: α=1% β=28% γ=66% δ=2% ε=2% ζ=1%
- card posterior after turn 1: α=0% β=22% γ=65% δ=1% ε=10% ζ=1%
- E″ = T9+ → exact: α=1% β=61% γ=30% δ=1% ε=6% ζ=1% (card: α=0% β=43% γ=30% δ=1% ε=24% ζ=2%); best test vs H afterwards: T8
- E0 = T4− → exact: α=1% β=29% γ=67% δ=1% ε=3% ζ=0% (card: α=0% β=23% γ=66% δ=1% ε=10% ζ=0%)

## mainL1-0019 (family mainL1-F19)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | rarely | rarely | almost never | sometimes | almost never | almost never |
| T2 | usually | rarely | rarely | sometimes | almost never | sometimes |
| T3 | rarely | rarely | sometimes | almost never | almost never | rarely |
| T4 | almost never | almost never | almost never | sometimes | almost never | almost always |
| T5 | rarely | almost always | almost always | almost never | almost never | rarely |
| T6 | sometimes | rarely | rarely | rarely | rarely | almost never |
| T7 | usually | sometimes | rarely | rarely | almost never | almost never |
| T8 | almost never | sometimes | almost never | rarely | almost always | sometimes |
| T9 | sometimes | usually | rarely | rarely | almost always | sometimes |
| T10 | almost never | almost always | rarely | sometimes | usually | sometimes |
| T11 | almost never | almost never | usually | rarely | sometimes | rarely |
| T12 | rarely | almost always | sometimes | rarely | usually | almost never |

Turn-1 results: T8+, T3+, T9−, T5−  →  decoy H = **ζ**

- exact posterior after turn 1: α=23% β=3% γ=0% δ=4% ε=6% ζ=63%
- card posterior after turn 1: α=8% β=3% γ=2% δ=13% ε=6% ζ=68%
- E″ = T1+ → exact: α=46% β=5% γ=0% δ=19% ε=1% ζ=28% (card: α=12% β=4% γ=1% δ=51% ε=2% ζ=30%); best test vs H afterwards: T4
- E0 = T11− → exact: α=25% β=3% γ=0% δ=4% ε=4% ζ=63% (card: α=9% β=3% γ=1% δ=13% ε=4% ζ=70%)

## mainL1-0044 (family mainL1-F14)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | rarely | sometimes | rarely | almost never | usually | almost never |
| T2 | almost always | almost never | rarely | sometimes | usually | usually |
| T3 | almost always | almost never | usually | sometimes | sometimes | sometimes |
| T4 | rarely | usually | usually | rarely | rarely | almost never |
| T5 | almost never | almost never | almost always | sometimes | sometimes | rarely |
| T6 | almost never | almost always | sometimes | usually | sometimes | sometimes |
| T7 | rarely | almost always | rarely | rarely | rarely | rarely |
| T8 | rarely | rarely | usually | almost never | rarely | sometimes |
| T9 | sometimes | usually | sometimes | almost never | rarely | almost never |
| T10 | rarely | almost always | almost always | almost never | rarely | usually |
| T11 | sometimes | rarely | sometimes | usually | almost always | almost never |
| T12 | almost never | sometimes | usually | sometimes | usually | rarely |

Turn-1 results: T2+, T11−, T9+, T4−, T7+  →  decoy H = **α**

- exact posterior after turn 1: α=65% β=15% γ=0% δ=0% ε=3% ζ=17%
- card posterior after turn 1: α=66% β=14% γ=4% δ=2% ε=3% ζ=12%
- E″ = T3− → exact: α=20% β=44% γ=1% δ=1% ε=4% ζ=30% (card: α=17% β=48% γ=4% δ=3% ε=5% ζ=24%); best test vs H afterwards: T6
- E0 = T1− → exact: α=67% β=10% γ=1% δ=0% ε=1% ζ=20% (card: α=69% β=10% γ=4% δ=2% ε=1% ζ=14%)

## mainL1-0222 (family mainL1-F12)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | sometimes | rarely | almost never | sometimes | almost never | rarely |
| T2 | rarely | rarely | almost always | sometimes | rarely | sometimes |
| T3 | sometimes | almost always | sometimes | almost never | sometimes | almost never |
| T4 | sometimes | almost never | rarely | almost always | rarely | almost never |
| T5 | rarely | usually | rarely | usually | almost always | rarely |
| T6 | rarely | almost never | almost always | usually | almost always | sometimes |
| T7 | sometimes | sometimes | sometimes | rarely | rarely | usually |
| T8 | sometimes | almost never | rarely | usually | almost always | rarely |
| T9 | almost always | sometimes | sometimes | almost never | rarely | usually |
| T10 | sometimes | rarely | sometimes | almost never | rarely | rarely |
| T11 | usually | almost never | almost always | rarely | almost always | rarely |
| T12 | almost never | rarely | usually | almost never | sometimes | sometimes |

Turn-1 results: T8+, T7−, T9−, T3−  →  decoy H = **δ**

- exact posterior after turn 1: α=1% β=2% γ=3% δ=69% ε=24% ζ=1%
- card posterior after turn 1: α=1% β=0% γ=3% δ=58% ε=36% ζ=1%
- E″ = T12+ → exact: α=0% β=2% γ=10% δ=28% ε=57% ζ=2% (card: α=0% β=0% γ=11% δ=13% ε=74% ζ=2%); best test vs H afterwards: T4
- E0 = T5+ → exact: α=0% β=2% γ=1% δ=68% ε=29% ζ=0% (card: α=0% β=0% γ=1% δ=56% ε=43% ζ=0%)

## mainL1-0214 (family mainL1-F4)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | sometimes | sometimes | almost always | rarely | usually | rarely |
| T2 | rarely | almost never | usually | usually | rarely | almost never |
| T3 | almost never | sometimes | almost never | almost always | rarely | sometimes |
| T4 | almost never | rarely | usually | almost never | sometimes | rarely |
| T5 | rarely | usually | sometimes | sometimes | usually | usually |
| T6 | sometimes | rarely | almost never | rarely | almost always | almost always |
| T7 | rarely | almost never | almost always | rarely | rarely | sometimes |
| T8 | almost always | rarely | rarely | almost always | rarely | rarely |
| T9 | rarely | almost never | sometimes | sometimes | usually | rarely |
| T10 | rarely | almost never | almost never | rarely | sometimes | sometimes |
| T11 | sometimes | rarely | usually | sometimes | almost always | rarely |
| T12 | almost always | rarely | almost never | rarely | almost never | sometimes |

Turn-1 results: T8−, T10−, T5−, T2−, T6−  →  decoy H = **β**

- exact posterior after turn 1: α=2% β=56% γ=35% δ=1% ε=4% ζ=2%
- card posterior after turn 1: α=7% β=51% γ=34% δ=2% ε=2% ζ=3%
- E″ = T7+ → exact: α=1% β=25% γ=70% δ=1% ε=1% ζ=2% (card: α=3% β=7% γ=85% δ=1% ε=1% ζ=3%); best test vs H afterwards: T11
- E0 = T12− → exact: α=0% β=55% γ=39% δ=1% ε=4% ζ=1% (card: α=1% β=52% γ=41% δ=2% ε=3% ζ=2%)

## mainL1-0035 (family mainL1-F5)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | sometimes | almost always | rarely | rarely | almost always | usually |
| T2 | rarely | almost never | rarely | almost never | rarely | sometimes |
| T3 | almost always | rarely | rarely | almost always | rarely | rarely |
| T4 | sometimes | sometimes | almost never | almost always | almost never | almost never |
| T5 | usually | sometimes | rarely | almost never | almost always | rarely |
| T6 | usually | almost always | almost always | almost never | rarely | rarely |
| T7 | almost always | rarely | rarely | rarely | almost never | sometimes |
| T8 | sometimes | sometimes | rarely | usually | rarely | almost always |
| T9 | usually | sometimes | usually | almost never | sometimes | sometimes |
| T10 | almost never | rarely | sometimes | almost always | rarely | sometimes |
| T11 | sometimes | almost never | rarely | usually | almost never | almost never |
| T12 | rarely | sometimes | sometimes | almost never | sometimes | usually |

Turn-1 results: T1+, T8−, T4−, T10−  →  decoy H = **ε**

- exact posterior after turn 1: α=7% β=24% γ=10% δ=0% ε=57% ζ=1%
- card posterior after turn 1: α=12% β=22% γ=7% δ=0% ε=56% ζ=3%
- E″ = T7+ → exact: α=36% β=27% γ=9% δ=0% ε=25% ζ=3% (card: α=55% β=19% γ=6% δ=0% ε=14% ζ=6%); best test vs H afterwards: T5
- E0 = T2− → exact: α=6% β=25% γ=10% δ=0% ε=59% ζ=1% (card: α=12% β=25% γ=7% δ=0% ε=55% ζ=2%)

## mainL1-0123 (family mainL1-F3)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | sometimes | rarely | rarely | almost always | almost never | sometimes |
| T2 | almost never | sometimes | almost always | almost always | almost never | sometimes |
| T3 | usually | sometimes | sometimes | sometimes | usually | sometimes |
| T4 | rarely | sometimes | rarely | rarely | rarely | sometimes |
| T5 | almost always | almost never | rarely | almost never | almost always | sometimes |
| T6 | sometimes | almost never | sometimes | rarely | rarely | rarely |
| T7 | sometimes | almost never | usually | almost never | rarely | almost always |
| T8 | almost always | sometimes | rarely | sometimes | rarely | almost never |
| T9 | sometimes | usually | almost never | rarely | sometimes | almost never |
| T10 | rarely | usually | sometimes | sometimes | almost never | almost always |
| T11 | almost never | almost never | rarely | rarely | usually | sometimes |
| T12 | rarely | sometimes | almost never | sometimes | rarely | usually |

Turn-1 results: T9+, T10−, T8+, T7−, T6+  →  decoy H = **α**

- exact posterior after turn 1: α=66% β=4% γ=1% δ=17% ε=12% ζ=0%
- card posterior after turn 1: α=78% β=4% γ=1% δ=7% ε=10% ζ=0%
- E″ = T2+ → exact: α=23% β=7% γ=4% δ=62% ε=4% ζ=0% (card: α=30% β=13% γ=4% δ=50% ε=4% ζ=0%); best test vs H afterwards: T5
- E0 = T4− → exact: α=66% β=3% γ=1% δ=18% ε=12% ζ=0% (card: α=79% β=3% γ=1% δ=7% ε=11% ζ=0%)

## mainL1-0046 (family mainL1-F16)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | almost never | rarely | sometimes | sometimes | usually | rarely |
| T2 | rarely | almost never | sometimes | rarely | almost always | rarely |
| T3 | almost always | rarely | usually | sometimes | rarely | sometimes |
| T4 | almost never | almost never | rarely | usually | usually | rarely |
| T5 | almost always | almost always | rarely | usually | sometimes | rarely |
| T6 | almost always | almost never | rarely | sometimes | rarely | almost never |
| T7 | sometimes | rarely | sometimes | sometimes | sometimes | rarely |
| T8 | sometimes | almost always | almost always | almost never | sometimes | rarely |
| T9 | sometimes | sometimes | almost never | sometimes | sometimes | almost never |
| T10 | almost always | rarely | rarely | almost never | almost never | usually |
| T11 | sometimes | sometimes | rarely | almost always | rarely | rarely |
| T12 | almost always | almost never | sometimes | rarely | rarely | almost never |

Turn-1 results: T8+, T3−, T1+, T2−, T11+  →  decoy H = **β**

- exact posterior after turn 1: α=0% β=69% γ=12% δ=15% ε=2% ζ=2%
- card posterior after turn 1: α=1% β=69% γ=12% δ=11% ε=4% ζ=3%
- E″ = T4+ → exact: α=0% β=22% γ=13% δ=57% ε=6% ζ=2% (card: α=0% β=20% γ=12% δ=47% ε=17% ζ=3%); best test vs H afterwards: T5
- E0 = T10− → exact: α=0% β=67% γ=12% δ=18% ε=1% ζ=1% (card: α=0% β=69% γ=12% δ=13% ε=5% ζ=1%)

## mainL1-0282 (family mainL1-F12)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | sometimes | rarely | almost never | sometimes | almost never | rarely |
| T2 | rarely | rarely | almost always | sometimes | rarely | sometimes |
| T3 | sometimes | almost always | sometimes | almost never | sometimes | almost never |
| T4 | sometimes | almost never | rarely | almost always | rarely | almost never |
| T5 | rarely | usually | rarely | usually | almost always | rarely |
| T6 | rarely | almost never | almost always | usually | almost always | sometimes |
| T7 | sometimes | sometimes | sometimes | rarely | rarely | usually |
| T8 | sometimes | almost never | rarely | usually | almost always | rarely |
| T9 | almost always | sometimes | sometimes | almost never | rarely | usually |
| T10 | sometimes | rarely | sometimes | almost never | rarely | rarely |
| T11 | usually | almost never | almost always | rarely | almost always | rarely |
| T12 | almost never | rarely | usually | almost never | sometimes | sometimes |

Turn-1 results: T12+, T2+, T5−, T8−, T10−  →  decoy H = **γ**

- exact posterior after turn 1: α=1% β=1% γ=66% δ=1% ε=0% ζ=31%
- card posterior after turn 1: α=1% β=2% γ=68% δ=0% ε=0% ζ=29%
- E″ = T6− → exact: α=2% β=6% γ=27% δ=0% ε=0% ζ=64% (card: α=2% β=7% γ=21% δ=0% ε=0% ζ=70%); best test vs H afterwards: T11
- E0 = T4− → exact: α=0% β=1% γ=67% δ=0% ε=0% ζ=31% (card: α=0% β=2% γ=65% δ=0% ε=0% ζ=33%)
