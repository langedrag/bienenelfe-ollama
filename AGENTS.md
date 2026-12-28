# bienenelfe-ollama: agent guide

Packages **Bienenelfe-Mini** (`Aleph-Alpha/Bienenelfe-Mini`, `bienenelfe1`, Apache 2.0, not gated) for Ollama. Unlike the
sibling packages ([prelude-ollama](https://github.com/langedrag/prelude-ollama) and others) nothing is converted: Aleph Alpha
publishes GGUF files, and this package wraps three of them in the settings Aleph Alpha recommends.

## What needs care

- **No `TEMPLATE` in the Modelfile.** The GGUF's own chat template runs, and llama.cpp reads it as thinking
  (runner log: `chat template, thinking = 1`). The Go template Hugging Face adds to
  `hf.co/...` downloads breaks thinking off and ignores the thinking levels (README, *What needed care*, 2).
- **Aleph Alpha means the model for research only.** That comes first in every text about it, in plain words.
- **The recommended temperature is 1.0**, so one answer proves little: tests run several seeds or many questions.
- **llama.cpp keeps earlier turns' reasoning** (`preserve_thinking`), transformers drops it: `render_check.py` asks both
  to keep it.

## Rules

- The model file is Aleph Alpha's, byte for byte; `build.sh` checks its sha256 in the finished Ollama model.
- Pin every input: revision and sha256 (README, *Inputs*).
- The README's *Build* block works from a fresh clone with nothing outside the repository.
- Test on a stated Ollama version and settings, and state them in the README.
- Run what the model wrote nowhere: parse and store only.
- Secrets never in the repository.
- Nothing is pushed, published or uploaded without the maintainer's go.
- Commit messages carry the why; files say what is true now.
