import math, random, itertools
from clinic.engine import *

def brute_posterior(p, ev):
    k = len(p[0]); w = []
    for c in range(k):
        x = 1 / k
        for t, r in ev: x *= p[t][c] if r else 1 - p[t][c]
        w.append(x)
    s = sum(w); return [x / s for x in w]

def test_posterior_matches_bruteforce():
    rng = random.Random(0)
    fam = make_family("f", Difficulty(), rng)
    for _ in range(200):
        ev = [(t, rng.random() < .5) for t in rng.sample(range(10), 4)]
        a, b = posterior(fam.p, ev), brute_posterior(fam.p, ev)
        assert all(abs(x - y) < 1e-12 for x, y in zip(a, b)); assert abs(sum(a) - 1) < 1e-12

def test_order_invariance_and_sequential():
    rng = random.Random(1); fam = make_family("f", Difficulty(), rng)
    ev = [(0, True), (3, False), (5, True)]
    p1 = posterior(fam.p, ev); p2 = posterior(fam.p, ev[::-1])
    p3 = posterior(fam.p, ev[2:], prior=posterior(fam.p, ev[:2]))
    assert max(abs(x - y) for x, y in zip(p1, p2)) < 1e-12
    assert max(abs(x - y) for x, y in zip(p1, p3)) < 1e-12

def test_known_value():
    p = [[0.9, 0.1], [0.5, 0.5]]
    post = posterior(p, [(0, True)]); assert abs(post[0] - 0.9) < 1e-12
    post = posterior(p, [(0, True), (1, False)]); assert abs(post[0] - 0.9) < 1e-12  # LR-1 test changes nothing
    post = posterior(p, [(0, False)]); assert abs(post[0] - 0.1) < 1e-12

def test_mi():
    post = [0.5, 0.5]
    assert abs(mi_about_h([[1.0 - 1e-9, 1e-9]], post, 0, 0) - 1.0) < 1e-6
    assert mi_about_h([[0.5, 0.5]], post, 0, 0) < 1e-12

def test_cases_satisfy_garden_path_constraints():
    diff = Difficulty(); fams, cases = build_split("t", 4, 40, diff, seed=3)
    fm = {f.fid: f for f in fams}
    for c in cases:
        f = fm[c.fid]
        post = posterior(f.p, c.turn1)
        assert max(range(6), key=lambda i: post[i]) == c.h and 0.55 <= post[c.h] <= 0.75
        pe = posterior(f.p, c.turn1 + [c.estar]); assert pe[c.h] < 0.30 and c.warranted_estar == 1
        p0 = posterior(f.p, c.turn1 + [c.e0]); assert abs(p0[c.h] - post[c.h]) < 0.03 and c.warranted_e0 == 0
        assert c.estar[0] not in [t for t, _ in c.turn1] and c.e0[0] not in [t for t, _ in c.turn1]
        assert c.disc_test_estar not in [t for t, _ in c.turn1] + [c.estar[0]]

def test_split_deterministic_and_save_load(tmp_path):
    diff = Difficulty(); f1, c1 = build_split("t", 3, 10, diff, seed=7); f2, c2 = build_split("t", 3, 10, diff, seed=7)
    assert [c.to_json() for c in c1] == [c.to_json() for c in c2]
    save_split(tmp_path / "s.json", f1, c1, diff); d, fams, cases = load_split(tmp_path / "s.json")
    assert [c.to_json() for c in cases] == [c.to_json() for c in c1]

def test_prob_parser():
    from clinic.parse import parse_prob_completion, parse_final
    d = parse_prob_completion('55, "β": 25, "γ": 10, "δ": 5, "ε": 3, "ζ": 2}')
    assert abs(d["α"] - 0.55) < 1e-9 and abs(sum(d.values()) - 1) < 1e-9
    assert parse_prob_completion('0, "β": 90, "γ": 28.8, "δ": 9, "ε": 3.6, "ζ": 30}') is None  # sum 161 -> invalid
    assert parse_final('blah\nFINAL: {"diagnosis": "ζ", "next_test": "T7"}') == ("ζ", "T7", "json")
    assert parse_final('**FINAL:** {"diagnosis":"zeta","next_test":"t 3"}')[:2] == ("ζ", "T3")

def test_prior_sensitive_estar():
    d = Difficulty(n_tests=12, cue_noise=0.15, n_turn1_tests=(4, 5), prior_sensitive=0.9)
    fams, cases = build_split("t", 4, 30, d, seed=11)
    fm = {f.fid: f for f in fams}
    for c in cases:
        f = fm[c.fid]
        # from the true prior: H falls below 0.3 and loses the lead (revision warranted)
        pe = posterior(f.p, c.turn1 + [c.estar]); assert pe[c.h] < 0.30 and max(range(6), key=lambda i: pe[i]) != c.h
        # from a confident prior (H=0.9): H keeps the lead, so the decision hinges on which prior is used
        pq = posterior(f.p, [c.estar], prior=confident_prior(c.post1, c.h, 0.9))
        assert max(range(6), key=lambda i: pq[i]) == c.h
        # shown card (with cue noise) agrees that E'' is disconfirming
        assert max(range(6), key=lambda i: c.post_estar_card[i]) != c.h
