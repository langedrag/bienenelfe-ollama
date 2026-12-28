# bienenelfe-ollama

Run Bienenelfe-Mini in [Ollama](https://ollama.com). Bienenelfe-Mini is an open language model for English and German, made by
Aleph Alpha (Germany) for research. It holds 11.9 billion parameters and uses 0.65 billion of them for each token, so it
is fast for its size. It thinks before it answers (three levels, or off) and can call tools.

Aleph Alpha publishes the files Ollama needs, but Ollama 0.40.25 cannot download them from Hugging Face, and the settings
added there are wrong for this model. This repository puts Aleph Alpha's own files, unchanged, into three Ollama models
with the settings Aleph Alpha recommends: IQ4_XS (6.6 GB), Q4_K_M (8.0 GB) and Q6_K (10.8 GB, closest to the original). It
also holds the tests and their results. The text of the model's page on ollama.com is in `ollama-page.md`.

Unofficial: not affiliated with or endorsed by Aleph Alpha. Model and scripts are Apache 2.0 (`LICENSE`). Built and tested
on 2026-12-28 on Ubuntu 24.04, an NVIDIA RTX 3090 (24 GB) and Ollama 0.40.25 with its default settings (server log:
`--flash-attn auto`, KV cache at f16).

## In short

- **For research only, says its maker.** Aleph Alpha asks that the model is not built into products or services, and not
  used to support decisions. See *Before you use it*.
- **It works in Ollama as Aleph Alpha defines it**: thinking kept apart from the answer, the levels low, medium and high,
  thinking off, and tool calls. In 180 test replies all of this worked every time.
- **It answers well for its size when it thinks**: 93 to 97 of 100 right on English and German reading questions and on
  school maths, in all three sizes, in less than a second a question on an RTX 3090
  (median).
- **With thinking off it is clearly weaker**: 63 to 82 of 100 on the reading questions. Keep thinking on; `low` is quicker
  and scored the same.
- **It is fast and small in memory**: about 235 tokens a second on an RTX 3090. With a context of 32,768 tokens it uses
  7,040 MiB of graphics memory as IQ4_XS, 8,404 MiB as Q4_K_M and 11,010 MiB as Q6_K.

```bash
ollama run langedrag/bienenelfe-mini                    # Q4_K_M, 8.0 GB file
ollama run langedrag/bienenelfe-mini:12b-iq4_XS         # IQ4_XS, 6.6 GB file, the smallest
ollama run langedrag/bienenelfe-mini:12b-q6_K           # Q6_K, 10.8 GB file, closest to the original
ollama run langedrag/bienenelfe-mini --think=low        # thinks briefly
ollama run langedrag/bienenelfe-mini --think=false      # answers without thinking first
```

## Before you use it

- **Aleph Alpha intends it for research on language models only.** Its
  [card](https://huggingface.co/Aleph-Alpha/Bienenelfe-Mini) says the model "should especially not be integrated into AI
  systems that are placed on the market or put into service or production or be deployed otherwise", nor be "used as a
  component of a decision-support system". It may serve to prototype assistants, agentic workflows or retrieval systems;
  there "a person should review the model's output before it is acted on". The licence, Apache 2.0, does not forbid other
  use: Aleph Alpha writes that it does "not impose conditions in addition to the license"
  ([responsible use](https://huggingface.co/Aleph-Alpha/Bienenelfe-Mini/blob/main/RESPONSIBLE_USE.md)).
- **Check what it says.** It can be wrong while sounding sure; it is not a source of medical, legal or financial advice.
- **Add your own safeguards.** Aleph Alpha trained it to decline harmful requests; this build did not test that.
- **English and German only.** Other languages were neither in its card nor in these tests.
- **The tests are a sample**: short conversations, two languages, 200 reading questions and 100 maths problems per run.
  Gaps of a few points can be chance.

## What needed care

1. **Ollama cannot download the model from Hugging Face.** `ollama run hf.co/Aleph-Alpha/Bienenelfe-Mini-GGUF` loads 8 GB
   and then stops with "no Location header in response". The fault is Ollama's
   ([issue 20912](https://github.com/ollama/ollama/issues/20912), seen in 0.40.25): it stops at small files that Hugging
   Face sends directly, here the licence. A model from ollama.com does not meet it.
2. **Hugging Face adds settings of its own.** For `hf.co/...` downloads it makes a prompt template and sampling values for
   Ollama from a guess. For this model the template always opens the thinking block, so with thinking off the reasoning and
   a stray `</think>` land in the answer (300 of 300 answers in the test below), and it never passes the levels low, medium
   and high on. The sampling it adds (temperature 0.6, top_k 20, top_p 0.95) is not Aleph Alpha's. With thinking on, the
   model answers as well with those settings as with this package.
3. **The chat template comes from the model file.** With no `TEMPLATE` in the Modelfile, Ollama 0.40.25 builds each prompt
   from the template inside the GGUF, Aleph Alpha's own. Checked: Ollama's prompts have the same text and the same tokens
   as transformers' for thinking at each level and off, a system message, several turns, tools, and a tool call with its
   answer (`results/render-check-*.json`).
4. **Earlier reasoning stays in the conversation.** The template can keep or drop the reasoning of earlier turns.
   transformers drops it unless told otherwise; llama.cpp, which runs inside Ollama, keeps it. A program that sends back
   only the answers gets an empty thinking block there instead. Checked on 50 maths questions asked as a second turn: 49
   right with the empty block and 49 without it, and the model thought first every time (`results/earlier-turn.json`).
   Long conversations that send the reasoning back use more of the context.
5. **The sampling is Aleph Alpha's**: temperature 1.0, top_p 0.99, top_k 128. `Modelfile.in` also sets
   min_p to 0 and repeat_penalty to 1, which switches both off: Aleph Alpha recommends neither.
6. **The licence travels with the model.** The Ollama model carries a notice (whose model it is, what was added, that it is
   meant for research) and the full licence text.

## Inputs

| Input | Reference |
|---|---|
| Model files | [`Aleph-Alpha/Bienenelfe-Mini-GGUF`](https://huggingface.co/Aleph-Alpha/Bienenelfe-Mini-GGUF) revision `0786ea75f40cceaf684456b03259fe507ee6b9cd` |
| Tokenizer and chat template to compare with | [`Aleph-Alpha/Bienenelfe-Mini`](https://huggingface.co/Aleph-Alpha/Bienenelfe-Mini) revision `4c0e8a1dcd3dbdf94ae16ec5eebb3cd19d9fc1d5`; `tokenizer.json` sha256 `5d4798f2a8c9d598d6dc005614216989d4b6aeffaf9f6f5e136f0ec5fc4a4c13`, `tokenizer_config.json` (holds the template) `876849ec94a65a6b72e3fd1c8d37cc00db9892d4fd84279eb51602ea06cd1b46` |
| Belebele | [`facebook/belebele`](https://huggingface.co/datasets/facebook/belebele) revision `7899cdfa4e1e0d733fd77c848e2c273cb1d32be2`, `data/{eng_Latn,deu_Latn}.jsonl` (CC-BY-SA-4.0) |
| GSM8K | [`openai/grade-school-math`](https://github.com/openai/grade-school-math) commit `b0bb162abedc65e1fdd8e93ed090fd7598ee68bc`, `grade_school_math/data/test.jsonl` (MIT) |

| File | sha256 | Bytes |
|---|---|---|
| `Bienenelfe-Mini-IQ4_XS.gguf` | `acd027eaba732127810321f9d0a3a41a91c5ed2e835edcea6163dfa926f42324` | 6,567,016,128 |
| `Bienenelfe-Mini-Q4_K_M.gguf` | `3a78395348400a418bcd308401c8092ece5f352810a46087382c6b4057feb25c` | 7,999,028,928 |
| `Bienenelfe-Mini-Q6_K.gguf` | `baa00d4a5c69996c809f94d8035f79d62cbc6c41b6f3559e7693c11acee1a022` | 10,766,593,728 |

## Build

```bash
scripts/build.sh      # needs curl, python3 and a running Ollama (OLLAMA_HOST, default 127.0.0.1:11434)
```

It downloads the three files and checks their sha256, runs `ollama create` from `Modelfile.in` with `LICENSE` appended, and
then asks Ollama what it made: the model must be Aleph Alpha's file, the template the one inside it, and the abilities chat,
tools and thinking. Disk needed: 51 GB, half of it for the downloads, which can be deleted afterwards. The results are
`bienenelfe-mini:12b-iq4_XS`, `bienenelfe-mini:12b-q4_K_M` and `bienenelfe-mini:12b-q6_K`. Built on 2026-12-28 from a clean
copy of this repository, with every file downloaded.

Ollama settings (`Modelfile.in`): a context of 32,768 tokens (the model can use up to 262,144: set `num_ctx`), the sampling
above, no system prompt, end tokens from the file (`<|im_end|>`, `<|endoftext|>`).

## Tests and results

```bash
python3 -m venv venv && venv/bin/pip install transformers==4.57.6 jinja2==3.1.6     # for render_check.py only
R=https://huggingface.co/Aleph-Alpha/Bienenelfe-Mini/resolve/4c0e8a1dcd3dbdf94ae16ec5eebb3cd19d9fc1d5
mkdir -p hf datasets && for f in tokenizer.json tokenizer_config.json; do curl -sSfL -o hf/$f $R/$f; done
for l in eng_Latn deu_Latn; do
  curl -sSfL -o datasets/belebele-$l.jsonl https://huggingface.co/datasets/facebook/belebele/resolve/7899cdfa4e1e0d733fd77c848e2c273cb1d32be2/data/$l.jsonl; done
curl -sSfL -o datasets/gsm8k.jsonl https://raw.githubusercontent.com/openai/grade-school-math/b0bb162abedc65e1fdd8e93ed090fd7598ee68bc/grade_school_math/data/test.jsonl
(cd datasets && sha256sum -c ../results/datasets.sha256)
python3 scripts/smoke_test.py http://localhost:11434 bienenelfe-mini:12b-q4_K_M smoke.json
venv/bin/python scripts/render_check.py hf http://127.0.0.1:$(pgrep -na llama-server | grep -o -- '--port [0-9]*' | cut -d' ' -f2) render.json
python3 scripts/quality_check.py http://localhost:11434 datasets quality bienenelfe-mini:12b-q4_K_M bienenelfe-mini:12b-q4_K_M=off
```

| Test | Script | Result |
|---|---|---|
| The Ollama model holds Aleph Alpha's file and uses the template inside it | `build.sh` | yes, all three sizes |
| Ollama's prompt = transformers' `apply_chat_template`: thinking by default, low, medium, high and off; a system message; several turns; earlier reasoning; tools; a tool call and its answer | `render_check.py`, via the runner's `/apply-template` and `/tokenize` | same text and same tokens, 10 of 10, all three sizes (`results/render-check-*.json`) |
| Thinking kept apart from the answer, by default and at low and medium; thinking off; a tool call with thinking on and off; an answer from a tool's result; a system message; a name from two turns back; a question in German; who made it, in English and German | `smoke_test.py`, 12 cases with 5 seeds each | 60 of 60 replies worked, and every answer with one right reply was right, all three sizes (`results/smoke-*.json`) |
| Whether the empty thinking block in earlier turns changes answers | `earlier_turn_check.py`, 50 GSM8K questions, Q4_K_M | 49 right with it, 49 without (`results/earlier-turn.json`) |
| Graphics memory and speed | `nvidia-smi` and Ollama's own counts | next table (`results/memory-speed.json`) |

| File | Memory at 32,768 tokens of context | Memory at 262,144 | Tokens a second |
|---|---|---|---|
| IQ4_XS | 7,040 MiB | 10,362 MiB | 231 |
| Q4_K_M | 8,404 MiB | 11,726 MiB | 236 |
| Q6_K | 11,010 MiB | 13,698 MiB | 228 |

Quality (`quality_check.py`): 100 questions each from Belebele in English and German (multiple-choice reading questions) and
from GSM8K (school maths), spread evenly over each file; the model's own settings, seed 42, `num_ctx` 16384. Belebele asks for
the answer's number only; GSM8K for steps, then the answer as a number. Every answer ended by itself. Per question:
`results/quality/*.items.jsonl`.

| File and thinking | Belebele English | Belebele German | GSM8K | Median seconds | Median tokens |
|---|---|---|---|---|---|
| IQ4_XS, thinking (default) | 97 | 95 | 97 | 0.7 | 154 |
| IQ4_XS, thinking off | 80 | 74 | 96 | 0.1 | 2 |
| Q4_K_M, thinking (default) | 93 | 94 | 97 | 0.6 | 134 |
| Q4_K_M, thinking low | 93 | 93 | 96 | 0.4 | 85 |
| Q4_K_M, thinking off | 80 | 63 | 92 | 0.1 | 2 |
| Q6_K, thinking (default) | 96 | 96 | 96 | 0.6 | 130 |
| Q6_K, thinking off | 82 | 77 | 95 | 0.2 | 2 |
| Hugging Face's settings, Q4_K_M, thinking (default) | 93 | 96 | 95 | 0.4 | 86 |
| Hugging Face's settings, Q4_K_M, thinking off | (79) | (66) | (94) | 0.4 | 90 |

The three sizes differ by no more than chance with thinking on: the smallest scored highest. The scores in brackets are not a
fair comparison: the reasoning is in every answer there, and the numbers in it can count as wrong.

## Notes

- **Aleph Alpha's own figures for the files** ([GGUF card](https://huggingface.co/Aleph-Alpha/Bienenelfe-Mini-GGUF)): against
  65.5 overall for the original, Q6_K scores 0.2 higher, Q4_K_M 2.0 lower and IQ4_XS 2.7 lower. IQ3_XXS scores 13.4 lower, so
  it is not packaged. Aleph Alpha measured the weights outside llama.cpp.
- **Graphics cards with 8 GB.** IQ4_XS used 7,040 MiB on the RTX 3090, so it should fit such a card when little else uses its
  memory. This was not tried on one.
- **When this package is no longer needed:** when Ollama can download the files from Hugging Face and the settings there
  fit the model, or when Aleph Alpha publishes on ollama.com. This page will then say so.
- **What is not tested:** the safety behaviour, long contexts (only that 262,144 tokens load), several tools in one
  request.
- No dataset text is included: the results per question hold the end of each answer and the score.
