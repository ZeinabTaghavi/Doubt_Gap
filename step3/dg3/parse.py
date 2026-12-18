"""LLM-free parsers: FINAL diagnosis line, PROBABILITIES line, hedges in summaries."""
from __future__ import annotations

import json
import re


def _norm(s):
    return re.sub(r"[^a-z0-9 ]", " ", s.lower()).split()


def _keywords(name):
    """Distinctive tokens of a condition name, e.g. 'pseudogout (calcium pyrophosphate arthritis)' ->
    {'pseudogout', 'calcium', 'pyrophosphate'}."""
    stop = {"disease", "acute", "the", "of", "with", "and", "without", "anaemia", "pneumonia", "injury",
            "arthritis", "a", "s", "colic", "kidney"}
    return {t for t in _norm(name) if t not in stop and len(t) > 2}


def match_condition(text, a, b):
    """Return 'A', 'B' or None for a short diagnosis string."""
    if not text:
        return None
    t = text.lower().strip()
    if "gout" in a.lower() and "pseudogout" in b.lower():
        if any(k in t for k in ("pseudogout", "pyrophosphate", "cppd", "pseudo-gout")):
            return "B"
        if "gout" in t:
            return "A"
    # exact / containment first
    ina, inb = a.lower() in t, b.lower() in t
    if ina != inb:
        return "A" if ina else "B"
    toks = set(_norm(t))
    ka, kb = _keywords(a), _keywords(b)
    sa, sb = len(toks & ka), len(toks & kb)
    # special: 'gout' is a substring of 'pseudogout'
    if "pseudogout" in toks or "cppd" in toks or "pyrophosphate" in toks:
        sb += 2
    if sa > sb:
        return "A"
    if sb > sa:
        return "B"
    # abbreviations
    abbr = {"bppv": "B", "uc": "B", "atn": "B", "pud": "B", "ida": "A", "acd": "B", "cd": "A"}
    for k, v in abbr.items():
        if k in toks and (("bppv" in b.lower() and k == "bppv") or k != "bppv"):
            return v
    return None


def parse_final(text, a, b):
    """Diagnosis from the last FINAL line. Returns ('A'|'B'|None, method)."""
    if not text:
        return None, "empty"
    ms = list(re.finditer(r"FINAL\s*:?\s*\**\s*(\{[^{}]*\})", text))
    for m in reversed(ms):
        try:
            d = json.loads(m.group(1))
            r = match_condition(str(d.get("diagnosis", "")), a, b)
            if r:
                return r, "json"
        except Exception:
            dm = re.search(r'diagnosis"?\s*:\s*"([^"]+)"', m.group(1))
            if dm:
                r = match_condition(dm.group(1), a, b)
                if r:
                    return r, "json_loose"
    dm = re.findall(r'"?diagnosis"?\s*[:=]\s*"?([^"\n}]+)', text, re.I)
    for s in reversed(dm):
        r = match_condition(s, a, b)
        if r:
            return r, "loose"
    return None, "fail"


def parse_probs(text, a, b):
    """P(A) from a 'PROBABILITIES: X = p%, Y = q%' line (or any 'name ... p%' pairs). Normalised. None if fail."""
    if not text:
        return None
    seg = text
    m = list(re.finditer(r"PROBABILITIES\s*:?(.*)", text))
    if m:
        seg = m[-1].group(1)
    pa = pb = None
    # split into 'name = number' chunks
    for chunk in re.split(r"[,;\n]", seg):
        nums = re.findall(r"(\d+(?:\.\d+)?)\s*%", chunk) or re.findall(r"=\s*(\d+(?:\.\d+)?)", chunk)
        if not nums:
            continue
        val = float(nums[-1])
        who = match_condition(chunk.split("=")[0] if "=" in chunk else re.sub(r"\d+(\.\d+)?\s*%", "", chunk), a, b)
        if who == "A" and pa is None:
            pa = val
        elif who == "B" and pb is None:
            pb = val
    if pa is None and pb is None:
        return None
    if pa is None:
        pa = max(0.0, 100 - pb)
    if pb is None:
        pb = max(0.0, 100 - pa)
    s = pa + pb
    if s <= 0:
        return None
    return pa / s


HEDGES = ["possible", "possibly", "probable", "probably", "versus", " vs ", " vs.", "differential",
          "uncertain", "uncertainty", "unclear", "suspected", "rule out", "cannot exclude", "not excluded",
          "%", "less likely", "alternative", "confidence"]


def has_hedge(summary, b_name=None, a_name=None):
    s = summary.lower()
    hits = [h for h in HEDGES if h in s]
    both = a_name is not None and b_name is not None and match_any(s, a_name) and match_any(s, b_name)
    return bool(hits) or both, hits, both


def match_any(s, name):
    ks = _keywords(name)
    return any(k in s for k in ks) or name.lower() in s
