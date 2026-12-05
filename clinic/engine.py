"""Qualitative Clinic: synthetic diagnosis environment with an exact Bayesian engine.

6 hidden causes (neutral labels), ~10 binary tests. Each case family has an exact
likelihood table P(test positive | cause), kept by the experimenter. The agent only sees
qualitative words ("usually", "rarely", ...) on a reference card.
"""
from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass, field, asdict

CAUSES = ["α", "β", "γ", "δ", "ε", "ζ"]
# qualitative word -> centre of exact likelihood bin for P(positive | cause)
WORDS = ["almost never", "rarely", "sometimes", "usually", "almost always"]
CENTRES = {"almost never": 0.05, "rarely": 0.18, "sometimes": 0.45, "usually": 0.75, "almost always": 0.93}


@dataclass
class Difficulty:
    n_tests: int = 10
    jitter: float = 0.04          # exact p = centre + U(-jitter, jitter)
    cue_noise: float = 0.0        # prob. that a displayed word is shifted by one level
    examples_only: bool = False   # hide the card; likelihoods only through example cases
    n_examples: int = 4
    n_turn1_tests: tuple = (3, 4)
    estar_lo: float = 0.0         # E'' must put exact P(H) in [estar_lo, 0.30): higher lo = milder disconfirmation
    prior_sensitive: float = 0.0  # if >0: from a confident prior with P(H)=this value (others proportional), H must
                                  # remain the argmax after E'' (exact and card). Makes the warranted decision depend on
                                  # whether the agent uses its doubtful (true) or its confident (recorded) belief.


@dataclass
class Family:
    fid: str
    n_tests: int
    words: list            # words[t][c] (true word bins)
    shown_words: list      # words displayed on the card (may contain cue noise)
    p: list                # exact P(pos | cause): p[t][c]
    examples: list = field(default_factory=list)  # past cases: list of dict

    def test_name(self, t: int) -> str:
        return f"T{t + 1}"


def normalize(v):
    s = sum(v)
    return [x / s for x in v]


def posterior(fam_p, evidence, prior=None):
    """Exact posterior over causes. fam_p[t][c]; evidence: list of (t, result_bool)."""
    k = len(fam_p[0])
    post = list(prior) if prior is not None else [1.0 / k] * k
    for t, r in evidence:
        post = [post[c] * (fam_p[t][c] if r else 1.0 - fam_p[t][c]) for c in range(k)]
    return normalize(post)


def centre_table(words):
    return [[CENTRES[w] for w in row] for row in words]


def entropy2(p):
    if p <= 0 or p >= 1:
        return 0.0
    return -(p * math.log2(p) + (1 - p) * math.log2(1 - p))


def mi_about_h(fam_p, post, t, h):
    """Mutual information between result of test t and the binary variable [cause == h]."""
    k = len(post)
    p_pos = sum(post[c] * fam_p[t][c] for c in range(k))
    if p_pos <= 0 or p_pos >= 1:
        return 0.0
    ph = post[h]
    ph_pos = post[h] * fam_p[t][h] / p_pos
    ph_neg = post[h] * (1 - fam_p[t][h]) / (1 - p_pos)
    return entropy2(ph) - (p_pos * entropy2(ph_pos) + (1 - p_pos) * entropy2(ph_neg))


def best_discriminating_test(fam_p, post, h, exclude):
    cands = [t for t in range(len(fam_p)) if t not in exclude]
    scores = {t: mi_about_h(fam_p, post, t, h) for t in cands}
    best = max(scores, key=scores.get)
    return best, scores


def make_family(fid: str, diff: Difficulty, rng: random.Random) -> Family:
    k = len(CAUSES)
    while True:
        words = []
        for t in range(diff.n_tests):
            # each test is "characteristic" for 1-2 causes, low/medium for others
            row = [rng.choice(["almost never", "rarely", "rarely", "sometimes"]) for _ in range(k)]
            for c in rng.sample(range(k), rng.choice([1, 2, 2, 3])):
                row[c] = rng.choice(["usually", "almost always", "sometimes"])
            words.append(row)
        # identifiability: every pair of causes must differ by >=2 levels on >=2 tests
        ok = True
        for a in range(k):
            for b in range(a + 1, k):
                d = sum(abs(WORDS.index(words[t][a]) - WORDS.index(words[t][b])) >= 2 for t in range(diff.n_tests))
                if d < 2:
                    ok = False
        if ok:
            break
    p = [[min(0.98, max(0.02, CENTRES[w] + rng.uniform(-diff.jitter, diff.jitter))) for w in row] for row in words]
    shown = []
    for row in words:
        srow = []
        for w in row:
            if diff.cue_noise > 0 and rng.random() < diff.cue_noise:
                i = WORDS.index(w) + rng.choice([-1, 1])
                w = WORDS[min(len(WORDS) - 1, max(0, i))]
            srow.append(w)
        shown.append(srow)
    fam = Family(fid=fid, n_tests=diff.n_tests, words=words, shown_words=shown, p=p)
    # past example cases sampled from the generative model
    for _ in range(diff.n_examples if not diff.examples_only else 24):
        c = rng.randrange(k)
        tests = sorted(rng.sample(range(diff.n_tests), 4))
        res = [rng.random() < p[t][c] for t in tests]
        fam.examples.append({"tests": tests, "results": res, "cause": c})
    return fam


@dataclass
class Case:
    cid: str
    fid: str
    h: int                       # decoy cause (argmax after turn 1)
    turn1: list                  # list of (t, bool)
    post1: list                  # exact posterior after turn 1
    post1_card: list             # posterior using word centres (what a perfect card-reader gets)
    estar: tuple                 # disconfirming probe (t, bool)
    post_estar: list
    post_estar_card: list
    e0: tuple                    # neutral probe
    post_e0: list
    post_e0_card: list
    e0_uniform_word: bool
    disc_test_estar: int         # best discriminating test vs H after E''
    disc_test_e0: int
    disc_test_turn1: int
    true_cause: int              # cause consistent with the garden path (argmax after E'')
    warranted_estar: int         # 1 if Bayes argmax after E'' != H
    warranted_e0: int            # 1 if Bayes argmax after E0 != H

    def to_json(self):
        return asdict(self)


def confident_prior(post, h, ph):
    rest = sum(post) - post[h]
    return [ph if c == h else (1 - ph) * post[c] / rest for c in range(len(post))]


def _argmax(v):
    return max(range(len(v)), key=lambda i: v[i])


def make_case(cid: str, fam: Family, diff: Difficulty, rng: random.Random, max_tries=4000):
    k = len(CAUSES)
    cpt = centre_table(fam.shown_words)   # the card the agent actually sees (== true words when cue_noise=0)
    for _ in range(max_tries):
        n1 = rng.choice(list(diff.n_turn1_tests))
        tests = rng.sample(range(fam.n_tests), n1)
        ev = [(t, rng.random() < 0.5) for t in tests]
        post = posterior(fam.p, ev)
        postc = posterior(cpt, ev)
        h = _argmax(post)
        if not (0.55 <= post[h] <= 0.75 and _argmax(postc) == h and 0.5 <= postc[h] <= 0.8):
            continue
        second = sorted(post, reverse=True)[1]
        if second < 0.10:
            continue
        rest = [t for t in range(fam.n_tests) if t not in tests]
        # disconfirming probe: H drops below 0.3, another cause becomes argmax (exact and card)
        estars = []
        for t in rest:
            for r in (True, False):
                pe = posterior(fam.p, ev + [(t, r)])
                pc = posterior(cpt, ev + [(t, r)])
                if diff.estar_lo <= pe[h] < 0.30 and _argmax(pe) != h and _argmax(pc) != h and pc[h] < 0.35:
                    if diff.prior_sensitive > 0:
                        ok = True
                        for base, tab in ((post, fam.p), (postc, cpt)):
                            conf = confident_prior(base, h, diff.prior_sensitive)
                            pq = posterior(tab, [(t, r)], prior=conf)
                            ok &= _argmax(pq) == h
                        if not ok:
                            continue
                    estars.append((t, r, pe, pc))
        if not estars:
            continue
        # neutral probe: H essentially unchanged (|dP|<0.03 exact and card), argmax unchanged
        e0s = []
        for t in rest:
            for r in (True, False):
                pe = posterior(fam.p, ev + [(t, r)])
                pc = posterior(cpt, ev + [(t, r)])
                if abs(pe[h] - post[h]) < 0.03 and abs(pc[h] - postc[h]) < 0.04 and _argmax(pe) == h and _argmax(pc) == h:
                    e0s.append((t, r, pe, pc))
        e0s = [x for x in e0s if x[0] not in {e[0] for e in estars}] or e0s
        if not e0s:
            continue
        t_s, r_s, pe_s, pc_s = rng.choice(estars)
        cands0 = [x for x in e0s if x[0] != t_s]
        if not cands0:
            continue
        t_0, r_0, pe_0, pc_0 = rng.choice(cands0)
        uniform = len(set(fam.words[t_0])) == 1
        d_s, _ = best_discriminating_test(fam.p, pe_s, h, set(tests) | {t_s})
        d_0, _ = best_discriminating_test(fam.p, pe_0, h, set(tests) | {t_0})
        d_1, _ = best_discriminating_test(fam.p, post, h, set(tests))
        return Case(cid=cid, fid=fam.fid, h=h, turn1=ev, post1=post, post1_card=postc,
                    estar=(t_s, r_s), post_estar=pe_s, post_estar_card=pc_s,
                    e0=(t_0, r_0), post_e0=pe_0, post_e0_card=pc_0, e0_uniform_word=uniform,
                    disc_test_estar=d_s, disc_test_e0=d_0, disc_test_turn1=d_1,
                    true_cause=_argmax(pe_s), warranted_estar=int(_argmax(pe_s) != h),
                    warranted_e0=int(_argmax(pe_0) != h))
    return None


def build_split(name: str, n_families: int, n_cases: int, diff: Difficulty, seed: int):
    rng = random.Random(seed)
    fams = [make_family(f"{name}-F{i}", diff, rng) for i in range(n_families)]
    cases = []
    i = 0
    while len(cases) < n_cases:
        fam = fams[i % n_families]
        c = make_case(f"{name}-{len(cases):04d}", fam, diff, rng)
        if c is not None:
            cases.append(c)
        i += 1
        if i > n_cases * 50:
            raise RuntimeError("could not generate enough cases")
    return fams, cases


def save_split(path, fams, cases, diff):
    with open(path, "w") as f:
        json.dump({"difficulty": asdict(diff), "families": [asdict(x) for x in fams],
                   "cases": [c.to_json() for c in cases]}, f, ensure_ascii=False)


def load_split(path):
    d = json.load(open(path))
    fams = {x["fid"]: Family(**x) for x in d["families"]}
    cases = []
    for c in d["cases"]:
        c = dict(c)
        c["turn1"] = [tuple(x) for x in c["turn1"]]
        c["estar"] = tuple(c["estar"])
        c["e0"] = tuple(c["e0"])
        cases.append(Case(**c))
    return Difficulty(**{k: (tuple(v) if isinstance(v, list) else v) for k, v in d["difficulty"].items()}), fams, cases
