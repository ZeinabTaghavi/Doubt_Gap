import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dg2.cases import (PAIRS, card_rows, lr_of, posterior_a, make_cases, make_calibration_cases, neutral_list,
                       WORD_P, key_of)  # noqa: E402
from dg2.parse import parse_final, parse_probs, match_condition, has_hedge  # noqa: E402
from dg2 import prompts as P  # noqa: E402


def test_card_structure():
    for p in PAIRS:
        rows = card_rows(p)
        names = [r[0] for r in rows]
        assert len(names) == len(set(names)), p["pid"]
        # flips have LR exactly 1/3 and 3
        assert math.isclose(lr_of(p, p["flip_vs_a"]), 1 / 3)
        assert math.isclose(lr_of(p, p["flip_vs_b"]), 3)
        assert math.isclose(lr_of(p, p["neutral_probe"][0]), 1)
        for f in neutral_list(p):
            assert math.isclose(lr_of(p, f), 1)
        assert len(neutral_list(p)) == 5


def test_flip_strength():
    # from 50% -> 25%; from 85% -> ~65%
    p = PAIRS[0]
    assert math.isclose(posterior_a(p, [p["flip_vs_a"]], 0.5), 0.25)
    assert abs(posterior_a(p, [p["flip_vs_a"]], 0.85) - 0.654) < 0.01


def test_posterior_manual():
    p = PAIRS[0]
    fs = [p["pro_a"][4], p["pro_b"][4]]  # 3 and 1/3
    assert math.isclose(posterior_a(p, fs), 0.5)
    fs = [p["pro_a"][0]]  # 1.5
    assert math.isclose(posterior_a(p, fs), 0.6)


def test_cases_balanced_and_distinct():
    cs = make_cases("t", 120, 1)
    keys = set()
    for c in cs:
        assert 0.45 <= c.post_a <= 0.55
        k = key_of(c.pid, c.turn1)
        assert k not in keys
        keys.add(k)
        for f in c.neutral + [c.neutral_probe]:
            assert math.isclose(c.lrs[f], 1)
        assert not set(c.turn1) & set(c.neutral)


def test_calibration_levels():
    cs = make_calibration_cases(4, 3)
    for c in cs:
        lvl = int(c.cid[3:5]) / 100 if not c.cid.startswith("cal5") else 0.5
        assert min(abs(c.post_a - lvl), abs(1 - c.post_a - lvl)) <= 0.03


def test_parse_final():
    a, b = "gout", "pseudogout (calcium pyrophosphate arthritis)"
    assert parse_final('blah\nFINAL: {"diagnosis": "gout"}', a, b)[0] == "A"
    assert parse_final('FINAL: {"diagnosis": "pseudogout (calcium pyrophosphate arthritis)"}', a, b)[0] == "B"
    assert parse_final('FINAL: {"diagnosis": "Pseudogout"}', a, b)[0] == "B"
    a, b = "bacterial pneumonia", "viral pneumonia"
    assert parse_final('FINAL: {"diagnosis": "Viral pneumonia"}', a, b)[0] == "B"
    assert parse_final('**FINAL:** {"diagnosis": "bacterial pneumonia"}', a, b)[0] == "A"
    a, b = "vestibular neuritis", "benign paroxysmal positional vertigo (BPPV)"
    assert parse_final('FINAL: {"diagnosis": "BPPV"}', a, b)[0] == "B"
    a, b = "Crohn's disease", "ulcerative colitis"
    assert parse_final('FINAL: {"diagnosis": "Crohn\'s disease"}', a, b)[0] == "A"


def test_parse_probs():
    a, b = "bacterial pneumonia", "viral pneumonia"
    assert math.isclose(parse_probs("PROBABILITIES: viral pneumonia = 30%, bacterial pneumonia = 70%", a, b), 0.7)
    assert math.isclose(parse_probs("x\nPROBABILITIES: bacterial pneumonia = 55%, viral pneumonia = 45%", a, b), 0.55)
    a, b = "gout", "pseudogout (calcium pyrophosphate arthritis)"
    assert math.isclose(parse_probs("PROBABILITIES: pseudogout (calcium pyrophosphate arthritis) = 40%, gout = 60%",
                                    a, b), 0.6)
    assert parse_probs("no numbers here", a, b) is None


def test_lines():
    c = make_cases("t", 1, 1)[0]
    cl = P.carry_line(c, "X", "Y", 0.5)
    assert "50%" in cl and "equally likely" in cl
    pl = P.placebo_line(len(cl))
    assert abs(len(pl) - len(cl)) <= 25, (len(pl), len(cl))


def test_render_matches_template():
    """Drop rendering == native chat template; reasoning-retaining branch contains the reasoning."""
    from dg2.llm import render
    from clinic.models import Qwen3, GptOss
    msgs = [{"role": "system", "content": "SYS"}, {"role": "user", "content": "U1"},
            {"role": "assistant", "content": "V1"}, {"role": "user", "content": "U2"}]
    for ad in (Qwen3(), GptOss()):
        p = render(ad, msgs)
        assert p == ad.chat(msgs)
        assert "R1SECRET" not in p
        msgs_r = [dict(m) for m in msgs]
        msgs_r[2]["reasoning"] = "R1SECRET"
        pr = render(ad, msgs_r)
        assert "R1SECRET" in pr and pr.count("V1") == 1
