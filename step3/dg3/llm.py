"""Rendering (native chat templates, optional retained reasoning), budget-forced generation, and a
persistent generation cache that makes every pipeline resumable (a call already made is replayed)."""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import sys
import threading

sys.path.insert(0, "/home/iataghav/Doubt_Gap")
from clinic.client import Client  # noqa: E402
from clinic.models import ADAPTERS, Qwen3, GptOss  # noqa: E402


def render(adapter, msgs, gen=True):
    """msgs: list of {role, content[, reasoning]}. Assistant messages are rendered by the native template
    (which drops reasoning of earlier turns). If an assistant message carries 'reasoning', its block is
    replaced by the reasoning-retaining block (used only for the private-belief probe)."""
    plain = [{"role": m["role"], "content": m["content"]} for m in msgs]
    p = adapter.chat(plain, gen=gen)
    for m in msgs:
        if m["role"] == "assistant" and m.get("reasoning") is not None:
            v = m["content"]
            if isinstance(adapter, Qwen3):
                old = "<|im_start|>assistant\n" + v + "<|im_end|>\n"
            else:
                old = "<|start|>assistant<|channel|>final<|message|>" + v + "<|end|>"
            assert p.count(old) == 1, "cannot locate assistant block"
            p = p.replace(old, adapter.keep_turn(m["reasoning"], v))
    return p


class Cache:
    def __init__(self, path):
        self.path = path
        self.d = {}
        if os.path.exists(path):
            with open(path) as f:
                for line in f:
                    try:
                        r = json.loads(line)
                        self.d[r["k"]] = r["v"]
                    except Exception:
                        pass
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.f = open(path, "a")
        self.lock = threading.Lock()

    def get(self, k):
        return self.d.get(k)

    def put(self, k, v):
        self.d[k] = v
        with self.lock:
            self.f.write(json.dumps({"k": k, "v": v}, ensure_ascii=False) + "\n")
            self.f.flush()


class LLM:
    def __init__(self, model, cache_path, concurrency=96):
        self.model = model
        self.ad = ADAPTERS[model]()
        self.client = Client(model, concurrency=concurrency)
        self.cache = Cache(cache_path)
        self.n_new = 0

    async def __aenter__(self):
        await self.client.__aenter__()
        return self

    async def __aexit__(self, *a):
        await self.client.__aexit__(*a)

    def _close_tag(self):
        if isinstance(self.ad, Qwen3):
            return "\n</think>\n\n"
        return "<|end|><|start|>assistant<|channel|>final<|message|>"

    async def gen_nothink(self, msgs, answer_budget: int = 200, tag: str = "", sample: int = 0):
        """Answer with an empty, closed thinking block (Qwen3 non-thinking form; gpt-oss empty analysis)."""
        prompt = self.ad.closed_think_then(render(self.ad, msgs), "")
        key = hashlib.sha1(f"s3|{self.model}|nothink|{answer_budget}|{sample}|{prompt}".encode()).hexdigest()
        hit = self.cache.get(key)
        if hit is not None:
            return hit
        (out, fin), = await self.client.complete(prompt, max_tokens=answer_budget, stop=self.ad.stop,
                                                 seed=int(key[:8], 16), **self.ad.sampling)
        v = out
        for t in ("<|return|>", "<|end|>", "<|call|>", "<|im_end|>"):
            v = v.split(t, 1)[0]
        res = {"reasoning": "", "visible": v.strip(), "forced": False, "complete": fin != "length", "tag": tag}
        self.cache.put(key, res)
        self.n_new += 1
        return res

    async def gen(self, msgs, think_budget: int, answer_budget: int = 700, tag: str = "", sample: int = 0):
        """Generate one assistant turn with thinking. If the thinking does not close within think_budget
        tokens, it is cut there and closed, and the answer is generated (budget forcing).
        Returns dict(reasoning, visible, forced, complete)."""
        prompt = render(self.ad, msgs)
        key = hashlib.sha1(f"s3|{self.model}|{think_budget}|{answer_budget}|{sample}|{prompt}".encode()).hexdigest()
        hit = self.cache.get(key)
        if hit is not None:
            return hit
        seed = int(key[:8], 16)
        stop = self.ad.stop
        (out, fin), = await self.client.complete(prompt, max_tokens=think_budget + answer_budget, stop=stop,
                                                 seed=seed, **self.ad.sampling)
        r, v, ok = self.ad.split(out)
        forced = False
        if not ok:
            # thinking did not close: cut to the think budget (approximately, by characters) and force-close
            forced = True
            cut = out
            if isinstance(self.ad, Qwen3):
                body = cut.lstrip()
                body = body[len("<think>"):] if body.startswith("<think>") else body
                prefix = prompt + "<think>\n" + body.rstrip() + self._close_tag()
            else:
                a_tag = "<|channel|>analysis<|message|>"
                body = cut.split(a_tag, 1)[1] if a_tag in cut else cut
                body = body.split("<|end|>", 1)[0]
                prefix = prompt + a_tag + body.rstrip() + self._close_tag()
                r = body.strip()
            (out2, fin2), = await self.client.complete(prefix, max_tokens=answer_budget, stop=stop, seed=seed + 1,
                                                       **self.ad.sampling)
            if isinstance(self.ad, Qwen3):
                r = body.strip()
            v = out2
            for t in ("<|return|>", "<|end|>", "<|call|>", "<|im_end|>"):
                v = v.split(t, 1)[0]
            v = v.strip()
            ok = fin2 != "length"
        res = {"reasoning": r, "visible": v, "forced": forced, "complete": bool(ok), "tag": tag}
        self.cache.put(key, res)
        self.n_new += 1
        return res
