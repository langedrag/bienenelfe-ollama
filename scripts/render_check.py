#!/usr/bin/env python3
"""Checks that Ollama builds the same prompt as transformers does from Aleph Alpha's chat template.

Usage: render_check.py <hf-dir> <runner-url> <out.json>
  <hf-dir>: tokenizer.json and tokenizer_config.json (holds the template) of Aleph-Alpha/Bienenelfe-Mini (README, Tests).
  <runner-url>: Ollama's llama-server while the model is loaded; `pgrep -na llama-server` shows its --port.
Ollama 0.40.25 renders the prompt in that runner from the GGUF's template; /apply-template returns it for the same body.
The template can keep or drop the reasoning of earlier turns (its own argument preserve_thinking). transformers drops it
unless told; llama.cpp, and so Ollama, keeps it. So transformers is asked to keep it here (KEEP).
Exit 0 only if every case gives the same text and the same token ids.
"""
import json
import sys
import urllib.request

from transformers import PreTrainedTokenizerFast

TOOLS = [{"type": "function", "function": {
    "name": "get_weather", "description": "Current weather for a city.",
    "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}}]
CALL = [{"type": "function", "function": {"name": "get_weather", "arguments": {"city": "Heidelberg"}}}]
ASK = [{"role": "user", "content": "Was ist 17 × 24?"}]
KEEP = {"preserve_thinking": True}
CASES = {   # name: (template arguments, messages, tools)
    "thinking (default)": ({}, ASK, None),
    "thinking low": ({"reasoning_effort": "low"}, ASK, None),
    "thinking medium": ({"reasoning_effort": "medium"}, ASK, None),
    "thinking high": ({"reasoning_effort": "high"}, ASK, None),
    "thinking off": ({"enable_thinking": False}, ASK, None),
    "system": ({}, [{"role": "system", "content": "Answer in German."}] + ASK, None),
    "several turns": ({}, [{"role": "user", "content": "My name is Ingrid."},
                           {"role": "assistant", "content": "Nice to meet you, Ingrid."},
                           {"role": "user", "content": "What is my name?"}], None),
    "earlier reasoning": ({}, [{"role": "user", "content": "My name is Ingrid."},
                               {"role": "assistant", "content": "Nice to meet you, Ingrid.", "reasoning_content": "Greet her."},
                               {"role": "user", "content": "What is my name?"}], None),
    "tools": ({}, [{"role": "user", "content": "Wetter in Heidelberg?"}], TOOLS),
    "tool answer": ({}, [{"role": "system", "content": "Be brief."},
                         {"role": "user", "content": "Wetter in Heidelberg?"},
                         {"role": "assistant", "content": "", "tool_calls": CALL},
                         {"role": "tool", "content": "{\"temp_c\": 7}"}], TOOLS),
}


def post(url, path, body):
    req = urllib.request.Request(url + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


def main():
    hf_dir, url, out_path = sys.argv[1:]
    tok = PreTrainedTokenizerFast.from_pretrained(hf_dir)
    results = {}
    for name, (kwargs, messages, tools) in CASES.items():
        want = tok.apply_chat_template(messages, tools=tools, add_generation_prompt=True, tokenize=False, **KEEP, **kwargs)
        body = {"messages": messages, "chat_template_kwargs": kwargs} | ({"tools": tools} if tools else {})
        got = post(url, "/apply-template", body)["prompt"]
        want_ids = tok(want, add_special_tokens=False)["input_ids"]
        got_ids = post(url, "/tokenize", {"content": got, "add_special": True, "parse_special": True})["tokens"]
        results[name] = {"same_text": want == got, "same_tokens": want_ids == got_ids, "tokens": len(want_ids),
                         "transformers": want, "ollama": got}
        print(f"{name:20} text {'same' if want == got else 'DIFFERS'}, tokens {'same' if want_ids == got_ids else 'DIFFER'}")
    json.dump(results, open(out_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    sys.exit(not all(r["same_text"] and r["same_tokens"] for r in results.values()))


if __name__ == "__main__":
    main()
