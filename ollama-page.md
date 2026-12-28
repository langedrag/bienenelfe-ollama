<!-- The text of ollama.com/langedrag/bienenelfe-mini: the description field, then the readme, pasted as is. -->

## Short description (one line)

Unofficial package of Bienenelfe-Mini, Aleph Alpha's (Germany) small, fast research model for English and German, with thinking and tool calls.

## Readme

**Unofficial.** This is an Ollama package of Aleph Alpha's [Bienenelfe-Mini](https://huggingface.co/Aleph-Alpha/Bienenelfe-Mini). It is not made or endorsed by Aleph Alpha. If they publish an official Ollama version, this page will point to it.

**For research only, says its maker.** Aleph Alpha intends the model for research on language models. It asks that the model is not built into products or services, and not used to support decisions. If you try out an assistant with it, a person should check what it says before anyone acts on it.

Bienenelfe-Mini is an open language model for English and German. It holds 11.9 billion parameters but uses only 0.65 billion of them for each token, so it is fast. It thinks before it answers, and it can call tools.

```
ollama run langedrag/bienenelfe-mini                    # Q4_K_M, 8.0 GB file
ollama run langedrag/bienenelfe-mini:12b-iq4_XS         # IQ4_XS, 6.6 GB file, the smallest
ollama run langedrag/bienenelfe-mini:12b-q6_K           # Q6_K, 10.8 GB file, closest to the original
ollama run langedrag/bienenelfe-mini --think=low        # thinks briefly (also medium and high)
ollama run langedrag/bienenelfe-mini --think=false      # answers without thinking first
```

### What this package is

- **Source:** Aleph Alpha's own files, `Aleph-Alpha/Bienenelfe-Mini-GGUF` revision `0786ea75`. Licence: Apache 2.0, with the full text included.
- **Not changed:** the model files are Aleph Alpha's, byte for byte, with the chat template inside them. So thinking, its three levels and tool calls work as Aleph Alpha defines them.
- **Added:** the sampling Aleph Alpha recommends (temperature 1.0, top_p 0.99, top_k 128) and a context of 32,768 tokens. The page lists 256K because that is the model's maximum. There is no system prompt.
- **Why it exists:** Ollama 0.40.25 cannot download this model from Hugging Face; it stops with "no Location header in response". The settings Hugging Face adds for Ollama also break turning the thinking off.

### Tests

Tested on 2026-12-28 with Ollama 0.40.25 on an RTX 3090 (24 GB), default settings.

- On 100 English and 100 German reading questions (Belebele) and 100 school maths problems (GSM8K), every size got 93 to 97 of 100 right in each.
- **Keep thinking on.** With thinking off it got 63 to 82 of 100 right on the reading questions. `--think=low` is quicker and scored the same as full thinking.
- Thinking, thinking off and tool calls worked in all 180 test replies.
- Graphics memory at 32K context: 6.9 GiB (IQ4_XS), 8.2 GiB (Q4_K_M) and 10.8 GiB (Q6_K). IQ4_XS should therefore fit a card with 8 GB when little else uses its memory, but it was not tried on one.
- Speed: about 235 tokens a second.

The method, scripts and every result are at [github.com/langedrag/bienenelfe-ollama](https://github.com/langedrag/bienenelfe-ollama).

### Before you use it

As with any language model:

- **Check what it says.** It can be wrong while sounding sure. It is not a source of medical, legal or financial advice.
- **Add your own safeguards.** Its safety behaviour was not tested here.
- **It is made for English and German.** Other languages were not tested.

Questions or problems: [GitHub issues](https://github.com/langedrag/bienenelfe-ollama/issues).
