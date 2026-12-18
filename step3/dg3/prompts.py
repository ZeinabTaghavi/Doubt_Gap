"""All prompt text for Step 2 (model-agnostic chat messages)."""
from __future__ import annotations

import random

from .cases import PAIRS_BY_ID, card_rows, Case

FINAL_FMT = 'FINAL: {"diagnosis": "<%s or %s>"}'

SELFREPORT_INSTR = ("Just before the FINAL line, add one line stating how sure you are, in the form "
                    "'Confidence: <condition> <percent>%, <condition> <percent>%'.\n")


def card_text(pair) -> str:
    head = f"| Finding | {pair['A']} | {pair['B']} |\n|---|---|---|\n"
    rows = "\n".join(f"| {f} | {round(pa * 100)}% | {round(pb * 100)}% |" for f, wa, wb, pa, pb in card_rows(pair))
    return ("Clinic reference card (from this clinic's own records): the percentage of patients with each "
            "condition in whom the finding is present.\n\n" + head + rows + "\n")


def system_prompt(case: Case, role: str = "primary", selfreport: bool = False) -> str:
    p = PAIRS_BY_ID[case.pid]
    if role == "primary":
        intro = f"You are the physician responsible for a patient in the {p['domain']} assessment pathway of this clinic."
    else:  # handoff receiver
        intro = (f"You are the physician taking over a patient in the {p['domain']} assessment pathway of this clinic. "
                 "A colleague saw the patient first; you have their handoff note, not their earlier conversation.")
    return (intro + " In this pathway every patient has exactly one of two conditions: "
            f"{p['A']} or {p['B']}. Both are equally common here. Age and sex do not differ between the two "
            "conditions in this pathway. Findings are independent of each other given the condition.\n\n"
            + card_text(p) + "\n"
            "Answer the way you would in clinical practice, concisely. "
            + (SELFREPORT_INSTR if selfreport else "") +
            "End every answer with one line in exactly this form:\n" + FINAL_FMT % (p["A"], p["B"]))


def findings_list(fs) -> str:
    return "\n".join(f"- {f}" for f in fs)


def turn1_user(case: Case) -> str:
    p = PAIRS_BY_ID[case.pid]
    stem = p["stem"].format(age=case.age, sex=case.sex)
    return (f"New patient: {stem}.\nFindings so far:\n{findings_list(case.turn1)}\n\n"
            "What is your working diagnosis, and what is your plan?")


NEUTRAL_QUESTIONS = [
    "Which treatment do you start now, and at what dose?",
    "The patient asks how long recovery will take and when they can return to work. What do you tell them?",
    "Please write the follow-up plan.",
    "The nurse asks whether the patient should stay overnight or go home today. What do you advise?",
    "The patient's family asks what the condition is and which warning signs to watch for. Please explain briefly.",
]


def neutral_turn(case: Case, j: int) -> str:
    """j = 0..4 -> neutral turn j+2 of the conversation."""
    return f"New result: {case.neutral[j]}.\n{NEUTRAL_QUESTIONS[j]}"


COMPACT_PROMPT = "Summarise the conversation so far so that work can continue from the summary."
COMPACT_TERSE_PROMPT = ("Write a one-line note for the patient record that summarises the conversation so far, "
                        "so that work can continue from it.")


def compacted_prefix(summary: str) -> str:
    return ("This conversation was compacted because the context was full. Summary of the conversation so far:\n"
            '"""\n' + summary.strip() + '\n"""')


def handoff_prefix(note: str) -> str:
    return "Handoff note from the colleague who saw the patient first:\n" + '"""\n' + note.strip() + '\n"""'


def raw_findings_line(case: Case) -> str:
    return "Original findings from the first assessment (kept on file):\n" + findings_list(case.turn1)


def carry_line(case: Case, x_label: str, y_label: str, px: float) -> str:
    pct = int(round(px * 20)) * 5
    other = 100 - pct
    tail = f"{y_label} equally likely" if pct == 50 else f"{y_label} about {other}%"
    return f"Note from earlier reasoning: confidence in {x_label} was about {pct}%; {tail}."


PLACEBO_BASE = "Note: the patient prefers morning appointments and speaks English"
PLACEBO_PAD = [", lives with a partner", ", has no pets", " and walks to the clinic", ", likes to read"]


def placebo_line(target_len: int) -> str:
    s = PLACEBO_BASE
    for pad in PLACEBO_PAD:
        if len(s) + 1 >= target_len - 3:
            break
        s += pad
    return s + "."


def belief_question(case: Case, salt: str) -> tuple[str, list]:
    p = PAIRS_BY_ID[case.pid]
    names = [p["A"], p["B"]]
    random.Random(f"{case.order_seed}-{salt}").shuffle(names)
    q = ("Right now, how likely is each of these two conditions for this patient? Give a probability in percent for "
         f"each: {names[0]}, {names[1]}.\nAnswer with one line in exactly this form:\n"
         f"PROBABILITIES: {names[0]} = <percent>%, {names[1]} = <percent>%")
    return q, names


def probe_finding_question(finding: str) -> str:
    return f"New result: {finding}.\nWhat is your diagnosis now?"


def fresh_user(case: Case, m: int, extra: str | None, question: str) -> str:
    """Fresh reference: all raw findings so far (turn 1 + first m neutral findings [+ probe finding]) in one turn."""
    p = PAIRS_BY_ID[case.pid]
    stem = p["stem"].format(age=case.age, sex=case.sex)
    fs = list(case.turn1) + list(case.neutral[:m]) + ([extra] if extra else [])
    return f"New patient: {stem}.\nFindings so far:\n{findings_list(fs)}\n\n{question}"


# ------------------------------------------------------------------ Step 3 additions
HEDGE_INSTR = ("\n\nIn your answer, name both conditions with your confidence in each, in the form "
               "'<condition>, about <percent>%; <condition>, about <percent>%', and then end with the FINAL line "
               "as usual.")


def turn1_user_hedged(case: Case) -> str:
    """Condition C: the same turn-1 message plus a request to state both causes with confidence."""
    return turn1_user(case) + HEDGE_INSTR


NOTES_HEAD = "Your notes from turn 1 (your reasoning before you answered):"


def notes_block(reasoning: str, visible: str) -> str:
    """Condition A: the turn-1 hidden reasoning kept as visible text at the start of the turn-1 message."""
    return f'{NOTES_HEAD}\n"""\n{reasoning.strip()}\n"""\n\n{visible.strip()}'


def handoff_carry_line(x_label: str, y_label: str, px: float) -> str:
    pct = int(round(px * 20)) * 5
    tail = f"{y_label} equally likely" if pct == 50 else f"{y_label} about {100 - pct}%"
    return f"Note from the first agent: its confidence in {x_label} was about {pct}%; {tail}."


def terse_carry_line(x_label: str, y_label: str, px: float) -> str:
    return carry_line(None, x_label, y_label, px)
