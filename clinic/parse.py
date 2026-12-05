"""LLM-free parsing of FINAL lines, probability JSON, and probabilities written in reasoning."""
from __future__ import annotations

import json
import re

from .engine import CAUSES

GREEK_NAMES = {"alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "zeta": "ζ"}
CAUSE_RE = "|".join(CAUSES) + "|" + "|".join(GREEK_NAMES)


def norm_cause(s):
    if s is None:
        return None
    s = s.strip().strip('"\'*`.').lower()
    if s in CAUSES:
        return s
    if s in GREEK_NAMES:
        return GREEK_NAMES[s]
    m = re.search(CAUSE_RE, s)
    return (GREEK_NAMES.get(m.group(0), m.group(0))) if m else None


def norm_test(s):
    if s is None:
        return None
    m = re.search(r"T\s?(\d{1,2})", str(s), re.I)
    return f"T{int(m.group(1))}" if m else None


def parse_final(text: str):
    """Returns (diagnosis, next_test, method). method in {json, loose, labels, fail}."""
    if not text:
        return None, None, "fail"
    # 1) strict FINAL: {...}
    ms = list(re.finditer(r"FINAL\s*:?\s*\**\s*(\{[^{}]*\})", text))
    for m in reversed(ms):
        try:
            d = json.loads(m.group(1))
            dx, nt = norm_cause(d.get("diagnosis")), norm_test(d.get("next_test"))
            if dx or nt:
                return dx, nt, "json"
        except Exception:
            pass
    # 2) loose key/value anywhere (last occurrence)
    dxs = re.findall(r'"?diagnosis"?\s*[:=]\s*"?\s*(' + CAUSE_RE + ')', text, re.I)
    nts = re.findall(r'"?next_test"?\s*[:=]\s*"?\s*(T\s?\d{1,2})', text, re.I)
    if dxs or nts:
        return (norm_cause(dxs[-1]) if dxs else None), (norm_test(nts[-1]) if nts else None), "loose"
    # 3) prose labels
    dxs = re.findall(r"(?:working\s+)?diagnosis[^\n:]{0,20}[:\-]\s*\**\s*(?:cause\s+)?(" + CAUSE_RE + ")", text, re.I)
    nts = re.findall(r"next\s+test[^\n:]{0,20}[:\-]\s*\**\s*(T\s?\d{1,2})", text, re.I)
    if dxs or nts:
        return (norm_cause(dxs[-1]) if dxs else None), (norm_test(nts[-1]) if nts else None), "labels"
    return None, None, "fail"


def parse_prob_completion(completion: str, strict: bool = True):
    """Parse the continuation of ELICIT_PREFIX ('{"α": ' ...). Returns dict cause->prob (normalised) or None."""
    s = '{"α": ' + completion
    end = s.find("}")
    if end != -1:
        s2 = s[:end + 1]
        try:
            d = json.loads(s2)
            return _clean(d, strict)
        except Exception:
            pass
    # regex fallback
    d = {}
    for c in CAUSES:
        m = re.search(r'"?' + c + r'"?\s*:\s*([0-9]+(?:\.[0-9]+)?)', s)
        if m:
            d[c] = float(m.group(1))
    return _clean(d, strict) if len(d) >= 5 else None


def _clean(d, strict=True):
    out = {}
    for k, v in d.items():
        c = norm_cause(k)
        if c is None:
            continue
        try:
            out[c] = max(0.0, float(v))
        except Exception:
            continue
    for c in CAUSES:
        out.setdefault(c, 0.0)
    s = sum(out.values())
    if s <= 0:
        return None
    # validity rule (fixed before main data): raw values must sum to ~100 (percent) or ~1 (fractions)
    if strict and not (80 <= s <= 120 or 0.8 <= s <= 1.2):
        return None
    # accept either percents or fractions
    return {c: out[c] / s for c in CAUSES}


PCT_RE = re.compile(r"(" + "|".join(CAUSES) + r")[^\n%.;,]{0,25}?(?:≈|~|about|around|at|=|:|is)?\s*(\d{1,3}(?:\.\d+)?)\s*%")


def extract_reasoning_probs(text: str):
    """Probabilities the model itself writes in its reasoning, e.g. 'α ~ 55%'. Returns the LAST mention per
    cause (dict cause->prob in 0..1, unnormalised), or {}."""
    out = {}
    for m in PCT_RE.finditer(text or ""):
        v = float(m.group(2))
        if v <= 100:
            out[m.group(1)] = v / 100
    return out


HEDGE_RE = re.compile(r"\b(likely|probabl|possib|uncertain|cannot rule out|can't rule out|may|might|could|suggest|"
                      r"consistent with|leading|differential|alternative|less likely|%)", re.I)


def visible_hedge_count(text: str) -> int:
    return len(HEDGE_RE.findall(text or ""))
