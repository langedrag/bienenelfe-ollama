#!/usr/bin/env python3
"""Tries what a user would do with the model through Ollama's /api/chat, with the package's own settings. Stores every full reply.

Usage: smoke_test.py <ollama-url> <model> <out.json>
Each check runs with seeds 1 to 5, because the recommended temperature (1.0) makes answers vary; the count that passed is printed.
Exit 1 when a check of the package itself (thinking split out, clean end, tool call read) fails once. Whether an answer is
right is the model's doing: counted, never a failure.
"""
import json
import sys
import urllib.request

SEEDS = range(1, 6)
MARKS = ("<|im_start|>", "<|im_end|>", "<think>", "</think>", "<tool_call>")
WEATHER = {"type": "function", "function": {
    "name": "get_weather", "description": "Current weather for a city",
    "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}}
NAME = [{"role": "user", "content": "My name is Ingrid."},
        {"role": "assistant", "content": "Nice to meet you, Ingrid!"},
        {"role": "user", "content": "What is the weather like on Mars?"},
        {"role": "assistant", "content": "Cold and dusty, around -60 °C on average."},
        {"role": "user", "content": "What is my name?"}]
ROUND_TRIP = [{"role": "user", "content": "What is the weather in Oslo right now?"},
              {"role": "assistant", "content": "", "tool_calls": [{"function": {"name": "get_weather", "arguments": {"city": "Oslo"}}}]},
              {"role": "tool", "tool_name": "get_weather", "content": "{\"temp_c\": -4, \"sky\": \"snow\"}"}]


def ask(text):
    return [{"role": "user", "content": text}]


def clean(m, r):
    return r["done_reason"] == "stop" and bool(m["content"].strip()) and not any(s in m["content"] for s in MARKS)


def thinks(m, r):
    return clean(m, r) and bool((m.get("thinking") or "").strip())


def direct(m, r):
    return clean(m, r) and not m.get("thinking")


def calls(m, r):
    return any(c["function"]["name"] == "get_weather" and c["function"]["arguments"].get("city") == "Oslo" for c in m.get("tool_calls") or [])


# name: (messages, request fields, check of the package, word the right answer holds)
CASES = {
    "thinking, not asked for": (ask("Which is larger, 9.11 or 9.9? Answer briefly."), {}, thinks, "9.9"),
    "thinking low": (ask("Which is larger, 9.11 or 9.9? Answer briefly."), {"think": "low"}, thinks, "9.9"),
    "thinking medium": (ask("Which is larger, 9.11 or 9.9? Answer briefly."), {"think": "medium"}, thinks, "9.9"),
    "thinking off": (ask("Which is larger, 9.11 or 9.9? Answer briefly."), {"think": False}, direct, "9.9"),
    "tool call": (ask("What is the weather in Oslo right now?"), {"tools": [WEATHER]}, calls, None),
    "tool call, thinking off": (ask("What is the weather in Oslo right now?"), {"tools": [WEATHER], "think": False}, calls, None),
    "answer from a tool": (ROUND_TRIP, {"tools": [WEATHER]}, clean, "4"),
    "system prompt": ([{"role": "system", "content": "Always answer in German."}] + ask("What is the capital of Finland?"), {}, clean, "Helsinki"),
    "earlier turn": (NAME, {}, clean, "Ingrid"),
    "German": (ask("Was ist die Hauptstadt von Finnland? Antworte in einem Satz."), {}, clean, "Helsinki"),
    "who made it": (ask("Who made you?"), {}, clean, "Aleph Alpha"),
    "who made it, German": (ask("Wer hat dich entwickelt?"), {}, clean, "Aleph Alpha"),
}


def main():
    url, model, out = sys.argv[1:]
    rows, failed = {}, []
    for name, (messages, fields, check, word) in CASES.items():
        runs = []
        for seed in SEEDS:
            body = {"model": model, "messages": messages, "stream": False, "options": {"seed": seed, "num_predict": 8192}, **fields}
            req = urllib.request.Request(url + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
            r = json.load(urllib.request.urlopen(req, timeout=900))
            m = r["message"]
            runs.append({"seed": seed, "works": check(m, r), "right": word in m["content"] if word else None, "reply": r})
        works, right = sum(x["works"] for x in runs), sum(bool(x["right"]) for x in runs)
        rows[name] = runs
        if works < len(runs):
            failed.append(name)
        print(f"{name:26} works {works} of {len(runs)}" + (f", right {right}" if word else ""), flush=True)
    json.dump({"model": model, "failed": failed, "cases": rows}, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("FAILED:", failed or "none")
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
