#!/usr/bin/env python3
"""QLoRA SFT trainer for the specialized C-code model.
Targets transformers 5.x (Trainer uses processing_class=...).
Usage (from ~/c-llm-train):
  venv/bin/python train_qlora.py --data data/poc_train.jsonl --out out/poc-lora --epochs 4
"""
import argparse
import json
import os
import time

import torch
from datasets import Dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import (AutoModelForCausalLM, AutoTokenizer,
                          BitsAndBytesConfig, TrainingArguments, Trainer)


def load_pairs(path):
    rows = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


class SFTCollator:
    """Right-pad a batch; pad labels with -100 so padding is ignored in loss."""

    def __init__(self, tokenizer, max_len):
        self.tok = tokenizer
        self.max_len = max_len

    def __call__(self, features):
        maxl = min(max(len(f["input_ids"]) for f in features), self.max_len)
        pad_id = self.tok.pad_token_id
        ids, am, lb = [], [], []
        for f in features:
            i = f["input_ids"][:maxl]
            l = f["labels"][:maxl]
            a = f["attention_mask"][:maxl]
            pad = maxl - len(i)
            ids.append(i + [pad_id] * pad)
            am.append(a + [0] * pad)
            lb.append(l + [-100] * pad)
        return {
            "input_ids": torch.tensor(ids, dtype=torch.long),
            "attention_mask": torch.tensor(am, dtype=torch.long),
            "labels": torch.tensor(lb, dtype=torch.long),
        }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="models/qwen2.5-coder-1.5b-instruct")
    ap.add_argument("--data", default="data/poc_train.jsonl")
    ap.add_argument("--out", default="out/poc-lora")
    ap.add_argument("--epochs", type=float, default=4)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--batch", type=int, default=2)
    ap.add_argument("--accum", type=int, default=8)
    ap.add_argument("--r", type=int, default=16)
    ap.add_argument("--maxlen", type=int, default=1024)
    args = ap.parse_args()

    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(args.model)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token

    rows = load_pairs(args.data)
    print(f"loaded {len(rows)} pairs from {args.data}")

    def make_feature(ex):
        msgs = [{"role": "user", "content": ex["instruction"]},
                {"role": "assistant", "content": ex["code"]}]
        full = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=False)
        prompt_msgs = [{"role": "user", "content": ex["instruction"]}]
        prompt = tok.apply_chat_template(prompt_msgs, tokenize=False, add_generation_prompt=True)
        input_ids = tok(full, add_special_tokens=False)["input_ids"]
        pl = len(tok(prompt, add_special_tokens=False)["input_ids"])
        labels = input_ids[:]
        for i in range(min(pl, len(input_ids))):
            labels[i] = -100
        input_ids = input_ids[:args.maxlen]
        labels = labels[:args.maxlen]
        attention_mask = [1] * len(input_ids)
        return {"input_ids": input_ids, "labels": labels, "attention_mask": attention_mask}

    ds = Dataset.from_list([make_feature(e) for e in rows])
    print(f"tokenized dataset: {len(ds)} examples")

    bnb = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=True,
    )
    print("loading base model in 4-bit ...")
    model = AutoModelForCausalLM.from_pretrained(
        args.model, quantization_config=bnb, device_map="cuda")
    model = prepare_model_for_kbit_training(model)
    lora = LoraConfig(
        r=args.r,
        lora_alpha=2 * args.r,
        lora_dropout=0.05,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                        "gate_proj", "up_proj", "down_proj"],
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, lora)
    model.print_trainable_parameters()

    ta = TrainingArguments(
        output_dir=args.out,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch,
        gradient_accumulation_steps=args.accum,
        learning_rate=args.lr,
        bf16=True,
        gradient_checkpointing=True,
        logging_steps=1,
        save_strategy="no",
        report_to=[],
    )
    trainer = Trainer(
        model=model,
        args=ta,
        train_dataset=ds,
        data_collator=SFTCollator(tok, args.maxlen),
        processing_class=tok,
    )

    print("training ...")
    trainer.train()

    os.makedirs(args.out, exist_ok=True)
    model.save_pretrained(args.out)
    tok.save_pretrained(args.out)
    print(f"saved adapter -> {args.out}")
    print(f"total time {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()