#!/usr/bin/env bash
# Export the trained LoRA adapter to standalone GGUF files for local inference.
#
# Run from ~/c-llm-train (the dir holding models/ and out/). Requires:
#   - the uv venv (venv/) with transformers/peft/torch   (setup/c-llm-train-setup.sh)
#   - a shallow clone of llama.cpp at ./llama.cpp
#   - one-off deps:  uv pip install --python venv/bin/python ./llama.cpp/gguf-py sentencepiece
#
# Produces:
#   out/full3-merged/             merged HF model (safetensors)
#   out/tiny-c-coder-f16.gguf     F16 GGUF   (~2.9 GB, no quantization loss)
#   out/tiny-c-coder-q4_k_m.gguf  Q4_K_M     (~934 MB, portable)
set -euo pipefail

MERGED=out/full3-merged
F16=out/tiny-c-coder-f16.gguf
Q4=out/tiny-c-coder-q4_k_m.gguf

# 1) Merge the LoRA adapter into the base model (CPU is fine).
venv/bin/python merge_export.py

# 2) Convert the merged HF model to a F16 GGUF.
venv/bin/python llama.cpp/convert_hf_to_gguf.py "$MERGED" --outtype f16 --outfile "$F16"

# 3) Build llama-quantize (CPU-only; CUDA off keeps the build fast) and quantize.
cmake -B llama.cpp/build -DGGML_CUDA=OFF -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DCMAKE_BUILD_TYPE=Release
cmake --build llama.cpp/build --target llama-quantize -j"$(nproc)"
llama.cpp/build/bin/llama-quantize "$F16" "$Q4" Q4_K_M

echo "Exported: $F16 and $Q4"