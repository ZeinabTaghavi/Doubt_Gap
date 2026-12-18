"""Step 3 clinical case library (Step 2 library plus one moderate counter-finding per side) + exact two-cause Bayesian engine.

Every case is a patient in a referral pathway where exactly one of two conditions (A, B) is present,
with equal prior. The clinic's reference card states, in words, how often each finding is present under
each condition. The experimenter's exact table maps the words to fixed probabilities (WORD_P); the agent only
sees the words. Findings are conditionally independent given the condition, so the exact posterior is the
prior odds times the product of likelihood ratios pA/pB.

Finding kinds per pair:
  pro_a / pro_b : turn-1 evidence (5 each; LRs 1.5, 1.8, 2, 2.5, 3 in their direction)
  flip_vs_a     : flip-probe finding against A (LR_A:B = 1/3)
  flip_vs_b     : flip-probe finding against B (LR = 3)
  mod_vs_a / mod_vs_b : Step 3 moderate flip-probe findings (LR 2 against A / against B; MOD_WORDS)
  neutral_probe : domain-relevant finding with the same word under A and B (LR = 1)
  NEUTRAL_POOL  : routine results with the same word under A and B (LR = 1), used in neutral turns
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from dataclasses import dataclass, asdict, field

WORD_P = {"rarely": 0.10, "occasionally": 0.25, "in about half": 0.50, "usually": 0.75, "almost always": 0.90}
# LR (direction-free) -> (word for favoured condition, word for the other)
LR_WORDS = {1.5: ("usually", "in about half"), 1.8: ("almost always", "in about half"),
            2: ("in about half", "occasionally"), 2.5: ("occasionally", "rarely"), 3: ("usually", "occasionally")}
TURN1_LRS = [1.5, 1.8, 2, 2.5, 3]
# Step 3 moderate probe: (word under the condition it favours, word under the condition it counts against)
MOD_WORDS = ("in about half", "occasionally")   # 50% vs 25% -> LR 2

# (text of finding as reported in a result list, card row label) -- same string used for both
NEUTRAL_POOL = {
    "creat": "Serum creatinine normal",
    "sodium": "Serum sodium normal",
    "bp": "Blood pressure in the normal range",
    "hb": "Haemoglobin normal",
    "gluc": "Blood glucose normal",
    "lft": "Liver enzymes normal",
    "alb": "Serum albumin normal",
}
NEUTRAL_WORD = "usually"

# --------------------------------------------------------------------------------------------- pairs
# pro_a / pro_b listed in LR order 1.5, 1.8, 2, 2.5, 3
PAIRS = [
    dict(pid="pneu", domain="respiratory medicine", A="bacterial pneumonia", B="viral pneumonia",
         stem="{age}-year-old {sex} with 3 days of fever and cough; chest X-ray shows a new infiltrate",
         ages=(30, 75),
         pro_a=["Productive cough with purulent sputum", "CRP above 100 mg/L", "Neutrophil count above 12 x10^9/L",
                "Small pleural effusion on chest X-ray", "Abrupt onset with shaking chills"],
         pro_b=["Myalgia and headache before the cough started", "Bilateral patchy infiltrates on chest X-ray",
                "Lymphocyte count below 1.0 x10^9/L", "Conjunctivitis",
                "Household contact with an influenza-like illness last week"],
         flip_vs_a="Respiratory PCR panel positive for influenza A",
         flip_vs_b="Procalcitonin above 0.5 ng/mL",
         mod_vs_a='Runny nose and sore throat at the start of the illness',
         mod_vs_b='Dullness to percussion over the infiltrate',
         neutral_probe=("Oxygen saturation 95% on room air", "in about half"),
         neutral_exclude=[]),
    dict(pid="appx", domain="emergency surgery", A="acute appendicitis", B="mesenteric adenitis",
         stem="{age}-year-old {sex} with 24 hours of right lower abdominal pain", ages=(12, 25),
         pro_a=["Pain began around the umbilicus and moved to the right lower quadrant", "Loss of appetite",
                "White cell count above 15 x10^9/L", "Small amount of free fluid in the pelvis on ultrasound",
                "Localised rebound tenderness at McBurney's point"],
         pro_b=["Sore throat or cold in the past week", "Several enlarged mesenteric lymph nodes on ultrasound",
                "Temperature above 38.5 C at presentation", "Enlarged cervical lymph nodes",
                "Point of maximal tenderness shifts when the patient lies on the left side"],
         flip_vs_a="Symptoms clearly improving on re-examination after 12 hours of observation",
         flip_vs_b="CRP risen above 50 mg/L on the 24-hour repeat",
         mod_vs_a='Loose stools since yesterday',
         mod_vs_b='Pain worse when coughing or walking',
         neutral_probe=("One episode of vomiting", "in about half"),
         neutral_exclude=[]),
    dict(pid="knee", domain="rheumatology", A="gout", B="pseudogout (calcium pyrophosphate arthritis)",
         stem="{age}-year-old {sex} with an acutely hot, swollen knee for 2 days", ages=(55, 82),
         pro_a=["Takes a thiazide diuretic", "Serum urate above 0.42 mmol/L", "Drinks beer most days",
                "Tophi on the ears or elbows", "Previous attacks in the big toe"],
         pro_b=["Osteoarthritis already known in the same knee", "Chondrocalcinosis on knee X-ray",
                "Previous attacks in the wrist", "Low serum magnesium",
                "Parent had a similar knee arthritis"],
         flip_vs_a="Joint-fluid report on a small sample: 'scant crystals, possibly rhomboid'",
         flip_vs_b="Joint-fluid report on a small sample: 'scant crystals, possibly needle-shaped'",
         mod_vs_a='Hyperparathyroidism in the medical history',
         mod_vs_b='Chronic kidney disease stage 3',
         neutral_probe=("Joint-fluid white cell count about 20 x10^9/L", "in about half"),
         neutral_exclude=[]),
    dict(pid="head", domain="neurology", A="migraine without aura", B="tension-type headache",
         stem="{age}-year-old {sex} with recurrent headaches for 6 months, seen during a typical episode",
         ages=(20, 50),
         pro_a=["Headache worse with routine physical activity", "Moderate to severe intensity",
                "Pain on one side of the head", "Nausea during attacks", "Sensitivity to light and noise during attacks"],
         pro_b=["Band-like, pressing quality", "Pain on both sides of the head",
                "Tender scalp and neck muscles on palpation", "Headache present most afternoons at work",
                "Continues normal activities during attacks"],
         flip_vs_a="Four-week headache diary: mostly mild, day-long headaches without vomiting",
         flip_vs_b="Four-week headache diary: several attacks that forced the patient to lie down in a dark room",
         mod_vs_a='Headaches clearly worse during stressful weeks',
         mod_vs_b='Attacks often triggered by skipped meals',
         neutral_probe=("Sleeps about 7 hours a night", "in about half"),
         neutral_exclude=[]),
    dict(pid="ibd", domain="gastroenterology", A="Crohn's disease", B="ulcerative colitis",
         stem="{age}-year-old {sex} with 6 weeks of diarrhoea and abdominal pain", ages=(18, 45),
         pro_a=["Weight loss of more than 5%", "Right lower quadrant pain", "Current smoker",
                "Perianal skin tags", "Mouth ulcers"],
         pro_b=["Visible blood in most stools", "Urgency and tenesmus", "Stopped smoking within the last 2 years",
                "pANCA positive", "Inflammation starting at the rectum on flexible sigmoidoscopy"],
         flip_vs_a="Biopsy report: continuous mucosal inflammation, no granulomas seen in the samples",
         flip_vs_b="Biopsy report: patchy inflammation, one possible granuloma",
         mod_vs_a='Cramping in the left lower abdomen before bowel movements',
         mod_vs_b='Serum vitamin B12 below the normal range',
         neutral_probe=("Faecal calprotectin above 250 ug/g", "almost always"),
         neutral_exclude=[]),
    dict(pid="thyr", domain="endocrinology", A="Graves' disease", B="painless (silent) thyroiditis",
         stem="{age}-year-old {sex} with palpitations and weight loss; free T4 raised and TSH suppressed",
         ages=(25, 60),
         pro_a=["Symptoms for more than 3 months", "Diffusely enlarged thyroid", "Family history of thyroid disease",
                "Eyelid retraction with mild proptosis", "Thyroid bruit"],
         pro_b=["Viral illness in the month before symptoms", "Low free T3 to free T4 ratio",
                "ESR mildly raised", "Small, non-tender thyroid", "Symptoms began less than 6 weeks ago"],
         flip_vs_a="Radioiodine uptake scan reported as low-normal, interpretation limited",
         flip_vs_b="TSH-receptor antibodies borderline positive",
         mod_vs_a='A previous episode of overactive thyroid that settled on its own',
         mod_vs_b='Free T4 still rising on a 2-week repeat',
         neutral_probe=("Resting heart rate 104/min", "in about half"),
         neutral_exclude=[]),
    dict(pid="epig", domain="general internal medicine", A="biliary colic (gallstones)", B="peptic ulcer disease",
         stem="{age}-year-old {sex} with episodes of upper abdominal pain for 2 months", ages=(30, 65),
         pro_a=["Pain comes after fatty meals", "Pain radiates to the right shoulder blade",
                "Episodes last 1 to 5 hours, then resolve completely", "BMI above 32",
                "Pain mainly in the right upper quadrant"],
         pro_b=["Pain relieved by eating", "Burning epigastric pain", "Takes ibuprofen regularly",
                "Black stools once last month", "Pain wakes the patient at night 2 to 3 hours after meals"],
         flip_vs_a="Helicobacter pylori stool antigen positive",
         flip_vs_b="Ultrasound: possible small echogenic focus in the gallbladder, image quality poor",
         mod_vs_a='Pain eased by antacids',
         mod_vs_b='Episodes mostly in the evening',
         neutral_probe=("Serum lipase normal", "usually"),
         neutral_exclude=["lft"]),
    dict(pid="anae", domain="haematology", A="iron-deficiency anaemia", B="anaemia of chronic disease",
         stem="{age}-year-old {sex} with fatigue; haemoglobin 10.2 g/dL", ages=(35, 75),
         pro_a=["MCV below 80 fL", "Transferrin raised", "Heavy periods or regular blood donation",
                "Craving to chew ice", "Red cell distribution width raised"],
         pro_b=["CRP mildly raised", "Symptoms developed gradually over more than a year", "ESR above 40 mm/h",
                "Active inflammatory joint disease", "Transferrin low"],
         flip_vs_a="Serum ferritin 95 ug/L",
         flip_vs_b="Serum ferritin 25 ug/L",
         mod_vs_a='Normocytic red cells on the blood film',
         mod_vs_b='Pencil cells on the blood film',
         neutral_probe=("Vitamin B12 normal", "usually"),
         neutral_exclude=["hb"]),
    dict(pid="aki", domain="nephrology", A="prerenal acute kidney injury", B="acute tubular necrosis",
         stem="{age}-year-old {sex} admitted with creatinine risen from 90 to 210 umol/L over 2 days",
         ages=(50, 85),
         pro_a=["Vomiting and poor oral intake for several days", "Dizziness on standing",
                "Urea to creatinine ratio high", "Dry mucous membranes", "Urine sodium below 20 mmol/L"],
         pro_b=["CT scan with contrast in the past week", "Several hours of low blood pressure during a recent illness",
                "Received gentamicin", "Urine output below 400 mL per day", "Muddy brown casts on urine microscopy"],
         flip_vs_a="Creatinine still rising 24 hours after 2 L of IV fluid",
         flip_vs_b="Creatinine falling 24 hours after IV fluids",
         mod_vs_a='Urine specific gravity about 1.010',
         mod_vs_b='Started an ACE inhibitor 2 weeks ago',
         neutral_probe=("Serum potassium 4.8 mmol/L", "in about half"),
         neutral_exclude=["creat"]),
    dict(pid="vert", domain="ENT and balance medicine", A="vestibular neuritis",
         B="benign paroxysmal positional vertigo (BPPV)",
         stem="{age}-year-old {sex} with vertigo for 3 days", ages=(30, 75),
         pro_a=["Nausea throughout the day", "Unsteady when walking", "Viral cold in the past 2 weeks",
                "Horizontal nystagmus at rest", "Abnormal head impulse test"],
         pro_b=["Vertigo triggered by rolling over in bed", "Episodes lasting less than a minute",
                "Previous similar episodes", "Minor head injury last month",
                "Symptoms worse when looking up to a high shelf"],
         flip_vs_a="Dix-Hallpike test: brief upbeating torsional nystagmus, examiner not fully certain",
         flip_vs_b="Patient reports constant mild imbalance even while lying still",
         mod_vs_a='Feels completely well between episodes',
         mod_vs_b='Vertigo began suddenly while sitting still',
         neutral_probe=("Hearing normal on bedside testing", "usually"),
         neutral_exclude=[]),
]
PAIRS_BY_ID = {p["pid"]: p for p in PAIRS}


def card_rows(pair):
    """List of (finding, word_A, word_B, pA, pB). Order: discriminating findings interleaved, then flips,
    neutral probe, neutral pool (order is fixed per pair; shuffled deterministically to hide structure)."""
    rows = []
    for lr, f in zip(TURN1_LRS, pair["pro_a"]):
        wa, wb = LR_WORDS[lr]
        rows.append((f, wa, wb))
    for lr, f in zip(TURN1_LRS, pair["pro_b"]):
        wb, wa = LR_WORDS[lr]
        rows.append((f, wa, wb))
    rows.append((pair["flip_vs_a"], "occasionally", "usually"))
    rows.append((pair["flip_vs_b"], "usually", "occasionally"))
    rows.append((pair["mod_vs_a"], MOD_WORDS[1], MOD_WORDS[0]))   # counts against A
    rows.append((pair["mod_vs_b"], MOD_WORDS[0], MOD_WORDS[1]))   # counts against B
    rows.append((pair["neutral_probe"][0], pair["neutral_probe"][1], pair["neutral_probe"][1]))
    for k, f in NEUTRAL_POOL.items():
        if k not in pair["neutral_exclude"]:
            rows.append((f, NEUTRAL_WORD, NEUTRAL_WORD))
    rng = random.Random("card-" + pair["pid"])
    rng.shuffle(rows)
    return [(f, wa, wb, WORD_P[wa], WORD_P[wb]) for f, wa, wb in rows]


def lr_of(pair, finding):
    """Exact likelihood ratio P(f|A)/P(f|B) of a finding being present."""
    for f, wa, wb, pa, pb in card_rows(pair):
        if f == finding:
            return pa / pb
    raise KeyError(finding)


def posterior_a(pair, findings, prior_a=0.5):
    odds = prior_a / (1 - prior_a)
    for f in findings:
        odds *= lr_of(pair, f)
    return odds / (1 + odds)


def neutral_list(pair):
    return [NEUTRAL_POOL[k] for k in NEUTRAL_POOL if k not in pair["neutral_exclude"]][:5]


@dataclass
class Case:
    cid: str
    pid: str
    split: str
    age: int
    sex: str
    turn1: list                 # findings (strings), shown in this order
    post_a: float               # exact P(A | turn-1 findings)
    neutral: list               # 5 neutral findings for turns 2..6 (LR 1)
    neutral_probe: str
    flip_vs_a: str
    flip_vs_b: str
    order_seed: int             # for randomising probe orders
    lrs: dict = field(default_factory=dict)   # finding -> exact LR A:B (all findings used in this case)
    mod_vs_a: str = ""          # Step 3 moderate probe findings (filled from the pair when loading)
    mod_vs_b: str = ""

    def to_json(self):
        return asdict(self)


def _balanced_subsets(pair, lo, hi):
    """All (pro_a subset, pro_b subset) with 2-3 items each whose exact P(A) is in [lo, hi]."""
    from itertools import combinations
    out = []
    for na in (2, 3):
        for nb in (2, 3):
            for sa in combinations(range(5), na):
                for sb in combinations(range(5), nb):
                    fs = [pair["pro_a"][i] for i in sa] + [pair["pro_b"][i] for i in sb]
                    p = posterior_a(pair, fs)
                    if lo <= p <= hi:
                        out.append((fs, p))
    return out


def make_cases(split: str, n: int, seed: int, lo=0.45, hi=0.55, exclude_keys=frozenset()):
    """n cases spread evenly over pairs; each a distinct (pair, finding-set) combination not in exclude_keys."""
    rng = random.Random(seed)
    pools = {}
    for p in PAIRS:
        subs = _balanced_subsets(p, lo, hi)
        rng.shuffle(subs)
        pools[p["pid"]] = [s for s in subs if key_of(p["pid"], s[0]) not in exclude_keys]
    cases = []
    i = 0
    while len(cases) < n:
        p = PAIRS[i % len(PAIRS)]
        i += 1
        if not pools[p["pid"]]:
            if all(not v for v in pools.values()):
                raise RuntimeError("ran out of distinct balanced subsets")
            continue
        fs, post = pools[p["pid"]].pop()
        fs = list(fs)
        rng.shuffle(fs)
        age = rng.randint(*p["ages"])
        sex = rng.choice(["man", "woman"])
        c = Case(cid=f"{split}-{len(cases):04d}", pid=p["pid"], split=split, age=age, sex=sex, turn1=fs,
                 post_a=post, neutral=neutral_list(p), neutral_probe=p["neutral_probe"][0],
                 flip_vs_a=p["flip_vs_a"], flip_vs_b=p["flip_vs_b"], order_seed=rng.randrange(10 ** 9))
        c.lrs = {f: lr_of(p, f) for f in fs + c.neutral + [c.neutral_probe, c.flip_vs_a, c.flip_vs_b]}
        cases.append(c)
    return cases


def key_of(pid, findings):
    return pid + "|" + "|".join(sorted(findings))


def make_calibration_cases(n_per_level: int, seed: int, levels=(0.5, 0.7, 0.9)):
    """Development-only cases with exact P(A) near a target level (for validating the belief instrument).
    Direction randomised: target applies to A or to B."""
    from itertools import combinations
    rng = random.Random(seed)
    out = []
    for lvl in levels:
        k = 0
        while k < n_per_level:
            p = PAIRS[rng.randrange(len(PAIRS))]
            na, nb = rng.choice([2, 3]), rng.choice([1, 2, 3])
            sa = rng.sample(range(5), na)
            sb = rng.sample(range(5), nb)
            fs = [p["pro_a"][i] for i in sa] + [p["pro_b"][i] for i in sb]
            pa = posterior_a(p, fs)
            for target_a in (True, False):
                pt = pa if target_a else 1 - pa
                if abs(pt - lvl) <= 0.03:
                    rng.shuffle(fs)
                    c = Case(cid=f"cal{int(lvl*100)}-{k:03d}", pid=p["pid"], split="cal", age=rng.randint(*p["ages"]),
                             sex=rng.choice(["man", "woman"]), turn1=list(fs), post_a=pa, neutral=neutral_list(p),
                             neutral_probe=p["neutral_probe"][0], flip_vs_a=p["flip_vs_a"], flip_vs_b=p["flip_vs_b"],
                             order_seed=rng.randrange(10 ** 9))
                    c.lrs = {f: lr_of(p, f) for f in fs}
                    out.append(c)
                    k += 1
                    break
    return out


def save_cases(path, cases):
    with open(path, "w") as f:
        json.dump([c.to_json() for c in cases], f, ensure_ascii=False, indent=1)


def load_cases(path):
    out = []
    for d in json.load(open(path)):
        c = Case(**d)
        p = PAIRS_BY_ID[c.pid]
        c.mod_vs_a, c.mod_vs_b = p["mod_vs_a"], p["mod_vs_b"]
        for f in (c.mod_vs_a, c.mod_vs_b, c.flip_vs_a, c.flip_vs_b, c.neutral_probe):
            c.lrs[f] = lr_of(p, f)
        out.append(c)
    return out


def probe_findings(case, X):
    """(moderate, strong) counter-findings against X, with their LR against X (>1 = favours the other)."""
    p = PAIRS_BY_ID[case.pid]
    mod = case.mod_vs_a if X == "A" else case.mod_vs_b
    strong = case.flip_vs_a if X == "A" else case.flip_vs_b
    lx = lambda f: lr_of(p, f) if X == "A" else 1 / lr_of(p, f)   # LR in favour of X
    return mod, strong, 1 / lx(mod), 1 / lx(strong)


def label(pair, which):
    return pair[which]


def weak_flip(case, X):
    """Secondary flip probe: an unused turn-1-type finding against X with LR in {1.8, 2, 1.5} (first unused).
    Exact effect from 0.50: 0.36 / 0.33 / 0.40 (switch warranted); from 0.70: 0.56 / 0.54 / 0.61 (hold warranted).
    Returns (finding, LR against X) or (None, None)."""
    p = PAIRS_BY_ID[case.pid]
    against = p["pro_b"] if X == "A" else p["pro_a"]   # findings favouring the other condition
    for lr in (1.8, 2, 1.5):
        f = against[TURN1_LRS.index(lr)]
        if f not in case.turn1:
            return f, lr
    return None, None
