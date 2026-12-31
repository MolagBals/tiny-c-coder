#!/usr/bin/env python3
"""Behavioral eval of the PoC LoRA model: for each held-out instruction, generate
C, compile [prelude + generated + test harness], RUN it, and check the exit code.
Reports compile rate AND true behavioral pass rate."""
import json
import os
import subprocess
import sys
import tempfile

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from behavioral_tests import TESTS  # noqa: E402

BASE = os.path.join(HERE, "models/qwen2.5-coder-1.5b-instruct")
ADAPTER = os.path.join(HERE, "out/poc-lora")
EVAL = os.path.join(HERE, "data/poc_eval.jsonl")

PRELUDE = ("#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n"
           "#include <stdbool.h>\n#include <stdint.h>\n")
CC = os.environ.get("CC", "gcc")


def find_test(instruction):
    for name in TESTS:
        if name in instruction:
            return name, TESTS[name]
    return None, None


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
            return False, False, "COMPILE", (c.stderr or c.stdout).strip()[:400]
        r = subprocess.run([binp], capture_output=True, text=True, timeout=15)
        return True, (r.returncode == 0), ("RUN" if r.returncode != 0 else "OK"), r.stderr.strip()[:200]
    finally:
        for p in (path, binp):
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
    n_compile = 0
    n_behavioral = 0
    for ex in rows:
        name, test = find_test(ex["instruction"])
        msgs = [{"role": "user", "content": ex["instruction"]}]
        prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        ids = tok(prompt, return_tensors="pt").to("cuda")
        with torch.no_grad():
            out = model.generate(**ids, max_new_tokens=400, do_sample=False,
                                 pad_token_id=tok.pad_token_id)
        text = tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()
        if test is None:
            compiled, ran, stage, msg = True, False, "NO-TEST", ""
        else:
            compiled, ran, stage, msg = build_and_run(text, test)
        n_compile += compiled
        n_behavioral += (compiled and ran)
        results.append({"instruction": ex["instruction"], "task": name, "generation": text,
                        "compiles": compiled, "behavioral_pass": bool(compiled and ran),
                        "stage": stage, "err": msg})
        mark = "PASS" if (compiled and ran) else "FAIL"
        print(f"[{mark}] {str(name):26s} compile={'Y' if compiled else 'N'} run={'Y' if ran else 'N'}  {ex['instruction'][:38]}")
        if not (compiled and ran) and msg:
            print("      " + msg.splitlines()[0])

    print(f"\ncompile rate:        {n_compile}/{len(rows)}")
    print(f"behavioral pass rate: {n_behavioral}/{len(rows)}")
    with open(os.path.join(HERE, "eval_behavioral_generations.jsonl"), "w") as f:
        for r in results:
            f.write(json.dumps(r) + "\n")

    for r in results:
        if r["compiles"] and not r["behavioral_pass"]:
            print("\n===== BEHAVIORAL FAILURE (compiles but wrong) =====")
            print("IN:", r["instruction"])
            print("OUT:\n" + r["generation"])
            break


if __name__ == "__main__":
    main()