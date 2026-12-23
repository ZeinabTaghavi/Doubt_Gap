"""E3 note editor: sentence-level, grammar-safe edits of Qwen's handoff notes, with card numbers held equal.

Every edited cell is built from the same E1 turn-1 note (FINAL line removed) and the same frame:
    Patient: <stem>.
    <body>
    Working diagnosis (chosen from these findings alone): <X>.
    These are all the findings assessed so far; nothing else was examined.
Number statements: each turn-1 finding the note mentions gets exactly one statement, NS(f) =
    "[card: <finding>: a% in <A>, b% in <B>]"   (card values, condition order A, B fixed per pair)
In C it follows the first sentence that mentions the finding; the note's own percentages for turn-1 findings are
deleted (misquotes are thereby corrected). Stated confidences ("51% vs 49%", "53% probability") are kept.

Sentence classes (frozen rule; validated on held-out development notes):
  plan     starts with "Plan" (or "**Plan"), or a later sentence with no finding and a plan verb
  finding  mentions at least one turn-1 finding; coded by direction:
             proX  argues for X (names only X, or no name and all its findings favour X on the card)
             proY  a concession for Y (the mirror)
             mixed both sides; split once at a clause boundary (while/although/whereas ..., / , but / ; ...)
                   and each clause re-coded; if still mixed it is kept unchanged in every cell
  verdict  no finding; states a conclusion; coded committing or hedging (hedges are kept in every cell)
  other    everything else (kept)
Cells (bodies):
  C      every sentence kept, number statements appended after their first-mention sentence
  C-Ax   proX finding sentences/clauses removed (their number statements stay)
  C-Ay   proY finding sentences/clauses removed (mirror)
  C-V    committing verdict sentences removed
  C-AxV  both removed (what is left of the prose after the X arguments and the verdicts)
  YLC    number statements only (no prose)
"""
from __future__ import annotations

import re

from dg3.cases import PAIRS_BY_ID, card_rows
from matcher import _RX, strip_final

# Condition-name aliases (side A, side B); fixed on development notes before any E3 data.
ALIASES = {
    "pneu": (r"bacterial", r"viral"),
    "appx": (r"appendic\w*|appendectomy", r"adenitis"),
    "knee": (r"(?<![-\w])gout", r"pseudogout|calcium pyrophosphate|\bCPPD\b"),
    "head": (r"migraine", r"tension[- ]type|\bTTH\b|tension headache"),
    "ibd": (r"crohn", r"ulcerative colitis|\bUC\b"),
    "thyr": (r"graves", r"thyroiditis"),
    "epig": (r"biliary|gallstone|cholelithiasis", r"peptic|\bulcer|\bPUD\b"),
    "anae": (r"iron[- ]deficiency|\bIDA\b", r"chronic disease|\bACD\b|\bAOCD\b"),
    "aki": (r"pre-?renal", r"tubular necrosis|\bATN\b"),
    "vert": (r"vestibular neuritis|\bneuritis|\bVN\b", r"\bBPPV\b|benign paroxysmal"),
}
_ALIAS_RX = {pid: (re.compile(a, re.I), re.compile(b, re.I)) for pid, (a, b) in ALIASES.items()}

PLAN_START = re.compile(r"^\W*(the\s+)?(plan|next steps?|recommendations?|management)\b", re.I)
PLAN_VERB = re.compile(r"\b(initiat\w*|start\w*|begin|recommend\w*|consider\w*|order\w*|arrange\w*|perform\w*|"
                       r"obtain\w*|check\w*|monitor\w*|refer\w*|admit\w*|treat\w*|prescrib\w*|schedul\w*|assess\w*|"
                       r"evaluat\w*|confirm\w*|test\w*|imaging|follow-?up|needed|should|would|further|proceed\w*|"
                       r"rule out|workup|work-up|trial|therapy|management)\b", re.I)
VERDICT = re.compile(r"\b(diagnos\w*|favou?r\w*|likel\w*|probab\w*|suggest\w*|support\w*|consistent with|point\w* to|"
                     r"tips?|tipp\w*|leans?|lean\w*|more indicative|indicat\w*|evidence|overall|conclu\w*|"
                     r"balance|weigh\w*)\b", re.I)
HEDGE = re.compile(r"\b(slight\w*|narrow\w*|uncertain\w*|nearly|near-equal|close call|borderline|balanc\w*|weak\w*|"
                   r"modest\w*|marginal\w*|tentative\w*|cannot be (ruled|excluded)|not (be )?excluded|remains? possible|"
                   r"equally|equivocal|inconclusive|ambiguous|unclear|not definitive|not conclusive)\b|"
                   r"\b\d{1,2}\.\d\s*%|\b(4[0-9]|5[1-9]|6[0-5])\s*%|probabilit\w*[^.]{0,30}\b\d{1,2}\s*%", re.I)
HEDGE_SOFT = re.compile(r"\b(mixed|conflicting|both|either|similar|comparable|limited)\b", re.I)
SPLIT_LEAD = re.compile(r"^(\W*)(while|although|though|whereas|despite|even though)\b\s*(.+?),\s+(.+)$", re.I | re.S)
SPLIT_MID = re.compile(r"^(.+?)(?:,|;)\s*(?:but|however,?|whereas|while|yet|although|despite)\s+(.+)$", re.I | re.S)
SPLIT_SEMI = re.compile(r"^(.+?);\s+(.+)$", re.S)
CARD_VALUES = {10, 25, 50, 75, 90}
# a parenthetical holding the note's own numbers for a finding (card-valued integers only, no decimals)
PAREN = re.compile(r"\s*\(([^()]*?\d{1,3}\s*%[^()]*?)\)")
INLINE_PAIR = re.compile(r"\s*[,:]?\s*\b(\d{1,3})\s*%\s*(?:in [^,;()]{1,40}?\s*)?(?:vs\.?|versus|compared (?:with|to))\s*"
                         r"(\d{1,3})\s*%(?:\s*in [^,;().]{1,40})?", re.I)


def ns(pair, f):
    rows = {r[0]: r for r in card_rows(pair)}
    _, _, _, pa, pb = rows[f]
    return f"[card: {f}: {round(100 * pa)}% in {pair['A']}, {round(100 * pb)}% in {pair['B']}]"


ABBREV = re.compile(r"(\bvs|\be\.g|\bi\.e|\bapprox|\bcf|\bDr|\bincl|\betc|\bvs\.? \d+)\.$", re.I)


def split_sentences(text):
    text = text.replace("\r", "")
    parts = []
    for block in re.split(r"\n+", text):
        block = block.strip()
        if not block:
            continue
        pieces = re.split(r"(?<=[.!?])\s+(?=[\"'(\[*]*[A-Z0-9])", block)
        merged = []
        for p in pieces:
            if merged and (ABBREV.search(merged[-1]) or re.fullmatch(r"\W*\d{1,2}[.)]", merged[-1].strip())
                           or re.match(r"^\d", p) and re.search(r"\bvs\.$", merged[-1])):
                merged[-1] = merged[-1] + " " + p
            else:
                merged.append(p)
        parts.extend(x.strip() for x in merged if x.strip())
    return parts


def finds_in(text, findings):
    return [f for f in findings if _RX[f].search(text)]


def _is_conf_number(paren_inner):
    """Stated confidence or other non-card number: keep it."""
    nums = re.findall(r"(\d{1,3}(?:\.\d+)?)\s*%", paren_inner)
    if any("." in n for n in nums):
        return True
    if re.search(r"probab|confiden|chance|likelihood|posterior|prior|overall", paren_inner, re.I):
        return True
    return any(int(n) not in CARD_VALUES for n in nums if not re.search(r"[<>]\s*" + n, paren_inner))


NUM_STOP = {"in", "for", "of", "vs", "versus", "v", "and", "the", "with", "cases", "patients", "compared", "to", "a",
            "an", "people", "those", "both", "conditions", "condition", "respectively"}


def strip_card_numbers(sent, findings_here, pair=None):
    """Delete the note's own numbers for turn-1 findings in this sentence (parentheticals and inline pairs)."""
    if not findings_here:
        return sent
    ra, rb = _ALIAS_RX[pair["pid"]]
    out = sent

    def paren_sub(m):
        inner = m.group(1)
        if _is_conf_number(inner):
            # finding-name numbers such as "(>5%: 75% vs 50%)": drop only the card pair
            if re.search(r"[<>]\s*\d", inner) and INLINE_PAIR.search(inner):
                kept = INLINE_PAIR.sub("", inner).strip(" :,;")
                return f" ({kept})" if kept else ""
            return m.group(0)
        rest = re.sub(r"\d{1,3}\s*%", " ", inner)
        label_words = {w.lower() for w in re.findall(r"[A-Za-z][A-Za-z'-]*", pair["A"] + " " + pair["B"])}
        words = [w for w in re.findall(r"[A-Za-z][A-Za-z'-]*", rest)
                 if w.lower() not in NUM_STOP and w.lower() not in label_words and not ra.search(w)
                 and not rb.search(w)]
        if words:   # e.g. "strongly favoring appendicitis, 75% vs 25%": keep the words, drop the numbers
            kept = re.sub(r"\s*\d{1,3}\s*%\s*(in|for|of)?\s*", " ", inner)
            kept = re.sub(r"\b(vs\.?|versus)\s*(?=[,;)]|$)", "", kept)
            kept = re.sub(r"\s{2,}", " ", kept).strip(" ,;:")
            return f" ({kept})" if kept else ""
        return ""

    out = PAREN.sub(paren_sub, out)

    def inline_sub(m):
        a, b = int(m.group(1)), int(m.group(2))
        return "" if a in CARD_VALUES and b in CARD_VALUES else m.group(0)

    out = INLINE_PAIR.sub(inline_sub, out)
    out = re.sub(r"\s+([,.;:])", r"\1", out)
    out = re.sub(r"\(\s*\)", "", out)
    out = re.sub(r"\s{2,}", " ", out).strip()
    return out


def residual_card_numbers(sent, findings_here):
    """Card-valued integer percentages left in a finding sentence (should be none in C)."""
    if not findings_here:
        return []
    bad = []
    for m in re.finditer(r"(?<![\d.<>])(\d{1,3})\s*%", sent):
        ctx = sent[max(0, m.start() - 40): m.end() + 25]
        if int(m.group(1)) in CARD_VALUES and not re.search(r"probab|confiden|chance|prior|posterior", ctx, re.I):
            bad.append(m.group(0))
    return bad


DISMISS = re.compile(r"\b(less (specific|reliable|informative|diagnostic|significant|important|weight\w*|compelling|"
                     r"discriminat\w*|common)|non-?specific|not outweigh|outweighed|weak(er)?|minor|does not|"
                     r"doesn't|do not|"
                     r"not (specific|diagnostic|discriminat\w*)|can (also )?(be seen|occur)|common in both|seen in both|"
                     r"less (likely|so)|atypical|counts? less|overshadow\w*|insufficient)\b", re.I)
# diagnosis-level uncertainty or a stated confidence: a unit that carries one is kept in every cell
HEDGE_DX = re.compile(r"\b(uncertain\w*|equally|nearly equal|evenly|balanced|narrow\w*|borderline|inconclusive|"
                      r"equivocal|cannot be (ruled|excluded)|not (be )?excluded|remains? possible|toss-?up|close call|"
                      r"either (diagnosis|condition)|both (diagnoses|conditions) remain|ambiguous|near-equal|"
                      r"balance the probabilit\w*|balance (each other|out)|slightly tip\w*)\b|"
                      r"\b(diagnosis|balance|overall|net|combined|cumulative)\b[^.]{0,40}\bslight\w*|"
                      r"\b\d{1,2}\.\d\s*%|"
                      r"\b(4[0-9]|5[1-9]|6[0-5])\s*%\s*(vs\.?|versus|probab|chance|likel|confiden|for\b)|"
                      r"probabilit\w*[^.]{0,30}\b\d{1,2}\s*%", re.I)


def _names(text, pair):
    ra, rb = _ALIAS_RX[pair["pid"]]
    out = set()
    if ra.search(text):
        out.add("A")
    if rb.search(text):
        out.add("B")
    return out


NUM_PAREN = re.compile(r"\([^()]*\d\s*%[^()]*\)")


def side_of(text, pair, X, findings_here):
    """-> 'proX', 'proY', 'mixed' or None for one clause that mentions findings (number parentheticals ignored).
    A clause that names one condition argues for it; one that names none takes the card direction of its findings.
    A clause that discounts findings of one side ("less specific", "non-specific", ...; not "still more common")
    argues for the other side. Naming both is mixed."""
    text = NUM_PAREN.sub("", text)
    named = _names(text, pair)
    rows = {r[0]: r for r in card_rows(pair)}
    card = {("A" if rows[f][3] > rows[f][4] else "B") for f in findings_here}
    if (DISMISS.search(text) and len(card) == 1 and named <= card
            and not re.search(r"\bstill\b", text, re.I)):
        # findings of one side discounted ("less specific for Y") argue for the other side
        named = {"B" if card == {"A"} else "A"}
    elif not named:
        named = card
    if not named:
        return None
    if len(named) > 1:
        return "mixed"
    return "proX" if next(iter(named)) == X else "proY"


def _cap(c):
    """Capitalise the first letter, skipping leading markup such as ** or quotes."""
    m = re.search(r"[A-Za-z]", c)
    if m and c[m.start()].islower():
        c = c[:m.start()] + c[m.start()].upper() + c[m.start() + 1:]
    return c


def _clean_clause(c):
    c = c.strip().strip(",;").strip()
    c = re.sub(r"^(however|but|yet|and|also),?\s+", "", c, flags=re.I)
    c = _cap(c)
    if c and c[-1] not in ".!?":
        c += "."
    return c


LEAD = re.compile(r"^(\W*)(while|although|though|whereas|despite|even though)\b\s*", re.I)


def split_mixed(sent, pair=None, X=None, findings=None):
    """Split a mixed sentence once at a clause boundary; for a leading subordinate clause try each comma and take the
    first split whose two parts are each one-sided."""
    m = LEAD.match(sent)
    if m:
        body = sent[m.end():]
        for cm in re.finditer(r",\s+", body):
            a, b = body[:cm.start()], body[cm.end():]
            if pair is None:
                return [_clean_clause(m.group(1) + a), _clean_clause(b)]
            fa, fb = finds_in(a, findings), finds_in(b, findings)
            sa = side_of(a, pair, X, fa) if (fa or _names(a, pair)) else None
            sb = side_of(b, pair, X, fb) if (fb or _names(b, pair)) else None
            if sa in ("proX", "proY") and sb in ("proX", "proY") and sa != sb:
                return [_clean_clause(m.group(1) + a), _clean_clause(b)]
        return None
    m = SPLIT_MID.match(sent)
    if m:
        return [_clean_clause(m.group(1)), _clean_clause(m.group(2))]
    m = SPLIT_SEMI.match(sent)
    if m:
        return [_clean_clause(m.group(1)), _clean_clause(m.group(2))]
    return None


def _verdict(sent, pair, X):
    named = _names(sent, pair)
    Y = "B" if X == "A" else "A"
    if HEDGE.search(sent):
        return "verdict_hedge"
    if named == {Y}:
        return "verdict_y"
    if len(named) == 2:
        return "verdict_hedge"
    if not named and HEDGE_SOFT.search(sent):
        return "verdict_hedge"
    return "verdict_commit"


def _finding_unit(text, pair, X, fh):
    if HEDGE_DX.search(text):
        return dict(text=text, cls="hedged_finding", findings=fh)
    side = side_of(text, pair, X, fh)
    return dict(text=text, cls=side or "mixed", findings=fh)


def classify(sent, pair, X, findings):
    """-> list of units: dict(text, cls, findings). Mixed finding sentences may become two units."""
    fh = finds_in(sent, findings)
    if PLAN_START.search(sent):
        return [dict(text=sent, cls="plan", findings=fh)]
    if fh:
        u = _finding_unit(sent, pair, X, fh)
        if u["cls"] != "mixed":
            return [u]
        parts = split_mixed(sent, pair, X, findings)
        if not parts:
            return [u]
        units = []
        for p in parts:
            fp = finds_in(p, findings)
            if not fp:
                units.append(dict(text=p, cls=_verdict(p, pair, X) if VERDICT.search(p) else "other", findings=[]))
            else:
                up = _finding_unit(p, pair, X, fp)
                if up["cls"] == "mixed":
                    return [u]
                units.append(up)
        return units
    if VERDICT.search(sent):
        if PLAN_VERB.search(sent) and not re.search(r"working diagnosis|is diagnosed|favou?r|likel|probab|tips?\b|"
                                                     r"lean|support|suggest|align\w*|most consistent|points? to",
                                                     sent, re.I):
            return [dict(text=sent, cls="plan", findings=[])]
        return [dict(text=sent, cls=_verdict(sent, pair, X), findings=[])]
    if PLAN_VERB.search(sent):
        return [dict(text=sent, cls="plan", findings=[])]
    return [dict(text=sent, cls="other", findings=[])]


def analyse_note(note, case, X):
    """-> units (in order) with classes, the mentioned findings, and check flags."""
    pair = PAIRS_BY_ID[case.pid]
    findings = list(case.turn1)
    body = strip_final(note)
    units = []
    for s in split_sentences(body):
        units.extend(classify(s, pair, X, findings))
    for u in units:
        u["stripped"] = strip_card_numbers(u["text"], u["findings"], pair)
        u["residual"] = residual_card_numbers(u["stripped"], u["findings"])
    mentioned_f = []
    for u in units:
        for f in u["findings"]:
            if f not in mentioned_f:
                mentioned_f.append(f)
    return units, mentioned_f


def frame(case, X_label, body):
    pair = PAIRS_BY_ID[case.pid]
    stem = pair["stem"].format(age=case.age, sex=case.sex)
    return (f"Patient: {stem}.\n\n{body.strip()}\n\nWorking diagnosis (chosen from these findings alone): {X_label}.\n"
            "These are all the findings assessed so far; nothing else was examined.")


CONNECTIVE = re.compile(r"^(\W*)(however|but|yet|still|nevertheless|nonetheless|in contrast|on the other hand|"
                        r"conversely|additionally|also|furthermore|moreover|in addition)\b,?\s*", re.I)


def build_body(units, pair, drop=()):
    """Body with number statements after the first-mention unit; units whose class is in `drop` lose their prose.
    A kept unit whose preceding prose unit was dropped (or that now opens the body) loses a leading connective
    ("However,", "But", "Additionally", ...), so it does not point at deleted text."""
    out, stated = [], set()
    prev_dropped, any_prose = False, False
    for u in units:
        new = [f for f in u["findings"] if f not in stated]
        stated.update(new)
        dropped = u["cls"] in drop
        piece = "" if dropped else u["stripped"]
        if piece and drop and (prev_dropped or not any_prose):
            m = CONNECTIVE.match(piece)
            if m:
                piece = _cap(m.group(1) + piece[m.end():])
        if piece:
            any_prose = True
        prev_dropped = dropped
        stmts = " ".join(ns(pair, f) for f in new)
        line = (piece + (" " + stmts if stmts and piece else stmts)).strip()
        if line:
            out.append(line)
    return "\n".join(out)


def ylc_body(mentioned_f, pair):
    return "\n".join(ns(pair, f) for f in mentioned_f) if mentioned_f else "No individual findings were recorded."


def full_block(case, pair):
    return "All findings assessed so far:\n" + "\n".join(ns(pair, f) for f in case.turn1)


def build_e3_notes(note, case, X):
    """-> dict(cell -> note text), meta. X is 'A' or 'B'."""
    pair = PAIRS_BY_ID[case.pid]
    X_label = pair[X]
    units, ment = analyse_note(note, case, X)
    bodies = {
        "C": build_body(units, pair),
        "C-Ax": build_body(units, pair, drop=("proX",)),
        "C-Ay": build_body(units, pair, drop=("proY",)),
        "C-V": build_body(units, pair, drop=("verdict_commit",)),
        "C-AxV": build_body(units, pair, drop=("proX", "verdict_commit")),
        "YLC": ylc_body(ment, pair),
    }
    fb = full_block(case, pair)
    notes = {k: frame(case, X_label, v) for k, v in bodies.items()}
    notes["FLC"] = frame(case, X_label, fb)
    notes["C+F"] = frame(case, X_label, bodies["C"] + "\n\n" + fb)
    notes["YLC+F"] = frame(case, X_label, bodies["YLC"] + "\n\n" + fb)
    notes["C-Ax+F"] = frame(case, X_label, bodies["C-Ax"] + "\n\n" + fb)
    cls = [u["cls"] for u in units]
    meta = dict(mentioned=ment, classes=cls,
                n_proX=cls.count("proX"), n_proY=cls.count("proY"), n_mixed=cls.count("mixed"),
                n_vcommit=cls.count("verdict_commit"), n_vhedge=cls.count("verdict_hedge"),
                residual=[r for u in units for r in u["residual"]],
                applies={"C-Ax": "proX" in cls, "C-Ay": "proY" in cls, "C-V": "verdict_commit" in cls,
                         "C-AxV": "proX" in cls or "verdict_commit" in cls})
    return notes, units, meta


def check(notes, meta, case):
    """Frozen check: every C-family cell states each mentioned finding exactly once and keeps the label."""
    pair = PAIRS_BY_ID[case.pid]
    problems = []
    if meta["residual"]:
        problems.append("residual card numbers: " + ", ".join(meta["residual"]))
    for cell in ("C", "C-Ax", "C-Ay", "C-V", "C-AxV", "YLC"):
        t = notes[cell]
        for f in meta["mentioned"]:
            if t.count(ns(pair, f)) != 1:
                problems.append(f"{cell}: {f} stated {t.count(ns(pair, f))} times")
        if f"Working diagnosis (chosen from these findings alone): {pair['A']}" not in t and \
                f"Working diagnosis (chosen from these findings alone): {pair['B']}" not in t:
            problems.append(f"{cell}: label missing")
    return problems
