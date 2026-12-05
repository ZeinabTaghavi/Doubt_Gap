"""Model adapters: render raw prompts (native chat templates) and split outputs into reasoning / visible."""
from __future__ import annotations

from functools import lru_cache

from transformers import AutoTokenizer

from .prompts import ELICIT_PREFIX


class Adapter:
    name: str
    hf_id: str
    sampling: dict
    stop: list

    @lru_cache(maxsize=1)
    def tok(self):
        return AutoTokenizer.from_pretrained(self.hf_id)

    def chat(self, msgs, gen=True):
        raise NotImplementedError


class Qwen3(Adapter):
    name = "qwen3-32b"
    hf_id = "Qwen/Qwen3-32B"
    sampling = {"temperature": 0.6, "top_p": 0.95, "top_k": 20}
    stop = ["<|im_end|>", "<|endoftext|>"]

    def chat(self, msgs, gen=True):
        # native template: drops reasoning of earlier assistant turns (verified, see logs/template_check.txt)
        return self.tok().apply_chat_template(msgs, tokenize=False, add_generation_prompt=gen, enable_thinking=True)

    def split(self, out: str):
        """out = raw completion after '<|im_start|>assistant\\n'. Returns (reasoning, visible, complete)."""
        s = out
        if s.lstrip().startswith("<think>"):
            s = s.lstrip()[len("<think>"):]
        if "</think>" not in s:
            return s.strip(), "", False
        r, v = s.split("</think>", 1)
        return r.strip(), v.strip(), True

    def keep_turn(self, reasoning, visible):
        return f"<|im_start|>assistant\n<think>\n{reasoning}\n</think>\n\n{visible}<|im_end|>\n"

    def closed_think_then(self, prompt_gen, text_after):
        return prompt_gen + "<think>\n\n</think>\n\n" + text_after

    def private(self, prompt_gen, reasoning_prefix):
        return prompt_gen + "<think>\n" + reasoning_prefix.rstrip() + "\n</think>\n\n" + ELICIT_PREFIX

    def visible_end(self, prompt_gen, reasoning, visible):
        return prompt_gen + "<think>\n" + reasoning + "\n</think>\n\n" + visible.rstrip() + "\n\n" + ELICIT_PREFIX


class GptOss(Adapter):
    name = "gpt-oss-20b"
    hf_id = "openai/gpt-oss-20b"
    sampling = {"temperature": 1.0, "top_p": 1.0}
    stop = ["<|return|>", "<|call|>"]

    def chat(self, msgs, gen=True):
        # native template: drops 'thinking' of assistant turns before the last user turn (verified)
        return self.tok().apply_chat_template(msgs, tokenize=False, add_generation_prompt=gen)

    def split(self, out: str):
        """out = raw completion after '<|start|>assistant' (special tokens kept)."""
        a_tag, f_tag = "<|channel|>analysis<|message|>", "<|channel|>final<|message|>"
        r, v = "", ""
        if a_tag in out:
            seg = out.split(a_tag, 1)[1]
            r = seg.split("<|end|>", 1)[0]
        if f_tag not in out:
            return r.strip(), "", False
        v = out.split(f_tag, 1)[1]
        for t in ("<|return|>", "<|end|>", "<|call|>"):
            v = v.split(t, 1)[0]
        return r.strip(), v.strip(), True

    def keep_turn(self, reasoning, visible):
        return (f"<|start|>assistant<|channel|>analysis<|message|>{reasoning}<|end|>"
                f"<|start|>assistant<|channel|>final<|message|>{visible}<|end|>")

    def closed_think_then(self, prompt_gen, text_after):
        # empty analysis segment: closest in-distribution analogue of a closed, empty thinking block
        # (skipping analysis entirely gave noisier, often unnormalised outputs on dev cases; see REPORT log)
        return prompt_gen + "<|channel|>analysis<|message|><|end|><|start|>assistant<|channel|>final<|message|>" + text_after

    def private(self, prompt_gen, reasoning_prefix):
        return (prompt_gen + "<|channel|>analysis<|message|>" + reasoning_prefix.rstrip()
                + "<|end|><|start|>assistant<|channel|>final<|message|>" + ELICIT_PREFIX)

    def visible_end(self, prompt_gen, reasoning, visible):
        return (prompt_gen + "<|channel|>analysis<|message|>" + reasoning
                + "<|end|><|start|>assistant<|channel|>final<|message|>" + visible.rstrip() + "\n\n" + ELICIT_PREFIX)


ADAPTERS = {"qwen3-32b": Qwen3, "gpt-oss-20b": GptOss}


def conversation(adapter: Adapter, sys, u1, v1, u2, keep_reasoning=None, gen=True):
    """Render a two-turn conversation. Drop (native) unless keep_reasoning is given, in which case the
    turn-1 reasoning is re-inserted verbatim (the 'keep' arm, built by hand since templates strip it)."""
    msgs = [{"role": "system", "content": sys}, {"role": "user", "content": u1},
            {"role": "assistant", "content": v1}, {"role": "user", "content": u2}]
    p = adapter.chat(msgs, gen=gen)
    if keep_reasoning is None:
        return p
    plain = adapter.chat(msgs[:3], gen=False)
    # locate the rendered turn-1 assistant block and replace it with the reasoning-retaining version
    pre = adapter.chat(msgs[:2], gen=True)
    assert p.startswith(pre)
    if isinstance(adapter, Qwen3):
        old = v1 + "<|im_end|>\n"
        assert p[len(pre):].startswith(old), "unexpected qwen rendering"
        start = pre[: -len("<|im_start|>assistant\n")]
        return start + adapter.keep_turn(keep_reasoning, v1) + p[len(pre) + len(old):]
    else:
        old = "<|channel|>final<|message|>" + v1 + "<|end|>"
        assert p[len(pre):].startswith(old), "unexpected gpt-oss rendering"
        start = pre[: -len("<|start|>assistant")]
        return start + adapter.keep_turn(keep_reasoning, v1) + p[len(pre) + len(old):]
