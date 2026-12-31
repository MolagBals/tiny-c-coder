#!/usr/bin/env python3
"""Merge the trained LoRA adapter into the base model and save a standalone
HF-format model (safetensors) ready for GGUF conversion. Run from ~/c-llm-train."""
import argparse
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

ap = argparse.ArgumentParser()
ap.add_argument("--adapter", default="out/full3-lora")
ap.add_argument("--out", default="out/full3-merged")
ap.add_argument("--base", default="models/qwen2.5-coder-1.5b-instruct")
args = ap.parse_args()

print("loading base + adapter ...", flush=True)
tok = AutoTokenizer.from_pretrained(args.base)
base = AutoModelForCausalLM.from_pretrained(args.base, torch_dtype=torch.bfloat16, device_map="cpu")
model = PeftModel.from_pretrained(base, args.adapter)
print("merging adapter into base ...", flush=True)
model = model.merge_and_unload()
print("saving merged model to", args.out, flush=True)
model.save_pretrained(args.out, safe_serialization=True)
tok.save_pretrained(args.out)
print("MERGE_DONE", flush=True)
