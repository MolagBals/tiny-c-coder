#!/usr/bin/env python3
"""Behavioral eval against full_eval.jsonl for any trained adapter.
Generate C for each held-out instruction, compile [generated + test harness],
RUN it, check exit code. Usage:
  venv/bin/python run_eval.py --adapter out/poc-lora
"""
import argparse
import json
import os
import subprocess
import tempfile

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "models/qwen2.5-coder-1.5b-instruct")
PRELUDE = ("#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n"
           "#include <stdbool.h>\n#include <stdint.h>\n")
CC = os.environ.get("CC", "gcc")


def build_and_run(code, test):
    src = PRELUDE + "\n" + code + "\n" + test + "\n"
    with tempfile.NamedTemporaryFile("w", suffix=".c", delete=False) as f:
        f.write(src)
        path = f.name
    binp = path + ".bin"
    try:
        c = subprocess.run([CC, "-std=c11", "-Wall", "-Werror", path, "-o", binp],
                           capture_output=True, text=True, timeout=30)
        if c.returncode != 0:
            return False, False, "COMPILE", (c.stderr or c.stdout).strip()[:300]
        r = subprocess.run([binp], capture_output=True, text=True, timeout=15)
        return True, (r.returncode == 0), ("RUN" if r.returncode != 0 else "OK"), ""
    finally:
        for p in (path, binp):
            try:
                os.remove(p)
            except OSError:
                pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", default="out/poc-lora")
    ap.add_argument("--eval", default="full_eval.jsonl")
    ap.add_argument("--max-new", type=int, default=400)
    ap.add_argument("--out", default="full_eval_generations.jsonl")
    args = ap.parse_args()

    tok = AutoTokenizer.from_pretrained(BASE)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                             bnb_4bit_compute_dtype=torch.bfloat16,
                             bnb_4bit_use_double_quant=True)
    base = AutoModelForCausalLM.from_pretrained(BASE, quantization_config=bnb, device_map="cuda")
    model = PeftModel.from_pretrained(base, args.adapter)
    model.eval()

    rows = [json.loads(l) for l in open(os.path.join(HERE, args.eval)) if l.strip()]
    results = []
    npass = 0
    ncompile = 0
    for ex in rows:
        msgs = [{"role": "user", "content": ex["instruction"]}]
        prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        ids = tok(prompt, return_tensors="pt").to("cuda")
        with torch.no_grad():
            out = model.generate(**ids, max_new_tokens=args.max_new, do_sample=False,
                                 pad_token_id=tok.pad_token_id)
        text = tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()
        compiled, ran, stage, err = build_and_run(text, ex["test"])
        ok = compiled and ran
        ncompile += compiled
        npass += ok
        results.append({"fn": ex["fn"], "instruction": ex["instruction"], "generation": text,
                        "compiles": compiled, "behavioral_pass": bool(ok), "stage": stage, "err": err})
        print(f"[{'PASS' if ok else 'FAIL'}] {ex['fn']:22s} compile={'Y' if compiled else 'N'} run={'Y' if ran else 'N'}")
        if not ok and err:
            print("    " + err.splitlines()[0])

    print(f"\ncompile rate:         {ncompile}/{len(rows)}")
    print(f"behavioral pass rate: {npass}/{len(rows)}")
    with open(os.path.join(HERE, args.out), "w") as f:
        for r in results:
            f.write(json.dumps(r) + "\n")


if __name__ == "__main__":
    main()