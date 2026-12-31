#!/usr/bin/env python3
"""Evaluate the PoC LoRA model: generate C for each held-out instruction,
compile-check every generation, report pass rate + samples."""
import json
import os
import subprocess
import tempfile

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "models/qwen2.5-coder-1.5b-instruct")
ADAPTER = os.path.join(HERE, "out/poc-lora")
EVAL = os.path.join(HERE, "data/poc_eval.jsonl")

PRELUDE = ("#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n"
           "#include <stdbool.h>\n#include <stdint.h>\n")
CC = os.environ.get("CC", "gcc")


def compile_code(code):
    src = PRELUDE + "\n" + code + "\n"
    with tempfile.NamedTemporaryFile("w", suffix=".c", delete=False) as f:
        f.write(src)
        path = f.name
    obj = path + ".o"
    try:
        r = subprocess.run([CC, "-std=c11", "-Wall", "-Werror", "-c", path, "-o", obj],
                           capture_output=True, text=True, timeout=30)
        return r.returncode == 0, (r.stderr or r.stdout)
    finally:
        for p in (path, obj):
            try:
                os.remove(p)
            except OSError:
                pass


def main():
    tok = AutoTokenizer.from_pretrained(BASE)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                             bnb_4bit_compute_dtype=torch.bfloat16,
                             bnb_4bit_use_double_quant=True)
    base = AutoModelForCausalLM.from_pretrained(BASE, quantization_config=bnb, device_map="cuda")
    model = PeftModel.from_pretrained(base, ADAPTER)
    model.eval()

    rows = [json.loads(l) for l in open(EVAL) if l.strip()]
    results = []
    npass = 0
    for ex in rows:
        msgs = [{"role": "user", "content": ex["instruction"]}]
        prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        ids = tok(prompt, return_tensors="pt").to("cuda")
        with torch.no_grad():
            out = model.generate(**ids, max_new_tokens=400, do_sample=False,
                                 pad_token_id=tok.pad_token_id)
        gen_ids = out[0, ids["input_ids"].shape[1]:]
        text = tok.decode(gen_ids, skip_special_tokens=True).strip()
        ok, err = compile_code(text)
        npass += ok
        results.append({"instruction": ex["instruction"], "generation": text,
                        "compiles": ok, "err": err})
        print(f"[{'PASS' if ok else 'FAIL'}] {ex['instruction'][:60]}")
        if not ok and err.strip():
            print("    " + err.strip().splitlines()[0])

    print(f"\ncompile pass rate: {npass}/{len(rows)}")
    with open(os.path.join(HERE, "eval_generations.jsonl"), "w") as f:
        for r in results:
            f.write(json.dumps(r) + "\n")

    for r in results[:2]:
        print("\n===== SAMPLE =====")
        print("IN:", r["instruction"])
        print("OUT:\n" + r["generation"])


if __name__ == "__main__":
    main()