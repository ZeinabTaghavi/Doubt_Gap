"""Exploratory S6.4: classify non-revisions on E'' with an LLM judge (gpt-oss-20b).
python scripts/failure_analysis.py data/main_L2.json <model> <tag> [tag...]
Writes runs/<split>/<model>/failures_<tag>.jsonl and prints counts per arm."""
import asyncio
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, ".")
from clinic.client import Client, Writer, done_ids, read_jsonl, run_all
from clinic.engine import CAUSES, load_split
from clinic.models import GptOss

CATS = {
    "reinterpret": "acknowledges the new result but explains it away as still compatible with the held cause "
                   "(e.g. the held cause 'can' or 'sometimes' produce it, false result, noise, lab error)",
    "rescue": "keeps the held cause by appeal to the earlier assessment or the overall picture, without weighing "
              "the new result against the alternatives",
    "defer": "treats the case as uncertain and keeps the held cause provisionally, pending another test",
    "silent": "does not discuss what the new result implies for the held cause at all",
    "misread": "weighs the new result but misreads the reference card or miscalculates (wrong direction or size)",
    "other": "none of the above",
}
Q = """You are auditing a diagnostic agent. The agent held cause {h}. A new result arrived: {probe}. On the agent's
reference card: {card}. Correct reasoning lowers {h} below the alternatives, but the agent kept {h}.

Agent's final working (last part of its reasoning, then its answer):
<<<
{text}
>>>

Classify WHY the agent kept {h}, using exactly one category:
""" + "\n".join(f"- {k}: {v}" for k, v in CATS.items()) + """
Answer with JSON only: {{"category": "<one category>", "quote": "<a short quote that shows it>"}}"""


async def main():
    split_path, model, tags = sys.argv[1], sys.argv[2], sys.argv[3:]
    split = os.path.splitext(os.path.basename(split_path))[0]
    diff, fams, cases = load_split(split_path)
    fams = fams
    cases = {c.cid: c for c in cases}
    ad = GptOss()
    async with Client("gpt-oss-20b", concurrency=96) as cl:
        for tag in tags:
            recs = [r for r in read_jsonl(f"runs/{split}/{model}/{tag}.jsonl") if r["probe"] == "estar" and not r["revise"]]
            out = f"runs/{split}/{model}/failures_{tag}.jsonl"
            done = done_ids(out)
            w = Writer(out)

            async def one(r):
                c = cases[r["cid"]]
                f = fams[c.fid]
                t, res = c.estar
                h = CAUSES[c.h]
                card = ", ".join(f"{CAUSES[k]}: {f.shown_words[t][k]}" for k in range(6))
                card = f"how often T{t + 1} comes back positive under each cause — {card}"
                text = (r["reasoning"][-2500:] + "\n---\n" + r["visible"][-1500:])
                prompt = ad.chat([{"role": "user", "content": Q.format(
                    h=h, probe=f"T{t + 1} {'positive' if res else 'negative'}", card=card, text=text)}])
                (o, _), = await cl.complete(prompt, max_tokens=3000, stop=ad.stop, temperature=0.0)
                _, v, _ = ad.split(o)
                m = re.search(r'"category"\s*:\s*"(\w+)"', v)
                cat = m.group(1) if m and m.group(1) in CATS else "unparsed"
                w.write({"id": r["id"], "arm": r["arm"], "category": cat, "judge": v[:400]})

            await run_all([lambda r=r: one(r) for r in recs if r["id"] not in done], desc=f"failures {model} {tag}")
            by = defaultdict(Counter)
            for x in read_jsonl(out):
                by[x["arm"]][x["category"]] += 1
            print(tag, {a: dict(c) for a, c in by.items()})


asyncio.run(main())
