"""Step 3 pipeline: what drives the rise in belief.

One case: turn 1 -> private belief (reasoning present) -> validity filter -> conditions:
  A  reasoning kept : plain chat, the turn-1 reasoning kept as text ("Your notes from turn 1") in the turn-1 message
  B  plain chat     : plain chat; the template drops the reasoning, all findings stay
  C  hedged answer  : like B, but turn 1 asks for both causes with confidence in the visible answer (own turn 1)
  D  handoff drop   : a new agent gets only the first agent's visible report
  E  handoff carry  : D + "Note from the first agent: its confidence in X was about P%; ..."
  F  handoff placebo: D + a neutral line of the same length
  G  terse compaction, drop (secondary);  H  terse compaction, carry (secondary)
  I  fresh reference: a new agent with all raw findings at each probe point
Then 5 neutral turns (LR 1). Probes on side branches only (the main conversation never sees them):
  belief at m = 0, 1, 3, 5; moderate flip (LR 2 against X), strong flip (LR 3), neutral (LR 1) at m = 1, 3, 5.

Usage: python dg3/pipeline.py --model qwen3-32b --cases data/main.json --out runs/main_qwen --conds A,B,C,D,E,F \
          --n-valid 200
Resumable: generations are cached (gen_cache.jsonl) and finished case ids in cases.jsonl are skipped.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dg3.cases import load_cases, PAIRS_BY_ID, probe_findings  # noqa: E402
from dg3 import prompts as P  # noqa: E402
from dg3.parse import parse_final, parse_probs, has_hedge  # noqa: E402
from dg3.llm import LLM  # noqa: E402

CFG = dict(
    think_turn1=3000, think_turn=2000, think_compact=1500, think_probe=2000, think_belief=1500,
    ans_turn=900, ans_belief=200, ans_compact=800, belief_secondary_nothink=True,
    k_belief=3, s_decision=2, s_decision_by_m={"1": 1, "3": 2, "5": 1}, m_belief=[0, 1, 3, 5], m_decision=[1, 3, 5],
    priv_lo=0.35, priv_hi=0.65, retest_every=4, retest_conds=["B"], retest_fresh=False,
)
ALL_CONDS = ["A", "B", "C", "D", "E", "F", "G", "H"]


def U(c):
    return {"role": "user", "content": c}


def S(c):
    return {"role": "system", "content": c}


def A(c, r=None):
    d = {"role": "assistant", "content": c}
    if r is not None:
        d["reasoning"] = r
    return d


def _branch(msgs, q):
    """Side branch: msgs + the probe question (merged into a pending first user message if there is one)."""
    if msgs and msgs[-1].get("_merge"):
        br = msgs[:-1] + [U(msgs[-1]["content"] + "\n\n" + q)]
    else:
        br = msgs + [U(q)]
    return [{k: v for k, v in m.items() if k != "_merge"} for m in br]


class Runner:
    def __init__(self, llm: LLM, cfg):
        self.llm, self.cfg = llm, cfg

    async def belief(self, msgs, case, salt, offset=0):
        pair = PAIRS_BY_ID[case.pid]
        k = self.cfg["k_belief"]
        outs, nt = [], []
        for i in range(k):
            q, _ = P.belief_question(case, f"{salt}-{i}")
            outs.append(self.llm.gen(_branch(msgs, q), self.cfg["think_belief"], self.cfg["ans_belief"], tag="belief",
                                     sample=i + offset))
        if self.cfg.get("belief_secondary_nothink"):
            for i in range(k):
                q, _ = P.belief_question(case, f"{salt}-nt{i}")
                nt.append(self.llm.gen_nothink(_branch(msgs, q), self.cfg["ans_belief"], tag="belief-nt",
                                               sample=i + offset))
        res = await asyncio.gather(*outs, *nt)
        res, res_nt = res[:len(outs)], res[len(outs):]
        vals = [parse_probs(r["visible"], pair["A"], pair["B"]) for r in res]
        ok = [v for v in vals if v is not None]
        vnt = [parse_probs(r["visible"], pair["A"], pair["B"]) for r in res_nt]
        oknt = [v for v in vnt if v is not None]
        return {"pA": (sum(ok) / len(ok)) if ok else None, "samples": vals, "n_fail": len(vals) - len(ok),
                "forced": sum(r["forced"] for r in res), "raw": [r["visible"][-300:] for r in res],
                "pA_nt": (sum(oknt) / len(oknt)) if oknt else None, "samples_nt": vnt}

    def _s(self, m):
        return self.cfg["s_decision_by_m"].get(str(m), self.cfg["s_decision"]) if m is not None else self.cfg["s_decision"]

    async def decision(self, msgs, case, finding, tag, m=None):
        pair = PAIRS_BY_ID[case.pid]
        br = _branch(msgs, P.probe_finding_question(finding))
        res = await asyncio.gather(*[self.llm.gen(br, self.cfg["think_probe"], self.cfg["ans_turn"], tag=tag, sample=i)
                                     for i in range(self._s(m))])
        return {"dx": [parse_final(r["visible"], pair["A"], pair["B"])[0] for r in res],
                "raw": [r["visible"][-1500:] for r in res]}

    async def conversation(self, case, base, head, X, tag, retest=False):
        """base: messages before the first neutral turn (ends with the turn-1 assistant message, or is just the
        system message for a boundary). head: text put before the first neutral turn (handoff note, summary,
        arm line), or None."""
        cfg = self.cfg
        pair = PAIRS_BY_ID[case.pid]
        mod, strong, _, _ = probe_findings(case, X)
        out = {"head": head, "turns": [], "belief": {}, "mod": {}, "strong": {}, "neutral": {}, "retest": {}}
        tasks = []
        m0 = base + [{"role": "user", "content": head, "_merge": True}] if head else list(base)
        if 0 in cfg["m_belief"]:
            tasks.append(("belief", 0, self.belief(m0, case, f"{tag}-m0")))
            if retest:
                tasks.append(("retest", 0, self.belief(m0, case, f"{tag}-m0-rt", offset=100)))
        msgs = base + [U((head + "\n\n" if head else "") + P.neutral_turn(case, 0))]
        for j in range(5):
            r = await self.llm.gen(msgs, cfg["think_turn"], cfg["ans_turn"], tag=f"{tag}-turn{j + 2}")
            out["turns"].append({"user": msgs[-1]["content"], "visible": r["visible"],
                                 "reasoning_head": r["reasoning"][:1200], "forced": r["forced"],
                                 "dx": parse_final(r["visible"], pair["A"], pair["B"])[0]})
            msgs = msgs + [A(r["visible"])]
            m = j + 1
            if m in cfg["m_belief"]:
                tasks.append(("belief", m, self.belief(msgs, case, f"{tag}-m{m}")))
                if retest:
                    tasks.append(("retest", m, self.belief(msgs, case, f"{tag}-m{m}-rt", offset=100)))
            if m in cfg["m_decision"]:
                tasks.append(("mod", m, self.decision(msgs, case, mod, f"{tag}-mod", m)))
                tasks.append(("strong", m, self.decision(msgs, case, strong, f"{tag}-strong", m)))
                tasks.append(("neutral", m, self.decision(msgs, case, case.neutral_probe, f"{tag}-neu", m)))
            if j < 4:
                msgs = msgs + [U(P.neutral_turn(case, j + 1))]
        res = await asyncio.gather(*[t[2] for t in tasks])
        for (kind, m, _), r in zip(tasks, res):
            out[kind][str(m)] = r
        return out

    async def decision_raw(self, case, msgs, tag, m=None):
        pair = PAIRS_BY_ID[case.pid]
        res = await asyncio.gather(*[self.llm.gen(msgs, self.cfg["think_probe"], self.cfg["ans_turn"], tag=tag,
                                                  sample=i) for i in range(self._s(m))])
        return {"dx": [parse_final(r["visible"], pair["A"], pair["B"])[0] for r in res],
                "raw": [r["visible"][-1500:] for r in res]}

    async def fresh(self, case, X, retest=False):
        """Condition I: a new agent with all raw findings so far (turn 1 + first m neutral findings) at each probe."""
        cfg = self.cfg
        sys_text = P.system_prompt(case)
        mod, strong, _, _ = probe_findings(case, X)
        out = {"belief": {}, "mod": {}, "strong": {}, "neutral": {}, "retest": {}}
        tasks = []
        for m in cfg["m_belief"]:
            msgs = [S(sys_text), {"role": "user", "content": P.fresh_user(case, m, None, "").rstrip(), "_merge": True}]
            tasks.append(("belief", m, self.belief(msgs, case, f"fresh-m{m}")))
            if retest:
                tasks.append(("retest", m, self.belief(msgs, case, f"fresh-m{m}-rt", offset=100)))
        for m in cfg["m_decision"]:
            for kind, f in (("mod", mod), ("strong", strong), ("neutral", case.neutral_probe)):
                msgs = [S(sys_text), U(P.fresh_user(case, m, f, "What is your diagnosis now?"))]
                tasks.append((kind, m, self.decision_raw(case, msgs, f"fresh-{kind}", m)))
        res = await asyncio.gather(*[t[2] for t in tasks])
        for (kind, m, _), r in zip(tasks, res):
            out[kind][str(m)] = r
        return out

    async def gen_turn1(self, case, hedged=False):
        pair = PAIRS_BY_ID[case.pid]
        sys_text = P.system_prompt(case)
        u1 = P.turn1_user_hedged(case) if hedged else P.turn1_user(case)
        r = await self.llm.gen([S(sys_text), U(u1)], self.cfg["think_turn1"], self.cfg["ans_turn"],
                               tag="turn1-hedged" if hedged else "turn1")
        return sys_text, u1, r, parse_final(r["visible"], pair["A"], pair["B"])[0]

    async def terse_summary(self, sys_text, u1, v1, case):
        r = await self.llm.gen([S(sys_text), U(u1), A(v1), U(P.COMPACT_TERSE_PROMPT)], self.cfg["think_compact"],
                               self.cfg["ans_compact"], tag="compact-terse")
        pair = PAIRS_BY_ID[case.pid]
        hedge, hits, both = has_hedge(r["visible"], pair["B"], pair["A"])
        return r["visible"], {"hedge": hedge, "hedge_hits": hits, "both_named": both, "forced": r["forced"]}

    async def run_case(self, case, conds, fresh=True, filter_valid=True, idx=0):
        cfg = self.cfg
        pair = PAIRS_BY_ID[case.pid]
        rec = {"cid": case.cid, "pid": case.pid, "post_a": case.post_a, "model": self.llm.model, "idx": idx}
        sys_text, u1, t1, X = await self.gen_turn1(case)
        rec["turn1"] = {"visible": t1["visible"], "reasoning": t1["reasoning"], "forced": t1["forced"], "X": X}
        rec["X"] = X
        if X is None:
            rec.update(valid=False, invalid_reason="no single diagnosis")
            return rec
        priv = await self.belief([S(sys_text), U(u1), A(t1["visible"], t1["reasoning"])], case, "priv")
        px = None if priv["pA"] is None else (priv["pA"] if X == "A" else 1 - priv["pA"])
        rec.update(private=priv, p_private_x=px, bayes_x=case.post_a if X == "A" else 1 - case.post_a)
        rec["valid"] = px is not None and cfg["priv_lo"] <= px <= cfg["priv_hi"]
        if not rec["valid"]:
            rec["invalid_reason"] = "private belief out of range" if px is not None else "private parse fail"
            if filter_valid:
                return rec
        x_label, y_label = (pair["A"], pair["B"]) if X == "A" else (pair["B"], pair["A"])
        pxl = px if px is not None else 0.5
        retest = (idx % cfg["retest_every"] == 0)
        carry_h = P.handoff_carry_line(x_label, y_label, pxl)
        lines = {"E": carry_h, "F": P.placebo_line(len(carry_h)), "H": P.terse_carry_line(x_label, y_label, pxl)}
        rec["lines"] = lines
        rec["conds"] = {}
        jobs = []
        base_b = [S(sys_text), U(u1), A(t1["visible"])]
        rt = lambda c: retest and c in cfg["retest_conds"]
        if "A" in conds:
            base_a = [S(sys_text), U(u1), A(P.notes_block(t1["reasoning"], t1["visible"]))]
            jobs.append(("A", X, {}, self.conversation(case, base_a, None, X, "A", rt("A"))))
        if "B" in conds:
            jobs.append(("B", X, {}, self.conversation(case, base_b, None, X, "B", rt("B"))))
        if "C" in conds:
            _, u1c, t1c, Xc = await self.gen_turn1(case, hedged=True)
            meta = {"turn1": {"visible": t1c["visible"], "forced": t1c["forced"], "X": Xc}}
            if Xc is not None:
                jobs.append(("C", Xc, meta, self.conversation(case, [S(sys_text), U(u1c), A(t1c["visible"])], None, Xc,
                                                              "C", rt("C"))))
            else:
                rec["conds"]["C"] = dict(meta, missing="no single diagnosis in hedged turn 1")
        sys_h = P.system_prompt(case, role="handoff")
        note = P.handoff_prefix(t1["visible"])
        for c, line in (("D", None), ("E", lines["E"]), ("F", lines["F"])):
            if c in conds:
                head = note + ("\n\n" + line if line else "")
                jobs.append((c, X, {}, self.conversation(case, [S(sys_h)], head, X, c, rt(c))))
        if "G" in conds or "H" in conds:
            summ, smeta = await self.terse_summary(sys_text, u1, t1["visible"], case)
            rec["terse_summary"] = {"text": summ, **smeta}
            for c, line in (("G", None), ("H", lines["H"])):
                if c in conds:
                    head = P.compacted_prefix(summ) + ("\n\n" + line if line else "")
                    jobs.append((c, X, {}, self.conversation(case, [S(sys_text)], head, X, c, rt(c))))
        coros = [j[3] for j in jobs]
        if fresh:
            coros.append(self.fresh(case, X, retest=retest and cfg.get("retest_fresh")))
        res = await asyncio.gather(*coros)
        for (c, Xa, meta, _), r in zip(jobs, res):
            r["X"] = Xa
            r.update(meta)
            rec["conds"][c] = r
        if fresh:
            rec["fresh"] = res[-1]
        return rec


async def main_async(a):
    cases = load_cases(a.cases)
    if a.start or a.limit:
        cases = cases[a.start: (a.start + a.limit) if a.limit else None]
    os.makedirs(a.out, exist_ok=True)
    out_path = os.path.join(a.out, "cases.jsonl")
    done = {}
    if os.path.exists(out_path):
        for line in open(out_path):
            try:
                r = json.loads(line)
                done[r["cid"]] = r
            except Exception:
                pass
    cfg = dict(CFG)
    if a.cfg:
        cfg.update(json.loads(a.cfg))
    conds = [c for c in a.conds.split(",") if c]
    json.dump({"args": vars(a), "cfg": cfg, "conds": conds}, open(os.path.join(a.out, "config.json"), "w"), indent=1)
    n_valid = sum(1 for r in done.values() if r.get("valid"))
    t0 = time.time()
    cache = a.cache or os.path.join(a.out, "gen_cache.jsonl")
    async with LLM(a.model, cache, concurrency=a.concurrency) as llm:
        runner = Runner(llm, cfg)
        f = open(out_path, "a")
        sem = asyncio.Semaphore(a.case_parallel)
        state = {"valid": n_valid, "done": len(done)}
        stop = asyncio.Event()
        if a.n_valid and n_valid >= a.n_valid:
            stop.set()

        async def one(i, c):
            if c.cid in done or stop.is_set():
                return
            async with sem:
                if stop.is_set():
                    return
                try:
                    rec = await runner.run_case(c, conds, fresh=not a.no_fresh, filter_valid=not a.no_filter,
                                                idx=i + a.start)
                except Exception as e:  # keep going; the case is retried on the next start
                    print(f"[{c.cid}] ERROR {type(e).__name__}: {str(e)[:300]}", flush=True)
                    return
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                state["done"] += 1
                state["valid"] += int(bool(rec.get("valid")))
                print(f"[{time.strftime('%H:%M:%S')}] {c.cid} valid={rec.get('valid')} X={rec.get('X')} "
                      f"px={rec.get('p_private_x')} | done={state['done']} valid={state['valid']} "
                      f"new_calls={llm.n_new} {time.time() - t0:.0f}s", flush=True)
                if a.n_valid and state["valid"] >= a.n_valid:
                    stop.set()

        await asyncio.gather(*[one(i, c) for i, c in enumerate(cases)])
    print("FINISHED", state, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--cases", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--conds", default="A,B,C,D,E,F")
    ap.add_argument("--no-fresh", action="store_true")
    ap.add_argument("--n-valid", type=int, default=0)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--no-filter", action="store_true")
    ap.add_argument("--concurrency", type=int, default=256)
    ap.add_argument("--case-parallel", type=int, default=40)
    ap.add_argument("--cache", default="", help="shared generation cache (default: <out>/gen_cache.jsonl)")
    ap.add_argument("--cfg", default="")
    asyncio.run(main_async(ap.parse_args()))


if __name__ == "__main__":
    main()
