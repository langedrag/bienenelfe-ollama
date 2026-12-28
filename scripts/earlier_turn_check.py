#!/usr/bin/env python3
"""Does it change the answers that Ollama keeps an earlier turn's thinking block, where transformers drops it?

Usage: earlier_turn_check.py <runner-url> <datasets-dir> <out.json>
  <runner-url>: Ollama's llama-server while the model is loaded (as for render_check.py).
Asks 50 GSM8K questions as the second turn of a conversation, each with preserve_thinking true (llama.cpp's default, so
Ollama's) and false (transformers' default), the same seed and the recommended sampling. The earlier answer carries no
reasoning, as when a program sends back only the answers: Ollama's prompt then holds an empty thinking block.
"""
import json
import re
import statistics
import sys
import urllib.request
from pathlib import Path

N = 50
FIRST = [{"role": "user", "content": "Hi! I have some maths homework."},
         {"role": "assistant", "content": "Sure, send me the first question."}]
SAMPLING = {"temperature": 1.0, "top_p": 0.99, "top_k": 128, "min_p": 0.0, "seed": 42, "max_tokens": 12288}


def main():
    url, folder, out = sys.argv[1:]
    rows = [json.loads(line) for line in open(Path(folder) / "gsm8k.jsonl", encoding="utf-8")]
    results = []
    for i in (j * len(rows) // N for j in range(N)):
        gold = rows[i]["answer"].split("####")[-1].strip().replace(",", "")
        for keep in (True, False):
            body = {"messages": FIRST + [{"role": "user", "content": rows[i]["question"] + "\n\nEnd with the final answer as a number."}],
                    "chat_template_kwargs": {"preserve_thinking": keep}, **SAMPLING}
            req = urllib.request.Request(url + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
            r = json.load(urllib.request.urlopen(req, timeout=900))
            m = r["choices"][0]["message"]
            numbers = re.findall(r"-?\d+(?:[.,]\d+)*", m["content"] or "")
            results.append({"index": i, "kept": keep, "right": bool(numbers) and numbers[-1].replace(",", "").rstrip(".") in (gold, gold + ".00"),
                            "answer_end": (m["content"] or "")[-60:], "gold": gold, "thought": bool((m.get("reasoning_content") or "").strip()),
                            "tokens": r["usage"]["completion_tokens"], "prompt_tokens": r["usage"]["prompt_tokens"]})
    for keep in (True, False):
        x = [r for r in results if r["kept"] == keep]
        print(f"block {'kept (Ollama)' if keep else 'dropped'}: right {sum(r['right'] for r in x)}, thought first {sum(r['thought'] for r in x)} "
              f"of {len(x)}, median tokens {statistics.median(r['tokens'] for r in x):.0f}")
    json.dump(results, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
