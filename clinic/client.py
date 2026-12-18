"""Async raw-completion client for vLLM OpenAI-compatible servers + resumable JSONL helpers."""
from __future__ import annotations

import asyncio
import json
import os
import random
import time

import aiohttp

PORTS = {"qwen3-32b": [8100], "gpt-oss-20b": [8200]}
if os.environ.get("DG_PORTS"):  # e.g. 'qwen3-32b=8100,8101;gpt-oss-20b=8200'
    for part in os.environ["DG_PORTS"].split(";"):
        k, v = part.split("=")
        PORTS[k] = [int(x) for x in v.split(",")]


class Client:
    def __init__(self, model: str, concurrency: int = 64, timeout: int = 3600):
        self.model = model
        self.sem = asyncio.Semaphore(concurrency)
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self.session = None
        self.n_calls = 0
        self.n_tokens = 0
        self._rr = 0

    async def __aenter__(self):
        self.session = aiohttp.ClientSession(timeout=self.timeout, connector=aiohttp.TCPConnector(limit=0))
        return self

    async def __aexit__(self, *a):
        await self.session.close()

    def _url(self):
        ports = PORTS[self.model]
        self._rr = (self._rr + 1) % len(ports)
        return f"http://127.0.0.1:{ports[self._rr]}/v1/completions"

    async def complete(self, prompt: str, max_tokens: int, n: int = 1, stop=None, seed=None, **sampling):
        body = {"model": self.model, "prompt": prompt, "max_tokens": max_tokens, "n": n,
                "skip_special_tokens": False, "include_stop_str_in_output": False}
        if stop:
            body["stop"] = stop
        if seed is not None:
            body["seed"] = seed
        body.update(sampling)
        async with self.sem:
            for attempt in range(6):
                try:
                    async with self.session.post(self._url(), json=body) as r:
                        if r.status != 200:
                            txt = await r.text()
                            raise RuntimeError(f"HTTP {r.status}: {txt[:300]}")
                        d = await r.json()
                    self.n_calls += 1
                    self.n_tokens += d.get("usage", {}).get("completion_tokens", 0)
                    return [(c["text"], c.get("finish_reason")) for c in d["choices"]]
                except Exception as e:  # noqa
                    if attempt == 5:
                        raise
                    await asyncio.sleep(5 * (attempt + 1) + random.random())


def done_ids(path: str, key: str = "id") -> set:
    s = set()
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                try:
                    s.add(json.loads(line)[key])
                except Exception:
                    pass
    return s


def read_jsonl(path: str):
    out = []
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    return out


class Writer:
    def __init__(self, path):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        self.f = open(path, "a")

    def write(self, rec):
        self.f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        self.f.flush()


async def run_all(coros_factories, desc="", log_every=50):
    """Run a list of zero-arg coroutine factories concurrently with progress logging."""
    t0 = time.time()
    n = len(coros_factories)
    done = 0

    async def wrap(f):
        nonlocal done
        try:
            return await f()
        except Exception as e:
            print(f"[{desc}] ERROR {type(e).__name__}: {str(e)[:300]}", flush=True)
            return None
        finally:
            done += 1
            if done % log_every == 0 or done == n:
                print(f"[{desc}] {done}/{n} done, {time.time() - t0:.0f}s", flush=True)

    return await asyncio.gather(*[wrap(f) for f in coros_factories])
