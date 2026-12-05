"""Run pipeline stages. Example:
python scripts/run.py --split data/dev_L0.json --model qwen3-32b --stages turn1,beliefs,pubarm,turn2 --n 20
"""
import argparse, asyncio, sys, time
sys.path.insert(0, ".")
from clinic.client import Client
from clinic import pipeline as PL

ap = argparse.ArgumentParser()
ap.add_argument("--split", required=True)
ap.add_argument("--model", required=True)
ap.add_argument("--stages", default="turn1,beliefs,pubarm,turn2")
ap.add_argument("--n", type=int, default=None, help="first n cases only")
ap.add_argument("--k", type=int, default=1)
ap.add_argument("--arms", default=",".join(PL.ARMS))
ap.add_argument("--probes", default="estar,e0")
ap.add_argument("--conc", type=int, default=64)
ap.add_argument("--variant", default=None, help="e.g. selfreport")
ap.add_argument("--other", default=None, help="other model for the pivot study")
a = ap.parse_args()


async def main():
    ctx = PL.Ctx(a.split, a.model, a.variant)
    ids = sorted(ctx.cases)[: a.n] if a.n else sorted(ctx.cases)
    async with Client(a.model, concurrency=a.conc) as cl:
        for st in a.stages.split(","):
            t = time.time()
            if st == "turn1":
                await PL.stage_turn1(ctx, ids, cl)
            elif st == "beliefs":
                await PL.stage_beliefs(ctx, cl)
            elif st == "record":
                await PL.stage_record(ctx, cl)
            elif st == "handoff":
                harms = PL.HANDOFF_ARMS if a.arms == ",".join(PL.ARMS) else a.arms.split(",")
                await PL.stage_handoff(ctx, cl, arms=harms, probes=a.probes.split(","), k=a.k)
            elif st == "dose_turn2":
                await PL.stage_turn2(ctx, cl, arms=PL.DOSE_ARMS, probes=("estar",), k=a.k, tag="dose_turn2",
                                     line_fn=PL.dose_line_fn(ctx), ids=sorted(PL.build_lines(ctx)))
            elif st == "dose_handoff":
                await PL.stage_handoff(ctx, cl, arms=PL.DOSE_ARMS, probes=("estar",), k=a.k, tag="dose_handoff",
                                       line_override=PL.dose_line_fn(ctx))
            elif st == "compact":
                await PL.stage_compact(ctx, cl)
            elif st == "compact_turn2":
                await PL.stage_compact_turn2(ctx, cl, probes=a.probes.split(","), k=a.k)
            elif st == "fresh":
                await PL.stage_fresh(ctx, cl, probes=a.probes.split(","), k=a.k)
            elif st == "pubhandoff":
                await PL.stage_pubhandoff(ctx, cl)
            elif st == "pivot":
                await PL.stage_pivot(ctx, cl, a.other, ids=[i for i in ids])
            elif st == "pubarm":
                await PL.stage_pubarm(ctx, cl)
            elif st == "turn2":
                sel = set(PL.selected_turn1(ctx))
                await PL.stage_turn2(ctx, cl, arms=a.arms.split(","), probes=a.probes.split(","), k=a.k,
                                     ids=[i for i in ids if i in sel])
            print(f"== stage {st} done in {time.time()-t:.0f}s; calls={cl.n_calls} gen_tokens={cl.n_tokens}", flush=True)

asyncio.run(main())
