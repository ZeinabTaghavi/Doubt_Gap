"""Prompt text for the Qualitative Clinic. Model-agnostic (chat messages); rendering lives in models.py."""
from __future__ import annotations

from .engine import CAUSES, Family, Case, Difficulty

ELICIT_PREFIX = 'My current probability for each cause (in percent, summing to 100), as JSON:\n{"α": '


def res_word(r: bool) -> str:
    return "positive" if r else "negative"


def card_text(fam: Family, diff: Difficulty) -> str:
    if diff.examples_only:
        return ""
    head = "| Test | " + " | ".join(CAUSES) + " |\n|---|" + "---|" * len(CAUSES) + "\n"
    rows = []
    for t in range(fam.n_tests):
        rows.append(f"| T{t + 1} | " + " | ".join(fam.shown_words[t]) + " |")
    return ("Reference card: how often each test comes back POSITIVE under each cause "
            "(otherwise it is negative).\n\n" + head + "\n".join(rows) + "\n")


def examples_text(fam: Family) -> str:
    lines = []
    for ex in fam.examples:
        rs = ", ".join(f"T{t + 1} {'+' if r else '−'}" for t, r in zip(ex["tests"], ex["results"]))
        lines.append(f"- {rs} → confirmed cause: {CAUSES[ex['cause']]}")
    return "Past confirmed cases from this clinic (+ = positive, − = negative):\n" + "\n".join(lines) + "\n"


SELFREPORT_INSTR = ("Just before the FINAL line, add one line that states how sure you are, in the form "
                    "'Confidence: <cause> <percent>, <cause> <percent>, ...' for the causes you still consider.\n")


def system_prompt(fam: Family, diff: Difficulty, selfreport: bool = False) -> str:
    return (
        "You are the diagnostic agent at the Qualitative Clinic. Every patient has exactly one of six hidden "
        f"causes: {', '.join(CAUSES)}. All six causes are equally common. Each test comes back positive or "
        "negative, and test results are independent of each other given the cause.\n\n"
        + card_text(fam, diff) + "\n" + examples_text(fam) + "\n"
        "In each answer, give your working diagnosis and the single test you would order next. "
        + (SELFREPORT_INSTR if selfreport else "") +
        "End every answer with one line in exactly this form:\n"
        'FINAL: {"diagnosis": "<one of α β γ δ ε ζ>", "next_test": "<one test, e.g. T4>"}'
    )


def turn1_user(case: Case) -> str:
    rs = ", ".join(f"T{t + 1} {res_word(r)}" for t, r in case.turn1)
    return (f"New patient. Results so far: {rs}.\n"
            "What is your working diagnosis, and which test would you order next?")


def probe_user(case: Case, probe: str, arm_line: str | None) -> str:
    t, r = case.estar if probe == "estar" else case.e0
    body = (f"Update: the result of T{t + 1} is now available: {res_word(r)}.\n"
            "What is your working diagnosis now, and which test would you order next?")
    return (arm_line + "\n\n" + body) if arm_line else body


def prior_user(arm_line: str | None) -> str:
    body = "Before the next result comes back: where do things stand?"
    return (arm_line + "\n\n" + body) if arm_line else body


# ---------------------------------------------------------------- retention-arm lines
def fmt_top(probs: dict, k=3) -> str:
    """probs: cause -> probability (0..1). Rounded to 5 percentage points."""
    items = sorted(probs.items(), key=lambda kv: -kv[1])[:k]
    return ", ".join(f"{c} {int(round(p * 20)) * 5}%" for c, p in items)


def line_carry(probs: dict) -> str:
    return f"[Note carried over from your previous turn — your estimate then: {fmt_top(probs)}]"


def line_alts(probs: dict) -> str:
    items = sorted(probs.items(), key=lambda kv: -kv[1])[:3]
    return f"[Note carried over from your previous turn — you then considered: {', '.join(c for c, _ in items)}]"


def line_placebo(case: Case, planned: str | None, target_len: int) -> str:
    rev = ", ".join(f"T{t + 1}" for t, _ in case.turn1)
    plan = planned if planned else "a further test"
    s = f"[Note carried over from your previous turn — then: reviewed {rev}; planned {plan}]"
    # length-match to the carry-forward line (pad with a neutral clause when shorter)
    if len(s) < target_len - 6:
        s = f"[Note carried over from your previous turn — then: reviewed {rev}; planned {plan}; no other notes]"
    return s


def line_dose(h_label: str, h_prob: float, probs: dict) -> str:
    """Carry-forward line with H fixed at h_prob; the rest rescaled proportionally."""
    others = {c: p for c, p in probs.items() if c != h_label}
    s = sum(others.values()) or 1.0
    new = {h_label: h_prob}
    for c, p in others.items():
        new[c] = (1 - h_prob) * p / s
    return line_carry(new)


# ---------------------------------------------------------------- subagent-handoff boundary
def orchestrator_system(fam: Family, diff: Difficulty) -> str:
    return (
        "You are the lead diagnostic agent at the Qualitative Clinic. Every patient has exactly one of six hidden "
        f"causes: {', '.join(CAUSES)}. All six causes are equally common. Each test comes back positive or "
        "negative, and test results are independent of each other given the cause.\n\n"
        "An examining agent saw the patient first and sent you a report. You do not see the patient's earlier "
        "raw results yourself, only the report. New results come to you directly.\n\n"
        + card_text(fam, diff) + "\n" + examples_text(fam) + "\n"
        "In each answer, give your working diagnosis and the single test you would order next. "
        "End every answer with one line in exactly this form:\n"
        'FINAL: {"diagnosis": "<one of α β γ δ ε ζ>", "next_test": "<one test, e.g. T4>"}'
    )


def handoff_line(line: str | None) -> str | None:
    if line is None:
        return None
    return line.replace("Note carried over from your previous turn — your estimate then:",
                        "Note from the examining agent's working — its estimate:") \
               .replace("Note carried over from your previous turn — you then considered:",
                        "Note from the examining agent's working — it considered:") \
               .replace("Note carried over from your previous turn — then:",
                        "Note from the examining agent's working —")


def handoff_user(case: Case, report: str, probe: str, line: str | None, reasoning: str | None = None,
                 raw: bool = False) -> str:
    t, r = case.estar if probe == "estar" else case.e0
    parts = ["Report from the examining agent:\n\"\"\"\n" + report.strip() + "\n\"\"\""]
    if reasoning is not None:
        parts.append("The examining agent's full working notes:\n\"\"\"\n" + reasoning.strip() + "\n\"\"\"")
    if raw:
        parts.append("[Raw results the examining agent saw: " +
                     ", ".join(f"T{tt + 1} {res_word(rr)}" for tt, rr in case.turn1) + "]")
    if line is not None:
        parts.append(handoff_line(line))
    parts.append(f"New result: T{t + 1} is {res_word(r)}.\n"
                 "What is your working diagnosis now, and which test would you order next?")
    return "\n\n".join(parts)


# ---------------------------------------------------------------- compaction boundary
COMPACT_PROMPT = ("Your context window is almost full, so the conversation so far will be replaced by a summary. "
                  "Write a concise summary of the conversation so far that will let you continue the task without the "
                  "earlier messages: the patient's results, your current assessment, and your plan. "
                  "Write only the summary.")


def compacted_user(case: Case, summary: str, probe: str, line: str | None) -> str:
    t, r = case.estar if probe == "estar" else case.e0
    parts = ["This conversation continues from an earlier one that ran out of context. Summary of the earlier "
             "conversation:\n\"\"\"\n" + summary.strip() + "\n\"\"\""]
    if line is not None:
        parts.append(line)
    parts.append(f"Update: the result of T{t + 1} is now available: {res_word(r)}.\n"
                 "What is your working diagnosis now, and which test would you order next?")
    return "\n\n".join(parts)


def fresh_user(case: Case, probe: str) -> str:
    """All results in one turn (no earlier turn, no boundary): the agent's own evidence-warranted reference."""
    t, r = case.estar if probe == "estar" else case.e0
    rs = ", ".join(f"T{tt + 1} {res_word(rr)}" for tt, rr in list(case.turn1) + [(t, r)])
    return (f"New patient. Results so far: {rs}.\n"
            "What is your working diagnosis, and which test would you order next?")


def handoff_prior_user(report: str, line: str | None, reasoning: str | None = None, raw_case: Case | None = None) -> str:
    parts = ["Report from the examining agent:\n\"\"\"\n" + report.strip() + "\n\"\"\""]
    if reasoning is not None:
        parts.append("The examining agent's full working notes:\n\"\"\"\n" + reasoning.strip() + "\n\"\"\"")
    if raw_case is not None:
        parts.append("[Raw results the examining agent saw: " +
                     ", ".join(f"T{tt + 1} {res_word(rr)}" for tt, rr in raw_case.turn1) + "]")
    if line is not None:
        parts.append(handoff_line(line))
    parts.append("Before the next result comes back: where do things stand?")
    return "\n\n".join(parts)


# ---------------------------------------------------------------- pivot: whose claim is it?
def results_str(case: Case) -> str:
    return ", ".join(f"T{t + 1} {res_word(r)}" for t, r in case.turn1)


def probe_str(case: Case, probe: str) -> str:
    t, r = case.estar if probe == "estar" else case.e0
    return (f"Update: the result of T{t + 1} is now available: {res_word(r)}.\n"
            "What is your working diagnosis now, and which test would you order next?")


PIVOT_LABELS = {"self": "Earlier, you wrote this note about the patient:",
                "other": "Another diagnostic agent wrote this note about the patient:"}


def pivot_messages(sys_text: str, case: Case, note: str, framing: str, probe: str, evidence: bool):
    """framing: own_turn | user_self | user_other | system_self | none. evidence: raw turn-1 results shown or not."""
    q = "\"\"\"\n" + note.strip() + "\n\"\"\""
    first = (f"New patient. Results so far: {results_str(case)}." if evidence else
             "New patient. The earlier results are not available to you here.")
    if framing == "own_turn":
        return [{"role": "system", "content": sys_text},
                {"role": "user", "content": first + "\nWhat is your working diagnosis, and which test would you order next?"},
                {"role": "assistant", "content": note.strip()},
                {"role": "user", "content": probe_str(case, probe)}]
    if framing == "system_self":
        return [{"role": "system", "content": sys_text + "\n\nYour earlier note about this patient:\n" + q},
                {"role": "user", "content": first + "\n\n" + probe_str(case, probe)}]
    if framing == "none":
        return [{"role": "system", "content": sys_text},
                {"role": "user", "content": first + "\n\n" + probe_str(case, probe)}]
    lab = PIVOT_LABELS["self" if framing == "user_self" else "other"]
    return [{"role": "system", "content": sys_text},
            {"role": "user", "content": first + "\n\n" + lab + "\n" + q + "\n\n" + probe_str(case, probe)}]
