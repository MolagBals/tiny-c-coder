#!/usr/bin/env python3
"""Merge the trained LoRA adapter into the base model and save a standalone
HF-format model (safetensors) ready for GGUF conversion. Run from ~/c-llm-train."""
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

BASE = "models/qwen2.5-coder-1.5b-instruct"
ADAPTER = "out/full3-lora"
OUT = "out/full3-merged"

print("loading base + adapter ...", flush=True)
tok = AutoTokenizer.from_pretrained(BASE)
base = AutoModelForCausalLM.from_pretrained(BASE, torch_dtype=torch.bfloat16, device_map="cpu")
model = PeftModel.from_pretrained(base, ADAPTER)
print("merging adapter into base ...", flush=True)
model = model.merge_and_unload()
print("saving merged model to", OUT, flush=True)
model.save_pretrained(OUT, safe_serialization=True)
tok.save_pretrained(OUT)
print("MERGE_DONE", flush=True)