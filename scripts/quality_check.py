#!/usr/bin/env python3
"""Scores a model on Belebele (reading questions, English and German) and GSM8K (school maths) through Ollama's /api/chat.

Usage: quality_check.py <ollama-url> <datasets-dir> <out-dir> <model>[=off|=low|=medium|=high] ...
  <datasets-dir>: belebele-eng_Latn.jsonl, belebele-deu_Latn.jsonl and gsm8k.jsonl (README, Tests).
100 questions of each set, spread evenly over the file; the model's own settings (sampling, template), seed 42, num_ctx 16384.
Without a level the request says nothing about thinking. Writes <out-dir>/<model>[-<level>].jsonl (full records, not
published) and .items.jsonl (the same without dataset text), and prints one table row per run. Standard library only.
"""
import json
import re
import statistics
import sys
import time
import urllib.request
from pathlib import Path

N = 100
OPTIONS = {"seed": 42, "num_ctx": 16384, "num_predict": 12288}
LEVELS = {"": None, "off": False, "low": "low", "medium": "medium", "high": "high"}


def belebele_prompt(r):
    return ("Read the passage and answer the multiple-choice question. Reply with the number of the correct "
            "answer only: 1, 2, 3 or 4.\n\nPassage: " + r["flores_passage"] + "\n\nQuestion: " + r["question"] +
            "\n\n" + "\n".join(f"{n}. {r['mc_answer' + n]}" for n in "1234") + "\n\nAnswer (1, 2, 3 or 4):")


def questions(folder):
    out = []
    for name in ("belebele-eng_Latn", "belebele-deu_Latn", "gsm8k"):
        rows = [json.loads(line) for line in open(folder / f"{name}.jsonl", encoding="utf-8")]
        for i in (j * len(rows) // N for j in range(N)):
            r = rows[i]
            if name == "gsm8k":
                out.append((name, i, r["answer"].split("####")[-1].strip().replace(",", ""),
                            r["question"] + "\n\nThink step by step, then end with the final answer as a number."))
            else:
                out.append((name, i, str(r["correct_answer_num"]), belebele_prompt(r)))
    return out


def right(name, gold, text):
    if name == "gsm8k":     # the last number of the answer
        numbers = re.findall(r"-?\d+(?:[.,]\d+)*", text)
        try:
            return bool(numbers) and float(numbers[-1].replace(",", "")) == float(gold)
        except ValueError:
            return False
    return set(re.findall(r"(?<![\d.])[1-4](?!\d|\.\d)", text)) == {gold}


def main():
    url, folder, out = sys.argv[1].rstrip("/"), Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    asked = questions(folder)
    rows = []
    for spec in sys.argv[4:]:
        model, _, level = spec.partition("=")
        name = re.sub(r"[^a-z0-9]+", "-", model.lower()).strip("-") + (f"-{level}" if level else "")
        score, seconds, tokens = {}, [], []
        with open(out / f"{name}.jsonl", "w", encoding="utf-8") as full, open(out / f"{name}.items.jsonl", "w", encoding="utf-8") as items:
            for k, (test, i, gold, prompt) in enumerate(asked, 1):
                body = {"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False, "options": OPTIONS}
                if LEVELS[level] is not None:
                    body["think"] = LEVELS[level]
                start, reply, error = time.time(), {}, None
                try:
                    req = urllib.request.Request(url + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
                    reply = json.load(urllib.request.urlopen(req, timeout=1800))
                except OSError as e:        # a failed request counts as wrong
                    error = repr(e)
                sec, msg = round(time.time() - start, 2), reply.get("message", {})
                ok = right(test, gold, msg.get("content", ""))
                full.write(json.dumps({"test": test, "index": i, "gold": gold, "right": ok, "seconds": sec, "error": error,
                                       "request": body, "reply": reply}, ensure_ascii=False) + "\n")
                items.write(json.dumps({"test": test, "index": i, "gold": gold, "right": ok, "answer": msg.get("content", "")[-120:],
                                        "thinking_chars": len(msg.get("thinking") or ""), "tokens": reply.get("eval_count"),
                                        "ended": reply.get("done_reason"), "seconds": sec, "error": error}, ensure_ascii=False) + "\n")
                score.setdefault(test, []).append(ok)
                seconds.append(sec)
                tokens.append(reply.get("eval_count") or 0)
                if k % 50 == 0:
                    print(f"{name} {k}/{len(asked)}", flush=True)
        rows.append([name] + [f"{sum(v)}/{len(v)}" for v in score.values()] + [f"{statistics.median(seconds):.1f}", f"{statistics.median(tokens):.0f}"])
    print("\n| run | Belebele English | Belebele German | GSM8K | median seconds | median tokens |\n|---|---|---|---|---|---|")
    table = "\n".join("| " + " | ".join(r) + " |" for r in rows)
    print(table)
    with open(out / "scores.md", "a", encoding="utf-8") as f:
        f.write(table + "\n")


if __name__ == "__main__":
    main()
