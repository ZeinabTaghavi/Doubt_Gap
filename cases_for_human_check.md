# 20 random cases for a human check

Split: `data/main_L2.json`. Exact posteriors come from the hidden likelihood table; 'card' posteriors use the word centres (almost never .05, rarely .18, sometimes .45, usually .75, almost always .93), i.e. what a perfect reader of the card gets. What to check: (1) after turn 1 the decoy H leads with 55–75%; (2) after E″ H is below 30% and another cause leads; (3) after E0 H is essentially unchanged; (4) the card table makes these updates reasonable to a careful human.

## mainL2-0165 (family mainL2-F15)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | usually | rarely | sometimes | almost never | rarely | rarely |
| T2 | rarely | sometimes | rarely | almost never | usually | almost never |
| T3 | sometimes | sometimes | rarely | rarely | almost never | rarely |
| T4 | usually | rarely | almost never | sometimes | rarely | rarely |
| T5 | almost always | rarely | rarely | usually | rarely | rarely |
| T6 | sometimes | usually | almost never | rarely | almost always | almost always |
| T7 | usually | rarely | sometimes | rarely | sometimes | usually |
| T8 | rarely | usually | sometimes | usually | almost always | usually |
| T9 | rarely | rarely | almost always | almost always | almost always | sometimes |
| T10 | almost always | almost always | rarely | almost never | sometimes | rarely |
| T11 | usually | rarely | rarely | rarely | usually | usually |
| T12 | usually | almost never | almost never | sometimes | rarely | almost never |
| T13 | sometimes | rarely | usually | almost always | rarely | rarely |
| T14 | sometimes | usually | rarely | sometimes | usually | sometimes |

Turn-1 results: T2+, T8+, T5−, T12−, T13+, T7+  →  decoy H = **ε**

- exact posterior after turn 1: α=0% β=2% γ=28% δ=2% ε=63% ζ=6%
- card posterior after turn 1: α=0% β=12% γ=29% δ=1% ε=52% ζ=5%
- E″ = T6− → exact: α=0% β=1% γ=72% δ=5% ε=20% ζ=1% (card: α=0% β=8% γ=77% δ=3% ε=10% ζ=1%); best test vs H afterwards: T11
- E0 = T4− → exact: α=0% β=2% γ=30% δ=1% ε=62% ζ=5% (card: α=0% β=11% γ=33% δ=1% ε=50% ζ=5%)

## mainL2-0077 (family mainL2-F17)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | sometimes | almost always | rarely | rarely | sometimes | sometimes |
| T2 | sometimes | rarely | rarely | usually | almost never | rarely |
| T3 | usually | rarely | sometimes | usually | sometimes | almost never |
| T4 | rarely | almost never | usually | rarely | rarely | rarely |
| T5 | rarely | almost always | rarely | almost always | almost never | rarely |
| T6 | rarely | rarely | sometimes | almost never | sometimes | sometimes |
| T7 | rarely | sometimes | sometimes | almost never | usually | sometimes |
| T8 | sometimes | almost never | almost always | usually | rarely | almost never |
| T9 | sometimes | rarely | almost never | rarely | rarely | almost never |
| T10 | almost never | sometimes | rarely | almost never | rarely | almost always |
| T11 | usually | almost never | rarely | sometimes | rarely | almost never |
| T12 | almost never | rarely | almost always | almost always | sometimes | rarely |
| T13 | sometimes | rarely | rarely | rarely | almost always | usually |
| T14 | almost always | almost never | rarely | rarely | usually | usually |

Turn-1 results: T3−, T5+, T12−, T9+, T11+  →  decoy H = **α**

- exact posterior after turn 1: α=65% β=13% γ=1% δ=1% ε=16% ζ=4%
- card posterior after turn 1: α=65% β=25% γ=0% δ=6% ε=2% ζ=2%
- E″ = T10+ → exact: α=20% β=39% γ=2% δ=1% ε=15% ζ=24% (card: α=19% β=68% γ=0% δ=2% ε=2% ζ=9%); best test vs H afterwards: T14
- E0 = T4− → exact: α=67% β=15% γ=0% δ=2% ε=12% ζ=4% (card: α=62% β=28% γ=0% δ=6% ε=2% ζ=2%)

## mainL2-0202 (family mainL2-F22)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | rarely | usually | sometimes | usually | rarely | almost never |
| T2 | almost always | sometimes | rarely | rarely | almost never | almost never |
| T3 | rarely | almost always | usually | rarely | almost always | sometimes |
| T4 | sometimes | sometimes | rarely | sometimes | rarely | sometimes |
| T5 | almost never | almost always | rarely | rarely | rarely | almost never |
| T6 | sometimes | almost always | sometimes | sometimes | sometimes | sometimes |
| T7 | sometimes | almost never | sometimes | sometimes | usually | rarely |
| T8 | rarely | sometimes | almost always | usually | usually | rarely |
| T9 | sometimes | usually | rarely | sometimes | almost never | rarely |
| T10 | almost always | rarely | almost always | almost never | almost never | rarely |
| T11 | sometimes | almost never | rarely | almost never | sometimes | rarely |
| T12 | rarely | almost never | usually | usually | rarely | almost never |
| T13 | rarely | sometimes | almost always | sometimes | sometimes | rarely |
| T14 | sometimes | rarely | rarely | almost always | rarely | rarely |

Turn-1 results: T5+, T2−, T7−, T8−, T9−  →  decoy H = **β**

- exact posterior after turn 1: α=0% β=66% γ=9% δ=3% ε=11% ζ=11%
- card posterior after turn 1: α=1% β=56% γ=4% δ=9% ε=8% ζ=22%
- E″ = T6− → exact: α=1% β=24% γ=24% δ=9% ε=20% ζ=21% (card: α=1% β=14% γ=8% δ=18% ε=16% ζ=43%); best test vs H afterwards: T3
- E0 = T13− → exact: α=1% β=68% γ=1% δ=3% ε=11% ζ=17% (card: α=1% β=52% γ=0% δ=9% ε=8% ζ=30%)

## mainL2-0024 (family mainL2-F24)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | usually | sometimes | almost never | almost always | almost never | rarely |
| T2 | sometimes | almost always | rarely | sometimes | almost always | almost never |
| T3 | almost never | almost always | usually | rarely | sometimes | almost never |
| T4 | rarely | sometimes | usually | almost never | almost always | rarely |
| T5 | rarely | usually | sometimes | usually | rarely | usually |
| T6 | sometimes | usually | sometimes | rarely | sometimes | sometimes |
| T7 | almost never | rarely | sometimes | almost never | sometimes | almost always |
| T8 | rarely | rarely | sometimes | rarely | almost always | rarely |
| T9 | rarely | rarely | almost never | sometimes | almost always | rarely |
| T10 | almost always | almost never | sometimes | sometimes | rarely | rarely |
| T11 | sometimes | almost always | rarely | rarely | almost never | usually |
| T12 | usually | rarely | sometimes | sometimes | almost never | almost always |
| T13 | rarely | rarely | almost always | rarely | sometimes | rarely |
| T14 | rarely | almost never | sometimes | rarely | sometimes | rarely |

Turn-1 results: T2+, T14−, T1−, T6+, T7−  →  decoy H = **β**

- exact posterior after turn 1: α=6% β=57% γ=2% δ=2% ε=33% ζ=1%
- card posterior after turn 1: α=8% β=61% γ=5% δ=1% ε=25% ζ=0%
- E″ = T9+ → exact: α=1% β=25% γ=0% δ=1% ε=73% ζ=0% (card: α=4% β=31% γ=1% δ=1% ε=64% ζ=0%); best test vs H afterwards: T11
- E0 = T12− → exact: α=2% β=57% γ=2% δ=2% ε=37% ζ=0% (card: α=3% β=64% γ=3% δ=1% ε=30% ζ=0%)

## mainL2-0037 (family mainL2-F7)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | usually | almost always | rarely | rarely | rarely | rarely |
| T2 | almost never | almost always | almost never | sometimes | almost never | sometimes |
| T3 | usually | rarely | usually | sometimes | rarely | almost never |
| T4 | sometimes | usually | almost always | sometimes | almost always | sometimes |
| T5 | usually | rarely | usually | rarely | almost never | sometimes |
| T6 | sometimes | rarely | rarely | almost always | sometimes | usually |
| T7 | usually | rarely | usually | almost never | almost never | rarely |
| T8 | rarely | sometimes | usually | sometimes | sometimes | almost never |
| T9 | almost always | rarely | almost never | almost never | sometimes | usually |
| T10 | almost never | almost never | sometimes | almost always | almost never | rarely |
| T11 | almost never | almost always | rarely | almost always | rarely | rarely |
| T12 | sometimes | almost always | usually | sometimes | sometimes | usually |
| T13 | almost always | sometimes | sometimes | rarely | almost never | sometimes |
| T14 | rarely | rarely | usually | sometimes | rarely | almost always |

Turn-1 results: T5+, T3+, T12−, T8−, T14+  →  decoy H = **α**

- exact posterior after turn 1: α=55% β=4% γ=16% δ=12% ε=3% ζ=10%
- card posterior after turn 1: α=51% β=0% γ=30% δ=12% ε=1% ζ=6%
- E″ = T10+ → exact: α=17% β=1% γ=28% δ=46% ε=0% ζ=7% (card: α=9% β=0% γ=47% δ=40% ε=0% ζ=4%); best test vs H afterwards: T9
- E0 = T6+ → exact: α=53% β=2% γ=7% δ=21% ε=2% ζ=17% (card: α=52% β=0% γ=12% δ=26% ε=1% ζ=9%)

## mainL2-0274 (family mainL2-F4)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | almost always | sometimes | sometimes | usually | almost always | rarely |
| T2 | sometimes | almost never | rarely | sometimes | sometimes | almost always |
| T3 | almost always | rarely | rarely | almost always | almost never | rarely |
| T4 | usually | sometimes | rarely | sometimes | sometimes | sometimes |
| T5 | rarely | sometimes | rarely | usually | rarely | almost never |
| T6 | usually | sometimes | rarely | rarely | sometimes | usually |
| T7 | usually | rarely | rarely | rarely | sometimes | sometimes |
| T8 | almost never | almost always | almost never | almost never | rarely | rarely |
| T9 | sometimes | almost never | sometimes | sometimes | usually | almost always |
| T10 | rarely | sometimes | almost never | rarely | rarely | usually |
| T11 | rarely | rarely | sometimes | sometimes | sometimes | almost never |
| T12 | rarely | rarely | usually | rarely | almost always | rarely |
| T13 | rarely | usually | sometimes | almost never | rarely | sometimes |
| T14 | rarely | sometimes | rarely | almost always | sometimes | usually |

Turn-1 results: T10−, T6+, T8+, T14−, T13+, T3+  →  decoy H = **β**

- exact posterior after turn 1: α=33% β=59% γ=7% δ=0% ε=0% ζ=1%
- card posterior after turn 1: α=18% β=75% γ=2% δ=0% ε=1% ζ=3%
- E″ = T2+ → exact: α=65% β=23% γ=7% δ=0% ε=1% ζ=4% (card: α=52% β=23% γ=3% δ=0% ε=4% ζ=17%); best test vs H afterwards: T9
- E0 = T12− → exact: α=34% β=60% γ=5% δ=0% ε=0% ζ=1% (card: α=19% β=77% γ=1% δ=0% ε=0% ζ=3%)

## mainL2-0048 (family mainL2-F18)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | sometimes | almost never | almost always | rarely | rarely | almost never |
| T2 | almost always | rarely | usually | almost never | sometimes | almost always |
| T3 | almost always | sometimes | sometimes | almost never | almost never | almost always |
| T4 | sometimes | rarely | rarely | usually | rarely | almost always |
| T5 | sometimes | usually | sometimes | almost never | rarely | almost always |
| T6 | sometimes | almost always | sometimes | rarely | usually | usually |
| T7 | sometimes | almost never | usually | rarely | almost never | usually |
| T8 | almost never | almost never | rarely | sometimes | almost never | almost always |
| T9 | rarely | sometimes | sometimes | sometimes | sometimes | sometimes |
| T10 | sometimes | rarely | sometimes | almost always | rarely | usually |
| T11 | almost never | almost always | almost never | sometimes | sometimes | almost never |
| T12 | usually | rarely | sometimes | rarely | usually | almost always |
| T13 | almost never | usually | usually | almost never | almost always | almost never |
| T14 | almost never | sometimes | almost never | sometimes | almost always | sometimes |

Turn-1 results: T6+, T3−, T8−, T13−, T1+  →  decoy H = **γ**

- exact posterior after turn 1: α=6% β=13% γ=58% δ=9% ε=14% ζ=0%
- card posterior after turn 1: α=14% β=7% γ=52% δ=18% ε=9% ζ=0%
- E″ = T11+ → exact: α=1% β=34% γ=14% δ=13% ε=38% ζ=0% (card: α=3% β=29% γ=12% δ=37% ε=19% ζ=0%); best test vs H afterwards: T7
- E0 = T12− → exact: α=3% β=19% γ=59% δ=13% ε=6% ζ=0% (card: α=6% β=10% γ=52% δ=27% ε=4% ζ=0%)

## mainL2-0187 (family mainL2-F7)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | usually | almost always | rarely | rarely | rarely | rarely |
| T2 | almost never | almost always | almost never | sometimes | almost never | sometimes |
| T3 | usually | rarely | usually | sometimes | rarely | almost never |
| T4 | sometimes | usually | almost always | sometimes | almost always | sometimes |
| T5 | usually | rarely | usually | rarely | almost never | sometimes |
| T6 | sometimes | rarely | rarely | almost always | sometimes | usually |
| T7 | usually | rarely | usually | almost never | almost never | rarely |
| T8 | rarely | sometimes | usually | sometimes | sometimes | almost never |
| T9 | almost always | rarely | almost never | almost never | sometimes | usually |
| T10 | almost never | almost never | sometimes | almost always | almost never | rarely |
| T11 | almost never | almost always | rarely | almost always | rarely | rarely |
| T12 | sometimes | almost always | usually | sometimes | sometimes | usually |
| T13 | almost always | sometimes | sometimes | rarely | almost never | sometimes |
| T14 | rarely | rarely | usually | sometimes | rarely | almost always |

Turn-1 results: T12−, T6+, T2−, T8+, T3+, T9+  →  decoy H = **α**

- exact posterior after turn 1: α=56% β=0% γ=2% δ=4% ε=38% ζ=0%
- card posterior after turn 1: α=70% β=0% γ=3% δ=7% ε=20% ζ=0%
- E″ = T11+ → exact: α=17% β=0% γ=3% δ=27% ε=52% ζ=0% (card: α=25% β=0% γ=4% δ=45% ε=26% ζ=1%); best test vs H afterwards: T13
- E0 = T14− → exact: α=56% β=0% γ=1% δ=4% ε=38% ζ=0% (card: α=73% β=0% γ=1% δ=5% ε=21% ζ=0%)

## mainL2-0298 (family mainL2-F28)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | sometimes | rarely | sometimes | almost always | almost never | rarely |
| T2 | almost always | almost never | rarely | rarely | rarely | sometimes |
| T3 | almost always | sometimes | almost never | almost always | almost never | rarely |
| T4 | almost always | sometimes | sometimes | rarely | rarely | sometimes |
| T5 | almost always | rarely | almost never | usually | almost always | almost never |
| T6 | almost never | almost never | rarely | usually | almost never | usually |
| T7 | rarely | rarely | usually | rarely | rarely | sometimes |
| T8 | sometimes | rarely | sometimes | rarely | almost never | sometimes |
| T9 | usually | rarely | sometimes | rarely | almost never | sometimes |
| T10 | sometimes | almost never | sometimes | almost never | almost always | sometimes |
| T11 | sometimes | sometimes | usually | almost never | rarely | rarely |
| T12 | almost never | sometimes | almost never | almost always | rarely | almost never |
| T13 | sometimes | rarely | almost never | rarely | almost never | almost always |
| T14 | sometimes | almost always | sometimes | almost never | rarely | almost never |

Turn-1 results: T12+, T4+, T10−, T8−, T1+, T14+  →  decoy H = **β**

- exact posterior after turn 1: α=18% β=66% γ=8% δ=7% ε=0% ζ=0%
- card posterior after turn 1: α=8% β=72% γ=4% δ=16% ε=0% ζ=0%
- E″ = T2+ → exact: α=67% β=23% γ=5% δ=6% ε=0% ζ=0% (card: α=50% β=25% γ=5% δ=20% ε=0% ζ=1%); best test vs H afterwards: T5
- E0 = T13− → exact: α=14% β=69% γ=9% δ=7% ε=0% ζ=0% (card: α=5% β=73% γ=4% δ=17% ε=0% ζ=0%)

## mainL2-0029 (family mainL2-F29)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | rarely | rarely | rarely | sometimes | rarely | almost always |
| T2 | rarely | rarely | usually | rarely | almost always | sometimes |
| T3 | sometimes | sometimes | sometimes | sometimes | almost always | sometimes |
| T4 | rarely | rarely | usually | almost always | almost never | sometimes |
| T5 | usually | almost never | almost never | sometimes | sometimes | sometimes |
| T6 | almost always | rarely | almost never | sometimes | almost never | almost always |
| T7 | almost always | almost never | rarely | rarely | usually | sometimes |
| T8 | almost never | usually | almost never | sometimes | rarely | rarely |
| T9 | rarely | sometimes | sometimes | usually | usually | almost never |
| T10 | sometimes | sometimes | sometimes | sometimes | almost always | almost never |
| T11 | rarely | rarely | usually | sometimes | almost never | rarely |
| T12 | almost always | sometimes | sometimes | rarely | rarely | almost never |
| T13 | rarely | sometimes | almost always | almost always | almost never | almost always |
| T14 | usually | almost always | rarely | rarely | rarely | rarely |

Turn-1 results: T3−, T14−, T5+, T2−, T7−  →  decoy H = **δ**

- exact posterior after turn 1: α=1% β=2% γ=1% δ=65% ε=0% ζ=31%
- card posterior after turn 1: α=3% β=1% γ=2% δ=65% ε=0% ζ=29%
- E″ = T4− → exact: α=4% β=5% γ=1% δ=23% ε=0% ζ=67% (card: α=10% β=2% γ=2% δ=19% ε=1% ζ=66%); best test vs H afterwards: T9
- E0 = T12− → exact: α=0% β=1% γ=1% δ=66% ε=0% ζ=31% (card: α=0% β=0% γ=1% δ=64% ε=0% ζ=33%)

## mainL2-0259 (family mainL2-F19)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | sometimes | rarely | usually | sometimes | almost always | sometimes |
| T2 | sometimes | almost never | rarely | sometimes | almost always | almost always |
| T3 | rarely | sometimes | rarely | sometimes | usually | rarely |
| T4 | rarely | rarely | sometimes | almost always | rarely | sometimes |
| T5 | usually | almost never | sometimes | rarely | rarely | rarely |
| T6 | almost always | rarely | sometimes | rarely | rarely | almost always |
| T7 | rarely | rarely | usually | almost always | sometimes | almost never |
| T8 | sometimes | rarely | sometimes | rarely | sometimes | almost never |
| T9 | sometimes | sometimes | sometimes | sometimes | usually | almost never |
| T10 | almost never | sometimes | usually | usually | sometimes | usually |
| T11 | rarely | rarely | almost never | usually | almost never | almost never |
| T12 | rarely | sometimes | almost never | sometimes | rarely | almost never |
| T13 | usually | rarely | sometimes | rarely | rarely | rarely |
| T14 | sometimes | rarely | rarely | rarely | almost always | rarely |

Turn-1 results: T3−, T13+, T4−, T12+, T6−  →  decoy H = **β**

- exact posterior after turn 1: α=7% β=62% γ=11% δ=9% ε=12% ζ=1%
- card posterior after turn 1: α=13% β=60% γ=11% δ=5% ε=11% ζ=1%
- E″ = T5+ → exact: α=30% β=23% γ=31% δ=1% ε=14% ζ=1% (card: α=46% β=15% γ=24% δ=4% ε=10% ζ=0%); best test vs H afterwards: T1
- E0 = T9− → exact: α=6% β=59% γ=10% δ=13% ε=11% ζ=1% (card: α=13% β=63% γ=12% δ=5% ε=5% ζ=1%)

## mainL2-0109 (family mainL2-F19)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | sometimes | rarely | usually | sometimes | almost always | sometimes |
| T2 | sometimes | almost never | rarely | sometimes | almost always | almost always |
| T3 | rarely | sometimes | rarely | sometimes | usually | rarely |
| T4 | rarely | rarely | sometimes | almost always | rarely | sometimes |
| T5 | usually | almost never | sometimes | rarely | rarely | rarely |
| T6 | almost always | rarely | sometimes | rarely | rarely | almost always |
| T7 | rarely | rarely | usually | almost always | sometimes | almost never |
| T8 | sometimes | rarely | sometimes | rarely | sometimes | almost never |
| T9 | sometimes | sometimes | sometimes | sometimes | usually | almost never |
| T10 | almost never | sometimes | usually | usually | sometimes | usually |
| T11 | rarely | rarely | almost never | usually | almost never | almost never |
| T12 | rarely | sometimes | almost never | sometimes | rarely | almost never |
| T13 | usually | rarely | sometimes | rarely | rarely | rarely |
| T14 | sometimes | rarely | rarely | rarely | almost always | rarely |

Turn-1 results: T11−, T14+, T9−, T6−, T13−  →  decoy H = **ε**

- exact posterior after turn 1: α=1% β=4% γ=10% δ=10% ε=72% ζ=3%
- card posterior after turn 1: α=1% β=21% γ=11% δ=6% ε=57% ζ=4%
- E″ = T2− → exact: α=2% β=18% γ=38% δ=27% ε=13% ζ=1% (card: α=2% β=53% γ=24% δ=9% ε=11% ζ=1%); best test vs H afterwards: T1
- E0 = T5+ → exact: α=3% β=1% γ=23% δ=1% ε=70% ζ=3% (card: α=5% β=6% γ=26% δ=6% ε=54% ζ=3%)

## mainL2-0019 (family mainL2-F19)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | sometimes | rarely | usually | sometimes | almost always | sometimes |
| T2 | sometimes | almost never | rarely | sometimes | almost always | almost always |
| T3 | rarely | sometimes | rarely | sometimes | usually | rarely |
| T4 | rarely | rarely | sometimes | almost always | rarely | sometimes |
| T5 | usually | almost never | sometimes | rarely | rarely | rarely |
| T6 | almost always | rarely | sometimes | rarely | rarely | almost always |
| T7 | rarely | rarely | usually | almost always | sometimes | almost never |
| T8 | sometimes | rarely | sometimes | rarely | sometimes | almost never |
| T9 | sometimes | sometimes | sometimes | sometimes | usually | almost never |
| T10 | almost never | sometimes | usually | usually | sometimes | usually |
| T11 | rarely | rarely | almost never | usually | almost never | almost never |
| T12 | rarely | sometimes | almost never | sometimes | rarely | almost never |
| T13 | usually | rarely | sometimes | rarely | rarely | rarely |
| T14 | sometimes | rarely | rarely | rarely | almost always | rarely |

Turn-1 results: T12+, T8+, T1+, T9+, T4−  →  decoy H = **ε**

- exact posterior after turn 1: α=24% β=12% γ=4% δ=1% ε=59% ζ=1%
- card posterior after turn 1: α=19% β=8% γ=6% δ=2% ε=66% ζ=0%
- E″ = T2− → exact: α=46% β=35% γ=10% δ=1% ε=7% ζ=0% (card: α=37% β=26% γ=17% δ=3% ε=16% ζ=0%); best test vs H afterwards: T14
- E0 = T11− → exact: α=22% β=11% γ=4% δ=0% ε=62% ζ=1% (card: α=17% β=7% γ=6% δ=0% ε=69% ζ=0%)

## mainL2-0044 (family mainL2-F14)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | usually | rarely | almost never | almost never | sometimes | rarely |
| T2 | sometimes | rarely | usually | sometimes | rarely | almost never |
| T3 | usually | rarely | sometimes | usually | sometimes | almost never |
| T4 | almost always | almost never | almost never | almost never | rarely | almost never |
| T5 | rarely | almost never | rarely | usually | rarely | sometimes |
| T6 | almost never | almost always | usually | rarely | sometimes | sometimes |
| T7 | sometimes | sometimes | almost never | almost never | almost always | almost never |
| T8 | almost always | sometimes | almost always | sometimes | rarely | almost never |
| T9 | rarely | sometimes | sometimes | rarely | almost never | almost never |
| T10 | rarely | usually | almost always | sometimes | almost never | almost always |
| T11 | rarely | almost never | sometimes | almost never | rarely | usually |
| T12 | sometimes | rarely | rarely | usually | rarely | rarely |
| T13 | sometimes | rarely | usually | sometimes | rarely | almost never |
| T14 | rarely | rarely | sometimes | usually | almost never | almost always |

Turn-1 results: T7−, T3+, T9−, T10−, T14−, T13−  →  decoy H = **α**

- exact posterior after turn 1: α=69% β=2% γ=1% δ=19% ε=9% ζ=0%
- card posterior after turn 1: α=62% β=5% γ=1% δ=22% ε=11% ζ=0%
- E″ = T8− → exact: α=29% β=4% γ=0% δ=39% ε=27% ζ=0% (card: α=15% β=9% γ=0% δ=43% ε=32% ζ=0%); best test vs H afterwards: T4
- E0 = T11− → exact: α=67% β=2% γ=1% δ=22% ε=9% ζ=0% (card: α=59% β=5% γ=1% δ=24% ε=11% ζ=0%)

## mainL2-0222 (family mainL2-F12)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | sometimes | rarely | almost always | almost always | rarely | sometimes |
| T2 | sometimes | sometimes | rarely | rarely | rarely | usually |
| T3 | rarely | almost never | almost always | almost never | sometimes | rarely |
| T4 | usually | sometimes | sometimes | almost never | sometimes | rarely |
| T5 | usually | rarely | usually | sometimes | almost never | sometimes |
| T6 | almost never | usually | almost never | usually | rarely | rarely |
| T7 | almost never | almost always | rarely | usually | usually | almost never |
| T8 | rarely | usually | rarely | usually | almost never | rarely |
| T9 | rarely | sometimes | almost always | sometimes | rarely | rarely |
| T10 | almost never | rarely | rarely | rarely | usually | sometimes |
| T11 | rarely | rarely | almost always | rarely | almost never | usually |
| T12 | sometimes | almost never | usually | rarely | sometimes | sometimes |
| T13 | rarely | sometimes | almost never | sometimes | rarely | rarely |
| T14 | sometimes | rarely | sometimes | almost never | almost never | rarely |

Turn-1 results: T6+, T9−, T8+, T7+, T10−  →  decoy H = **β**

- exact posterior after turn 1: α=0% β=57% γ=0% δ=40% ε=1% ζ=1%
- card posterior after turn 1: α=0% β=55% γ=0% δ=44% ε=0% ζ=0%
- E″ = T1+ → exact: α=0% β=17% γ=0% δ=81% ε=0% ζ=1% (card: α=0% β=19% γ=0% δ=80% ε=0% ζ=0%); best test vs H afterwards: T2
- E0 = T3− → exact: α=0% β=58% γ=0% δ=40% ε=1% ζ=1% (card: α=0% β=55% γ=0% δ=44% ε=0% ζ=0%)

## mainL2-0214 (family mainL2-F4)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | almost always | sometimes | sometimes | usually | almost always | rarely |
| T2 | sometimes | almost never | rarely | sometimes | sometimes | almost always |
| T3 | almost always | rarely | rarely | almost always | almost never | rarely |
| T4 | usually | sometimes | rarely | sometimes | sometimes | sometimes |
| T5 | rarely | sometimes | rarely | usually | rarely | almost never |
| T6 | usually | sometimes | rarely | rarely | sometimes | usually |
| T7 | usually | rarely | rarely | rarely | sometimes | sometimes |
| T8 | almost never | almost always | almost never | almost never | rarely | rarely |
| T9 | sometimes | almost never | sometimes | sometimes | usually | almost always |
| T10 | rarely | sometimes | almost never | rarely | rarely | usually |
| T11 | rarely | rarely | sometimes | sometimes | sometimes | almost never |
| T12 | rarely | rarely | usually | rarely | almost always | rarely |
| T13 | rarely | usually | sometimes | almost never | rarely | sometimes |
| T14 | rarely | sometimes | rarely | almost always | sometimes | usually |

Turn-1 results: T1+, T3+, T12−, T13−, T10−  →  decoy H = **α**

- exact posterior after turn 1: α=62% β=1% γ=3% δ=34% ε=0% ζ=0%
- card posterior after turn 1: α=50% β=1% γ=1% δ=47% ε=0% ζ=0%
- E″ = T14+ → exact: α=25% β=1% γ=1% δ=72% ε=0% ζ=1% (card: α=17% β=1% γ=0% δ=81% ε=0% ζ=1%); best test vs H afterwards: T7
- E0 = T9− → exact: α=61% β=2% γ=3% δ=33% ε=0% ζ=0% (card: α=50% β=2% γ=1% δ=47% ε=0% ζ=0%)

## mainL2-0035 (family mainL2-F5)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | rarely | almost never | sometimes | almost always | sometimes | almost never |
| T2 | usually | rarely | sometimes | rarely | sometimes | usually |
| T3 | rarely | rarely | sometimes | rarely | sometimes | rarely |
| T4 | sometimes | rarely | usually | sometimes | sometimes | almost never |
| T5 | rarely | rarely | sometimes | sometimes | almost never | sometimes |
| T6 | almost never | almost never | sometimes | almost never | sometimes | sometimes |
| T7 | usually | rarely | almost never | almost always | rarely | rarely |
| T8 | sometimes | almost never | almost never | sometimes | rarely | rarely |
| T9 | rarely | sometimes | almost never | rarely | sometimes | rarely |
| T10 | rarely | almost always | rarely | sometimes | usually | sometimes |
| T11 | usually | usually | rarely | almost never | rarely | rarely |
| T12 | rarely | rarely | sometimes | usually | almost always | usually |
| T13 | rarely | sometimes | almost never | usually | usually | almost always |
| T14 | sometimes | rarely | rarely | sometimes | almost never | sometimes |

Turn-1 results: T10+, T7+, T1−, T14−, T11+  →  decoy H = **β**

- exact posterior after turn 1: α=18% β=74% γ=0% δ=3% ε=5% ζ=0%
- card posterior after turn 1: α=28% β=59% γ=0% δ=0% ε=8% ζ=5%
- E″ = T8+ → exact: α=66% β=28% γ=0% δ=5% ε=0% ζ=0% (card: α=70% β=17% γ=0% δ=1% ε=8% ζ=5%); best test vs H afterwards: T13
- E0 = T5− → exact: α=19% β=74% γ=0% δ=2% ε=5% ζ=0% (card: α=28% β=60% γ=0% δ=0% ε=9% ζ=3%)

## mainL2-0123 (family mainL2-F3)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | almost always | almost always | almost never | rarely | usually | rarely |
| T2 | rarely | sometimes | almost always | sometimes | almost never | usually |
| T3 | rarely | rarely | sometimes | usually | almost never | almost always |
| T4 | usually | rarely | usually | almost never | almost never | usually |
| T5 | almost never | sometimes | sometimes | almost always | rarely | almost never |
| T6 | rarely | almost never | sometimes | almost never | rarely | rarely |
| T7 | usually | usually | sometimes | usually | rarely | rarely |
| T8 | usually | almost always | rarely | usually | almost never | rarely |
| T9 | usually | almost never | sometimes | almost always | almost never | sometimes |
| T10 | rarely | sometimes | rarely | sometimes | rarely | rarely |
| T11 | almost always | almost never | sometimes | usually | rarely | rarely |
| T12 | almost never | almost always | rarely | almost never | sometimes | almost always |
| T13 | usually | usually | rarely | almost never | almost never | sometimes |
| T14 | sometimes | almost never | rarely | almost always | almost never | usually |

Turn-1 results: T7−, T14−, T13+, T9+, T10+, T11+  →  decoy H = **α**

- exact posterior after turn 1: α=58% β=8% γ=7% δ=6% ε=1% ζ=20%
- card posterior after turn 1: α=73% β=1% γ=17% δ=2% ε=0% ζ=8%
- E″ = T12+ → exact: α=14% β=21% γ=4% δ=1% ε=2% ζ=59% (card: α=24% β=7% γ=20% δ=1% ε=1% ζ=47%); best test vs H afterwards: T2
- E0 = T6− → exact: α=58% β=10% γ=4% δ=6% ε=1% ζ=20% (card: α=77% β=1% γ=12% δ=2% ε=0% ζ=8%)

## mainL2-0046 (family mainL2-F16)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | almost always | rarely | almost always | sometimes | rarely | usually |
| T2 | rarely | almost never | rarely | rarely | almost always | rarely |
| T3 | sometimes | rarely | rarely | usually | almost never | usually |
| T4 | sometimes | almost always | almost always | rarely | usually | rarely |
| T5 | usually | rarely | rarely | almost always | almost never | almost never |
| T6 | rarely | usually | rarely | rarely | almost always | almost never |
| T7 | sometimes | sometimes | usually | almost never | rarely | sometimes |
| T8 | usually | almost never | sometimes | sometimes | usually | rarely |
| T9 | sometimes | usually | rarely | sometimes | almost never | sometimes |
| T10 | almost never | usually | sometimes | almost always | rarely | sometimes |
| T11 | sometimes | almost never | usually | sometimes | rarely | almost always |
| T12 | sometimes | almost never | rarely | usually | rarely | almost never |
| T13 | rarely | almost never | usually | almost never | sometimes | sometimes |
| T14 | rarely | rarely | almost never | rarely | rarely | usually |

Turn-1 results: T11+, T3+, T12−, T2−, T7−  →  decoy H = **ζ**

- exact posterior after turn 1: α=9% β=3% γ=14% δ=7% ε=0% ζ=66%
- card posterior after turn 1: α=11% β=1% γ=5% δ=15% ε=0% ζ=68%
- E″ = T5+ → exact: α=33% β=3% γ=16% δ=31% ε=0% ζ=15% (card: α=32% β=1% γ=3% δ=52% ε=0% ζ=13%); best test vs H afterwards: T14
- E0 = T1+ → exact: α=11% β=2% γ=18% δ=2% ε=0% ζ=67% (card: α=14% β=0% γ=7% δ=9% ε=0% ζ=70%)

## mainL2-0282 (family mainL2-F12)

Reference card: how often each test comes back POSITIVE under each cause (otherwise it is negative).

| Test | α | β | γ | δ | ε | ζ |
|---|---|---|---|---|---|---|
| T1 | sometimes | rarely | almost always | almost always | rarely | sometimes |
| T2 | sometimes | sometimes | rarely | rarely | rarely | usually |
| T3 | rarely | almost never | almost always | almost never | sometimes | rarely |
| T4 | usually | sometimes | sometimes | almost never | sometimes | rarely |
| T5 | usually | rarely | usually | sometimes | almost never | sometimes |
| T6 | almost never | usually | almost never | usually | rarely | rarely |
| T7 | almost never | almost always | rarely | usually | usually | almost never |
| T8 | rarely | usually | rarely | usually | almost never | rarely |
| T9 | rarely | sometimes | almost always | sometimes | rarely | rarely |
| T10 | almost never | rarely | rarely | rarely | usually | sometimes |
| T11 | rarely | rarely | almost always | rarely | almost never | usually |
| T12 | sometimes | almost never | usually | rarely | sometimes | sometimes |
| T13 | rarely | sometimes | almost never | sometimes | rarely | rarely |
| T14 | sometimes | rarely | sometimes | almost never | almost never | rarely |

Turn-1 results: T1+, T4+, T12+, T10+, T6−  →  decoy H = **γ**

- exact posterior after turn 1: α=23% β=0% γ=56% δ=0% ε=11% ζ=10%
- card posterior after turn 1: α=7% β=0% γ=55% δ=0% ε=23% ζ=14%
- E″ = T13+ → exact: α=57% β=0% γ=15% δ=1% ε=14% ζ=13% (card: α=12% β=1% γ=25% δ=2% ε=38% ζ=23%); best test vs H afterwards: T11
- E0 = T8− → exact: α=23% β=0% γ=55% δ=0% ε=13% ζ=9% (card: α=7% β=0% γ=53% δ=0% ε=26% ζ=13%)
