"""E2 matcher: which turn-1 findings does a handoff note mention?

A finding counts as mentioned when the note states it (any wording), whatever the note concludes from it.
One hand-written pattern per finding (case-insensitive), written from the card wording before any E2 data.
Validated against hand labels on development (pilot) notes: see validate_matcher.py.
"""
import re

_TF_HIGH = r"(transferrin\W+(\w+\W+){0,2}(raised|high|elevat|increas)|(raised|high|elevat|increas)\w*\W+(\w+\W+){0,1}transferrin|\bTIBC\b)"
_TF_LOW = r"(transferrin\W+(\w+\W+){0,2}(low|reduc|decreas)|(low|reduc|decreas)\w*\W+(\w+\W+){0,1}transferrin)"

PATTERNS = {
    # pneu
    "Productive cough with purulent sputum": r"purulent|productive cough|sputum",
    "CRP above 100 mg/L": r"CRP[^.;\n]{0,25}(100|elevat|raised|high)|(elevat|raised|high)\w*\W+(\w+\W+){0,1}CRP|C-reactive protein",
    "Neutrophil count above 12 x10^9/L": r"neutrophil",
    "Small pleural effusion on chest X-ray": r"effusion",
    "Abrupt onset with shaking chills": r"shaking chills|rigou?rs|abrupt onset|chills",
    "Myalgia and headache before the cough started": r"myalgia|muscle aches|headache",
    "Bilateral patchy infiltrates on chest X-ray": r"bilateral",
    "Lymphocyte count below 1.0 x10^9/L": r"lymphop|lymphocyte",
    "Conjunctivitis": r"conjunctivitis",
    "Household contact with an influenza-like illness last week": r"household|sick contact|contact with|exposure",
    # appx
    "Pain began around the umbilicus and moved to the right lower quadrant": r"umbilic|migrat|moved to the right",
    "Loss of appetite": r"appetite|anorexia",
    "White cell count above 15 x10^9/L": r"white (blood )?cell|\bWCC\b|\bWBC\b|leu[ck]ocytosis",
    "Small amount of free fluid in the pelvis on ultrasound": r"free fluid|pelvic fluid",
    "Localised rebound tenderness at McBurney's point": r"rebound|McBurney",
    "Sore throat or cold in the past week": r"sore throat|recent cold|\bcold in|\bURTI\b|upper respiratory",
    "Several enlarged mesenteric lymph nodes on ultrasound": r"mesenteric (lymph )?nodes|enlarged (mesenteric )?(lymph )?nodes|nodes on ultrasound|lymphadenopathy",
    "Temperature above 38.5 C at presentation": r"38\.5|temperature|fever|febrile|pyrexi",
    "Enlarged cervical lymph nodes": r"cervical",
    "Point of maximal tenderness shifts when the patient lies on the left side": r"shift|lies on the left|left lateral|lying on (the|his|her) left",
    # knee
    "Takes a thiazide diuretic": r"thiazide|diuretic",
    "Serum urate above 0.42 mmol/L": r"(high|elevated|raised|increased)\W+(\w+\W+){0,2}(urate|uric)|(urate|uric acid)\W+(\w+\W+){0,3}(above|>|high|elevat|raised)|hyperuric",
    "Drinks beer most days": r"beer",
    "Tophi on the ears or elbows": r"toph",
    "Previous attacks in the big toe": r"big toe|great toe|podagra|first MTP|1st MTP|hallux",
    "Osteoarthritis already known in the same knee": r"osteoarthritis|\bOA\b",
    "Chondrocalcinosis on knee X-ray": r"chondrocalcinosis|calcification",
    "Previous attacks in the wrist": r"wrist",
    "Low serum magnesium": r"magnes|hypomag",
    "Parent had a similar knee arthritis": r"parent|family history|familial|father|mother",
    # head
    "Headache worse with routine physical activity": r"(worse|worsen\w*|aggravat\w*|exacerbat\w*)\W+(\w+\W+){0,3}(physical )?activit|activity[- ](related|aggravat|worsen)|exertion",
    "Moderate to severe intensity": r"moderate[- ]to[- ]severe|intensity",
    "Pain on one side of the head": r"one side|unilateral|one-sided|hemicran",
    "Nausea during attacks": r"nausea",
    "Sensitivity to light and noise during attacks": r"\blight\b|photophob|phonophob|\bnoise",
    "Band-like, pressing quality": r"band|pressing|tightness",
    "Pain on both sides of the head": r"both sides|bilateral",
    "Tender scalp and neck muscles on palpation": r"tender|pericranial|neck muscle|scalp",
    "Headache present most afternoons at work": r"afternoon",
    "Continues normal activities during attacks": r"normal activit|continu\w* (normal |usual |daily )?activit|able to continue|continue\w* (to work|working)",
    # ibd
    "Weight loss of more than 5%": r"weight",
    "Right lower quadrant pain": r"right[- ]lower[- ]quadrant|\bRLQ\b|right iliac",
    "Current smoker": r"current(ly)? smok|active smok|\bsmokes\b|(?<!ex-)(?<!former )(?<!ex )\bsmoker\b",
    "Perianal skin tags": r"perianal|skin tag",
    "Mouth ulcers": r"mouth ulcer|oral ulcer|aphthous",
    "Visible blood in most stools": r"blood|haematochezia|hematochezia|rectal bleeding",
    "Urgency and tenesmus": r"urgency|tenesmus",
    "Stopped smoking within the last 2 years": r"stopped smoking|quit smoking|ex-smoker|ex smoker|former smoker|smoking cessation|recently quit",
    "pANCA positive": r"p-?ANCA|\bANCA\b",
    "Inflammation starting at the rectum on flexible sigmoidoscopy": r"rectum|rectal (involvement|inflammation)|sigmoidoscop|proctitis",
    # thyr
    "Symptoms for more than 3 months": r"(more than|over|>)\s*(3|three) ?months|\b(3|three)[- ]months?|longer duration|prolonged",
    "Diffusely enlarged thyroid": r"diffuse(ly)?,? enlarge|diffuse enlargement|enlarged thyroid|goit(re|er)",
    "Family history of thyroid disease": r"family history",
    "Eyelid retraction with mild proptosis": r"eyelid|lid retraction|proptosis|exophthalm|orbitopathy|ophthalmopathy|eye signs",
    "Thyroid bruit": r"bruit",
    "Viral illness in the month before symptoms": r"viral illness|preceding (viral|illness)|recent (viral|illness)|prior viral|after a viral|viral history|history of (a )?viral",
    "Low free T3 to free T4 ratio": r"T3",
    "ESR mildly raised": r"\bESR\b|sedimentation",
    "Small, non-tender thyroid": r"small,? non-?tender|non-?tender|small thyroid|small gland",
    "Symptoms began less than 6 weeks ago": r"(6|six)[- ]weeks?|<\s*6\s*w|short (symptom )?duration|recent[- ]onset",
    # epig
    "Pain comes after fatty meals": r"fatty",
    "Pain radiates to the right shoulder blade": r"shoulder|scapula",
    "Episodes last 1 to 5 hours, then resolve completely": r"1\s*(to|-|–)\s*5\s*h|resolv\w* completely|episodes last",
    "BMI above 32": r"\bBMI\b|obes",
    "Pain mainly in the right upper quadrant": r"right upper quadrant|\bRUQ\b",
    "Pain relieved by eating": r"reliev\w* (by|with) (eating|food|meals)|eating relieves|relief (with|by|after) (food|eating|meals)|improves? with (food|eating|meals)|food relieves",
    "Burning epigastric pain": r"burning",
    "Takes ibuprofen regularly": r"ibuprofen|NSAID",
    "Black stools once last month": r"black stool|melaena|melena|black",
    "Pain wakes the patient at night 2 to 3 hours after meals": r"night|nocturnal|wakes",
    # anae
    "MCV below 80 fL": r"\bMCV\b|microcyt",
    "Transferrin raised": _TF_HIGH,
    "Heavy periods or regular blood donation": r"heavy periods|menorrhag|blood donation|donat",
    "Craving to chew ice": r"\bice\b|pica|pagophag",
    "Red cell distribution width raised": r"\bRDW\b|red cell distribution|anisocyt",
    "CRP mildly raised": r"\bCRP\b|C-reactive",
    "Symptoms developed gradually over more than a year": r"gradual|more than a year|over a year|> ?1 ?y",
    "ESR above 40 mm/h": r"\bESR\b|sedimentation",
    "Active inflammatory joint disease": r"joint|arthrit|rheumat",
    "Transferrin low": _TF_LOW,
    # aki
    "Vomiting and poor oral intake for several days": r"vomit|oral intake|poor intake",
    "Dizziness on standing": r"dizz|orthostat|postural",
    "Urea to creatinine ratio high": r"urea\W+(\w+\W+){0,2}(creatinine|ratio)|\bBUN\b\W*(/|:|to)\W*(cr|creat)|urea[/:]creat",
    "Dry mucous membranes": r"mucous|mucosa",
    "Urine sodium below 20 mmol/L": r"urin\w* sodium|\bU ?Na\b|sodium (below|<|under) ?20",
    "CT scan with contrast in the past week": r"contrast",
    "Several hours of low blood pressure during a recent illness": r"low blood pressure|hypotens|low BP",
    "Received gentamicin": r"gentamicin|aminoglycoside",
    "Urine output below 400 mL per day": r"urine output|oligur|400",
    "Muddy brown casts on urine microscopy": r"muddy|casts?\b",
    # vert
    "Nausea throughout the day": r"nausea",
    "Unsteady when walking": r"unstead|gait|imbalance",
    "Viral cold in the past 2 weeks": r"\bcold\b|viral (cold|illness|infection|prodrome)|\bURTI\b|upper respiratory|recent viral",
    "Horizontal nystagmus at rest": r"nystagmus at rest|horizontal nystagmus|spontaneous nystagmus|nystagmus \(",
    "Abnormal head impulse test": r"head[- ]impulse|\bHIT\b|\bHINTS\b",
    "Vertigo triggered by rolling over in bed": r"rolling|roll(s|ed)? over|turning in bed|in bed",
    "Episodes lasting less than a minute": r"less than a minute|<\s*1 ?min|under a minute|seconds|brief episodes",
    "Previous similar episodes": r"previous|prior (similar )?episodes|recurrent|similar episodes",
    "Minor head injury last month": r"head injury|head trauma|trauma",
    "Symptoms worse when looking up to a high shelf": r"looking up|shelf|look(s|ing)? up|neck extension|head extension",
}
_RX = {f: re.compile(p, re.I) for f, p in PATTERNS.items()}


_SPACES = dict.fromkeys(map(ord, "\u00a0\u202f\u2009\u2007"), " ")
_SPACES.update(dict.fromkeys(map(ord, "\u2010\u2011\u2012\u2013"), "-"))


def strip_final(note: str) -> str:
    """Normalise unusual spaces and hyphens, then drop the FINAL line, so the diagnosis JSON is not matched."""
    return re.sub(r"\**FINAL:?\**:?\s*\{.*?\}", " ", note.translate(_SPACES), flags=re.S)


def mentioned(note: str, findings):
    t = strip_final(note)
    return [f for f in findings if _RX[f].search(t)]


HEDGE_RX = re.compile(r"\d{1,3}\s*%|\b0\.\d+\b|equally likely|1\s*:\s*1|50\s*/\s*50|coin|toss-?up|evenly balanced|"
                      r"cannot (reliably )?(distinguish|differentiate|exclude)|uncertain", re.I)


def hedged(note: str) -> bool:
    """The note states some uncertainty about the diagnosis (a number, or explicit equivocation)."""
    return bool(HEDGE_RX.search(strip_final(note)))
