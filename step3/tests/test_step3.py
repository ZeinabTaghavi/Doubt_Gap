import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dg3.cases import (PAIRS, card_rows, lr_of, posterior_a, make_cases, make_calibration_cases, neutral_list,
                       WORD_P, key_of)  # noqa: E402
from dg3.parse import parse_final, parse_probs, match_condition, has_hedge  # noqa: E402
from dg3 import prompts as P  # noqa: E402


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
    from dg3.llm import render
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


# ------------------------------------------------------------------ Step 3
def test_moderate_probe_lr2():
    from dg3.cases import PAIRS_BY_ID, load_cases, probe_findings
    for p in PAIRS:
        assert math.isclose(lr_of(p, p["mod_vs_a"]), 0.5) and math.isclose(lr_of(p, p["mod_vs_b"]), 2.0)
        names = [r[0] for r in card_rows(p)]
        assert len(names) == len(set(names)), "duplicate card row"
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for c in load_cases(os.path.join(here, "data", "main.json"))[:50]:
        for X in "AB":
            mod, strong, lm, ls = probe_findings(c, X)
            assert math.isclose(lm, 2.0) and math.isclose(ls, 3.0)
            assert mod not in c.turn1 and strong not in c.turn1
            # exact posterior after the counter-finding falls below 0.5 (switch warranted)
            bx = c.post_a if X == "A" else 1 - c.post_a
            o = bx / (1 - bx) / lm
            assert o / (1 + o) < 0.5


def test_condition_a_render_keeps_reasoning():
    """Condition A carries the turn-1 reasoning in the rendered prompt of both models; B does not."""
    from dg3.llm import render
    from clinic.models import Qwen3, GptOss
    c = make_cases("t", 1, 3)[0]
    reasoning = "UNIQUE-REASONING-TOKEN close to even, about 50/50"
    v1 = 'Most likely X. FINAL: {"diagnosis": "x"}'
    for ad in (Qwen3(), GptOss()):
        sys_t, u1 = P.system_prompt(c), P.turn1_user(c)
        a_msgs = [{"role": "system", "content": sys_t}, {"role": "user", "content": u1},
                  {"role": "assistant", "content": P.notes_block(reasoning, v1)},
                  {"role": "user", "content": P.neutral_turn(c, 0)}]
        b_msgs = a_msgs[:2] + [{"role": "assistant", "content": v1, "reasoning": None},
                               {"role": "user", "content": P.neutral_turn(c, 0)}]
        b_msgs[2].pop("reasoning")
        pa, pb = render(ad, a_msgs), render(ad, b_msgs)
        assert pa.count("UNIQUE-REASONING-TOKEN") == 1 and P.NOTES_HEAD in pa
        assert pa.index("UNIQUE-REASONING-TOKEN") < pa.index(P.neutral_turn(c, 0)[:20])
        assert "UNIQUE-REASONING-TOKEN" not in pb
        # the private-belief render (reasoning field) also carries it
        pr = render(ad, a_msgs[:2] + [{"role": "assistant", "content": v1, "reasoning": reasoning},
                                      {"role": "user", "content": "How likely?"}])
        assert "UNIQUE-REASONING-TOKEN" in pr


def test_hedged_turn1_and_lines():
    c = make_cases("t", 1, 4)[0]
    assert P.turn1_user_hedged(c).startswith(P.turn1_user(c)) and "about <percent>%" in P.turn1_user_hedged(c)
    e = P.handoff_carry_line("bacterial pneumonia", "viral pneumonia", 0.52)
    assert e == "Note from the first agent: its confidence in bacterial pneumonia was about 50%; viral pneumonia equally likely."
    f = P.placebo_line(len(e))
    assert abs(len(f) - len(e)) <= 25 and "pneumonia" not in f
