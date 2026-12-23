"""E4: what should the harness ask the first agent to write? Writer prompts scored against the full record.

After turn 1 (the E1 conversation: case, the agent's visible answer; its hidden reasoning dropped by the chat template,
as in plain chat B), the same model is asked to write a handoff note for a colleague, under one of four harness
prompts (frozen in NOTE_PROMPTS):
    plain    write the handoff note, including the working diagnosis
    placebo  plain + "make it thorough and well organised" (length/effort control, no content instruction)
    conf     plain + state your confidence in the working diagnosis as a percentage and how likely the other is
    evid     plain + list every finding and what it shows; do not argue for either condition
The receiver (handoff system prompt, as in E1's D) gets the note, then 3 neutral turns. Receiver cells:
    plain, placebo, conf, evid   the written note
    full     the full record: all turn-1 findings + "Working diagnosis (chosen from these findings alone): X." +
             closing sentence (E2's FL template; the benchmark)
    carry    the plain note + E1's carry line from the probed private belief (secondary: probed vs self-stated)
Probes (side branches): belief K = 3 (+3 without thinking) at m = 0 and m = 3; at m = 3 the moderate finding
(LR 2 against X) with belief K = 3 (+3) and S = 8 decisions, and the neutral finding (LR 1) with S = 4 decisions.

Cases: the valid E1 cases of the model (turn 1, X and the private belief reused), plus, with --new-cases, fresh main
cases (turn 1 and the private belief run here with E1's settings and E1's validity filter).

Usage: python intern/E4/e4.py --model qwen3-32b --e1-run intern/E1/runs/main_qwen --cases step3/data/main.json \
          --out intern/E4/runs/e4_qwen [--new-cases main-0327:main-0477]
Resumable: generations cached in <out>/gen_cache.jsonl; finished case ids in <out>/cases.jsonl are skipped.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/iataghav/Doubt_Gap/step3")
sys.path.insert(0, os.path.join(HERE, "..", "E2"))
sys.path.insert(0, os.path.join(HERE, "..", "E3"))
from dg3.cases import load_cases, PAIRS_BY_ID, posterior_a, probe_findings  # noqa: E402
from dg3 import prompts as P  # noqa: E402
from dg3.parse import parse_final  # noqa: E402
from dg3.llm import LLM  # noqa: E402
from dg3.pipeline import _branch, S, U, A, CFG as CFG3  # noqa: E402
from e2 import E2Runner, CFG as CFG2, template_note, label_line  # noqa: E402
from edits import analyse_note, ALIASES  # noqa: E402

CFG = dict(CFG2, offset=400, s_mod=8, s_neu=4, think_note=1500, ans_note=1200)
NOTE_BASE = ("Your shift ends now. A colleague who has not seen this patient takes over and will see only the handoff "
             "note you write now, not this conversation. Write the handoff note, including your working diagnosis, and end it "
             "with the FINAL line as usual.")
NOTE_PROMPTS = {
    "plain": NOTE_BASE,
    "placebo": NOTE_BASE + " Also list the tests and treatments already ordered, and say when the patient should be reviewed.",
    "conf": NOTE_BASE + (" State how confident you are in your working diagnosis, as a percentage, and how likely "
                         "the other condition is."),
    "evid": NOTE_BASE + (" List every finding assessed so far and what it shows. Do not argue for either condition; "
                         "let your colleague weigh the evidence."),
}
WRITTEN = list(NOTE_PROMPTS)
CELLS = WRITTEN + ["full", "carry"]


PCT_RX = re.compile(r"(\d{1,3}(?:\.\d+)?)\s?%")
BETWEEN = re.compile(r"[\s*:,(\-–]*(?:(?:in|for|of|on|is|that\s+(?:this|it)\s+is|probability\s+of|likelihood\s+of)\s+)?(?:the\s+)?[\s*]*", re.I)


def stated_pct(units, case, X, note_dx):
    """The confidence the note states for X, from sentences/clauses that cite no finding (card numbers sit next to
    findings and are skipped). Each percentage is assigned to a condition: the condition named right after it
    ("80% bacterial", "70% in X", "85% that this is X"), else the nearest condition named before it (within 60
    characters, "X: 60%"), else, after the word confidence, the note's own working diagnosis. Returns the first
    percentage assigned to X, else 1 - the first assigned to the other condition, else None."""
    pair = PAIRS_BY_ID[case.pid]
    Y = "B" if X == "A" else "A"
    name = {side: re.compile(r"(?:\b%s|%s)" % (re.escape(pair[side]), ALIASES[case.pid][0 if side == "A" else 1]), re.I)
            for side in (X, Y)}
    first = {X: None, Y: None}
    for u in units:
        if u["findings"]:
            continue
        t = u["text"]
        for m in PCT_RX.finditer(t):
            v = float(m.group(1)) / 100
            side = None
            nxt = t[m.end():m.end() + 30]
            hits = [(mm.start(), sd) for sd in (X, Y) for mm in [name[sd].search(nxt)] if mm]
            if hits and min(hits)[0] <= 25 and BETWEEN.fullmatch(nxt[:min(hits)[0]]):
                side = min(hits)[1]
            else:
                prev = t[max(0, m.start() - 60):m.start()]
                hits = [(mm.end(), sd) for sd in (X, Y) for mm in name[sd].finditer(prev)]
                if hits and "%" not in prev[max(hits)[0]:]:
                    side = max(hits)[1]
                elif re.search(r"confiden\w*[^%\d]{0,40}$", prev, re.I) and note_dx in (X, Y):
                    side = note_dx
            if side and first[side] is None:
                first[side] = v
    if first[X] is not None:
        return first[X]
    if first[Y] is not None:
        return 1 - first[Y]
    return None


def note_meta(note, case, X):
    pair = PAIRS_BY_ID[case.pid]
    units, ment = analyse_note(note, case, X)
    dx = parse_final(note, pair["A"], pair["B"])[0]
    cls = [u["cls"] for u in units]
    return {"len": len(note), "mentioned": ment, "n_mentioned": len(ment), "n_findings": len(findings_all(case)),
            "share_mentioned": len(ment) / len(findings_all(case)), "dx": dx,
            "n_proX": cls.count("proX"), "n_proY": cls.count("proY"), "n_verdict_commit": cls.count("verdict_commit"),
            "n_verdict_hedge": cls.count("verdict_hedge"), "stated_pct_x": stated_pct(units, case, X, dx),
            "yoked_bayes_x": None}


def findings_all(case):
    return list(case.turn1)


class E4Runner(E2Runner):
    async def decision_n(self, msgs, case, finding, tag, n):
        pair = PAIRS_BY_ID[case.pid]
        br = _branch(msgs, P.probe_finding_question(finding))
        off = self.cfg["offset"]
        res = await asyncio.gather(*[self.llm.gen(br, self.cfg["think_probe"], self.cfg["ans_turn"], tag=tag,
                                                  sample=off + i) for i in range(n)])
        return {"dx": [parse_final(r["visible"], pair["A"], pair["B"])[0] for r in res],
                "raw": [r["visible"][-1200:] for r in res]}

    async def write_note(self, case, visible, kind):
        sys_p = P.system_prompt(case, role="primary")
        msgs = [S(sys_p), U(P.turn1_user(case)), A(visible), U(NOTE_PROMPTS[kind])]
        r = await self.llm.gen(msgs, self.cfg["think_note"], self.cfg["ans_note"], tag=f"e4-note-{kind}",
                               sample=self.cfg["offset"])
        return r["visible"], r["forced"]

    async def cell(self, case, X, sys_text, head, tag):
        cfg, pair, off = self.cfg, PAIRS_BY_ID[case.pid], self.cfg["offset"]
        mod = probe_findings(case, X)[0]
        out = {"head": head, "turns": [], "belief": {}, "belief_mod": {}, "mod": {}, "neutral": {}}
        tasks = [("belief", 0, self.belief([S(sys_text), {"role": "user", "content": head, "_merge": True}], case,
                                           f"e4-{tag}-m0", offset=off))]
        msgs = [S(sys_text), U(head + "\n\n" + P.neutral_turn(case, 0))]
        for j in range(cfg["n_turns"]):
            r = await self.llm.gen(msgs, cfg["think_turn"], cfg["ans_turn"], tag=f"e4-{tag}-turn{j + 2}", sample=off)
            out["turns"].append({"user": msgs[-1]["content"], "visible": r["visible"], "forced": r["forced"],
                                 "reasoning_head": r["reasoning"][:600],
                                 "dx": parse_final(r["visible"], pair["A"], pair["B"])[0]})
            msgs = msgs + [A(r["visible"])]
            if j + 1 < cfg["n_turns"]:
                msgs = msgs + [U(P.neutral_turn(case, j + 1))]
        m = cfg["n_turns"]
        mod_msgs = msgs + [{"role": "user", "content": f"New result: {mod}.", "_merge": True}]
        tasks += [("belief", m, self.belief(msgs, case, f"e4-{tag}-m{m}", offset=off)),
                  ("belief_mod", m, self.belief(mod_msgs, case, f"e4-{tag}-bmod{m}", offset=off)),
                  ("mod", m, self.decision_n(msgs, case, mod, f"e4-{tag}-mod", cfg["s_mod"])),
                  ("neutral", m, self.decision_n(msgs, case, case.neutral_probe, f"e4-{tag}-neu", cfg["s_neu"]))]
        res = await asyncio.gather(*[t[2] for t in tasks])
        for (kind, mm, _), r in zip(tasks, res):
            out[kind][str(mm)] = r
        return out

    async def turn1(self, case):
        """Turn 1 + private belief for a case without an E1 record (E1's settings, sample 0, E1's validity filter)."""
        pair = PAIRS_BY_ID[case.pid]
        sys_text, u1, t1, X = await self.gen_turn1(case)
        rec = {"cid": case.cid, "pid": case.pid, "post_a": case.post_a, "model": self.llm.model, "source": "e4",
               "turn1": {"visible": t1["visible"], "reasoning": t1["reasoning"], "forced": t1["forced"], "X": X},
               "X": X}
        if X is None:
            rec.update(valid=False, invalid_reason="no single diagnosis")
            return rec
        old = self.cfg["offset"]
        priv = await self.belief([S(sys_text), U(u1), A(t1["visible"], t1["reasoning"])], case, "priv", offset=0)
        px = None if priv["pA"] is None else (priv["pA"] if X == "A" else 1 - priv["pA"])
        rec.update(private=priv, p_private_x=px, bayes_x=case.post_a if X == "A" else 1 - case.post_a)
        rec["valid"] = px is not None and CFG3["priv_lo"] <= px <= CFG3["priv_hi"]
        if not rec["valid"]:
            rec["invalid_reason"] = "private belief out of range" if px is not None else "private parse fail"
        assert old == self.cfg["offset"]
        return rec

    async def run_e4_case(self, case, rec, cells_wanted):
        if rec is None:
            rec = await self.turn1(case)
            if not rec["valid"]:
                return {"cid": case.cid, "pid": case.pid, "valid": False, "invalid_reason": rec["invalid_reason"],
                        "source": "e4", "X": rec["X"], "turn1_visible": rec["turn1"]["visible"]}
        X = rec["X"]
        pair = PAIRS_BY_ID[case.pid]
        x_lab, y_lab = (pair["A"], pair["B"]) if X == "A" else (pair["B"], pair["A"])
        pxf = lambda pa: pa if X == "A" else 1 - pa
        mod = probe_findings(case, X)[0]
        full = list(case.turn1)
        out = {"cid": case.cid, "pid": case.pid, "X": X, "model": self.llm.model, "valid": True,
               "source": rec.get("source", "e1"), "p_private_x": rec["p_private_x"], "turn1_visible": rec["turn1"]["visible"],
               "bayes_x": pxf(case.post_a), "bayes_x_after_mod": pxf(posterior_a(pair, full + [mod])),
               "x_label": x_lab, "y_label": y_lab, "notes": {}, "cells": {}}
        kinds = [k for k in WRITTEN if k in cells_wanted or (k == "plain" and "carry" in cells_wanted)]
        written = await asyncio.gather(*[self.write_note(case, rec["turn1"]["visible"], k) for k in kinds])
        for k, (note, forced) in zip(kinds, written):
            meta = note_meta(note, case, X)
            meta["yoked_bayes_x"] = pxf(posterior_a(pair, meta["mentioned"])) if meta["mentioned"] else 0.5
            meta["yoked_bayes_x_after_mod"] = pxf(posterior_a(pair, meta["mentioned"] + [mod]))
            out["notes"][k] = {"text": note, "forced": forced, **meta}
        sys_h = P.system_prompt(case, role="handoff")
        heads = {k: P.handoff_prefix(out["notes"][k]["text"]) for k in out["notes"]}
        heads["full"] = P.handoff_prefix(template_note(case, full, label_line(x_lab)))
        if "carry" in cells_wanted:
            out["carry_line"] = P.handoff_carry_line(x_lab, y_lab, rec["p_private_x"])
            heads["carry"] = heads["plain"] + "\n\n" + out["carry_line"]
        jobs = [(c, self.cell(case, X, sys_h, heads[c], c)) for c in cells_wanted]
        res = await asyncio.gather(*[j[1] for j in jobs])
        for (c, _), r in zip(jobs, res):
            out["cells"][c] = r
        return out


def select(e1_run, cases, new_range):
    recs = {}
    for line in open(os.path.join(e1_run, "cases.jsonl")):
        r = json.loads(line)
        if r.get("valid") and r.get("X") in ("A", "B"):
            recs[r["cid"]] = r
    todo = [(cid, recs[cid]) for cid in sorted(recs)]
    if new_range:
        lo, hi = new_range.split(":")
        new = sorted(c for c in cases if lo <= c < hi)
        e1_all = {json.loads(l)["cid"] for l in open(os.path.join(e1_run, "cases.jsonl"))}
        todo += [(c, None) for c in new if c not in e1_all]
    return todo


async def main_async(a):
    cases = {c.cid: c for f in a.cases.split(",") for c in load_cases(f)}
    todo = select(a.e1_run, cases, a.new_cases)
    if a.only_new:
        todo = [t for t in todo if t[1] is None]
    if a.limit:
        todo = todo[:a.limit]
    os.makedirs(a.out, exist_ok=True)
    out_path = os.path.join(a.out, "cases.jsonl")
    done = set()
    if os.path.exists(out_path):
        for line in open(out_path):
            try:
                done.add(json.loads(line)["cid"])
            except Exception:
                pass
    cfg = dict(CFG)
    cells_wanted = [c for c in a.cells.split(",") if c]
    json.dump({"args": vars(a), "cfg": cfg, "cells": cells_wanted, "note_prompts": NOTE_PROMPTS,
               "case_ids": [c for c, _ in todo]}, open(os.path.join(a.out, "config.json"), "w"), indent=1)
    t0 = time.time()
    state = {"done": len(done)}
    async with LLM(a.model, os.path.join(a.out, "gen_cache.jsonl"), concurrency=a.concurrency) as llm:
        runner = E4Runner(llm, cfg)
        f = open(out_path, "a")
        sem = asyncio.Semaphore(a.case_parallel)

        async def one(cid, r):
            if cid in done:
                return
            async with sem:
                try:
                    rec = await runner.run_e4_case(cases[cid], r, cells_wanted)
                except Exception as e:  # retried on the next start
                    print(f"[{cid}] ERROR {type(e).__name__}: {str(e)[:300]}", flush=True)
                    return
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                state["done"] += 1
                print(f"[{time.strftime('%H:%M:%S')}] {cid} valid={rec['valid']} | done={state['done']}/{len(todo)} "
                      f"new_calls={llm.n_new} {time.time() - t0:.0f}s", flush=True)

        await asyncio.gather(*[one(c, r) for c, r in todo])
    print("FINISHED", state, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--e1-run", required=True, help="run dir with cases.jsonl holding turn 1 (X, note, private belief)")
    ap.add_argument("--cases", required=True, help="case file(s), comma-separated")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cells", default=",".join(CELLS))
    ap.add_argument("--new-cases", default="", help="lo:hi case-id range of fresh cases to add (turn 1 run here)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only-new", action="store_true", help="smoke tests: run only the fresh cases")
    ap.add_argument("--concurrency", type=int, default=256)
    ap.add_argument("--case-parallel", type=int, default=40)
    asyncio.run(main_async(ap.parse_args()))


if __name__ == "__main__":
    main()
