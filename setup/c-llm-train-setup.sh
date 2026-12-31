#!/usr/bin/env bash
# c-llm-train setup on fent-reactor (RTX 4070 Laptop, 8GB VRAM)
# Builds a Python 3.12 venv via uv, installs QLoRA deps, downloads base model.
set -euo pipefail
PROJECT="$HOME/c-llm-train"
mkdir -p "$PROJECT/models" "$PROJECT/data" "$PROJECT/out"
cd "$PROJECT"

echo "[1/4] ensuring python 3.12 + creating venv"
uv python install 3.12
uv venv venv --python 3.12

echo "[2/4] installing deps (torch, transformers, peft, bitsandbytes, datasets, accelerate, hub)"
VPY="$PROJECT/venv/bin/python"
uv pip install --python "$VPY" torch transformers peft bitsandbytes datasets accelerate huggingface_hub

echo "[3/4] verifying torch + cuda + bitsandbytes"
"$VPY" - <<'PY'
import torch
print("torch", torch.__version__)
print("cuda_available", torch.cuda.is_available())
if torch.cuda.is_available():
    print("device", torch.cuda.get_device_name(0))
    print("cap", torch.cuda.get_device_capability(0))
import bitsandbytes as bnb
print("bitsandbytes", bnb.__version__)
PY

echo "[4/4] downloading base model Qwen2.5-Coder-1.5B-Instruct"
"$VPY" - <<'PY'
from huggingface_hub import snapshot_download
p = snapshot_download("Qwen/Qwen2.5-Coder-1.5B-Instruct",
                      local_dir="models/qwen2.5-coder-1.5b-instruct")
print("model_dir", p)
PY

echo "SETUP_DONE"