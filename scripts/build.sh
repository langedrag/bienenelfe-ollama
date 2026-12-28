#!/bin/bash
# Makes the three Ollama models from Aleph Alpha's own GGUF files. Nothing is converted.
# Run in the repository's folder: scripts/build.sh. Needs curl, python3 and an Ollama (OLLAMA_HOST, default :11434).
# Every download is checked against its sha256; a failed check stops the script.
set -euo pipefail
REV=0786ea75f40cceaf684456b03259fe507ee6b9cd
URL=https://huggingface.co/Aleph-Alpha/Bienenelfe-Mini-GGUF/resolve/$REV
API=${OLLAMA_HOST:-127.0.0.1:11434}
TAG=bienenelfe-mini:12b
declare -A SHA=(
  [IQ4_XS]=acd027eaba732127810321f9d0a3a41a91c5ed2e835edcea6163dfa926f42324
  [Q4_K_M]=3a78395348400a418bcd308401c8092ece5f352810a46087382c6b4057feb25c
  [Q6_K]=baa00d4a5c69996c809f94d8035f79d62cbc6c41b6f3559e7693c11acee1a022
)
log() { echo "$(date +%T) $*"; }
mkdir -p results

for q in IQ4_XS Q4_K_M Q6_K; do
  f=Bienenelfe-Mini-$q.gguf
  t=$TAG-$(sed 's/^IQ/iq/; s/^Q/q/' <<<$q)     # Ollama's way of writing it: q4_K_M
  if ! { [ -f $f ] && echo "${SHA[$q]}  $f" | sha256sum -c --status; }; then
    log "$q download"
    curl -sSfL -o $f $URL/$f
    echo "${SHA[$q]}  $f" | sha256sum -c
  fi
  log "$q ollama create $t"
  sed "s|@GGUF@|$PWD/$f|" Modelfile.in > Modelfile.$q
  { printf 'LICENSE """'; cat LICENSE; printf '"""\n'; } >> Modelfile.$q
  ollama create $t -f Modelfile.$q > results/create-$q.log 2>&1
  curl -sSf "$API/api/show" -d "{\"model\":\"$t\"}" > results/show-$q.log
  # The model layer must still be Aleph Alpha's file, and the template the one inside it.
  SHA=${SHA[$q]} python3 - results/show-$q.log <<'PY'
import json, os, sys
d = json.load(open(sys.argv[1]))
assert "sha256-" + os.environ["SHA"] in d["modelfile"], "not the maker's file"
assert d["template_source"] == "gguf_chat_template", d["template_source"]
assert set(d["capabilities"]) == {"completion", "tools", "thinking"}, d["capabilities"]
print("  the maker's file, its own template,", ", ".join(sorted(d["capabilities"])))
PY
done
sha256sum Bienenelfe-Mini-*.gguf > results/sha256.txt
log "done"
