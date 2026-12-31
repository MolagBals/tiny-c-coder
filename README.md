# Tiny C Coder

An ultra-specialized tiny language model distilled to do exactly one job:
**turn structured natural language into C code.** Nothing else.

You describe a function in plain but precise English; the model emits a clean,
compiling C implementation. It is not a general assistant — it has been fine-tuned
until generic chatter is gone and the only thing it does is `request -> C`.

> **Status: proof-of-concept complete.** Pipeline validated end-to-end on an
> RTX 4070 Laptop (8 GB). Held-out eval: **12/12 compile in isolation, but only
> 9/12 pass behavioral tests** (generated C actually compiled *and run* against a
> test harness). Compiling overstates quality — the honest number is 9/12.
> Details in [`results/poc_results.md`](results/poc_results.md).

## Approach: distillation, not pretraining

A from-scratch tiny model would be worse than fine-tuning an existing one, so this
is **distillation**:

1. **Base:** `Qwen/Qwen2.5-Coder-1.5B-Instruct` (already speaks code + follows instructions).
2. **Data:** synthetic `(instruction -> C function)` pairs, every one **compile-checked**
   with `gcc -std=c11 -Wall -Werror` before it enters training.
3. **Train:** **QLoRA** (4-bit NF4 base + LoRA r=16) so the whole thing fits in 8 GB VRAM.
4. **Eval:** held-out instructions the model never saw — generated C is compiled **and
   run** against a per-task test harness. Compilation alone is not trusted.

## Repo layout

```
.
├── README.md
├── train_qlora.py           # QLoRA SFT trainer (transformers 5.x)
├── eval_poc.py              # held-out generation + compile-only check
├── eval_behavioral.py       # held-out generation + compile AND run vs test harness
├── behavioral_tests.py      # per-task test harnesses (main()) for the eval tasks
├── validate_refs.py         # sanity: every test must pass against its reference impl
├── setup/
│   └── c-llm-train-setup.sh # builds the uv/py3.12 env + downloads the base model
├── data/
│   ├── poc_pairs.py         # batch 1 (39 hand-written pairs)
│   ├── poc_pairs2.py        # batch 2 (41 hand-written pairs)
│   ├── build_dataset.py     # merge + compile-validate + dedupe + held-out split
│   ├── poc_train.jsonl      # 68 training pairs
│   └── poc_eval.jsonl       # 12 held-out eval instructions
├── adapter/                 # trained LoRA adapter (r=16) — the actual PoC result
│   ├── adapter_config.json
│   └── adapter_model.safetensors
└── results/
    ├── poc_results.md            # loss curve, eval tables, samples, interpretation
    ├── eval_generations.jsonl    # compile-only eval generations
    ├── eval_poc.log
    ├── eval_behavioral_generations.jsonl  # behavioral eval generations
    └── eval_behavioral.log
```

## Results (PoC)

| Metric | Value |
|---|---|
| Training pairs | 68 (12 held out) |
| Base model | Qwen2.5-Coder-1.5B-Instruct, 4-bit NF4 |
| LoRA | r=16, alpha=32, all 7 proj modules |
| Loss | 0.428 -> 0.0001 (8 epochs, ~90 s) |
| Compile rate (function in isolation) | 12/12 |
| Compile rate (vs testable signature) | 11/12 |
| **Behavioral pass rate (compile + run + correct)** | **9/12** |

**Compiling is not correctness.** The behavioral eval caught three things the
compile-only pass missed or misjudged:

- `capitalize_first` — compiles and looks right, but uppercases the first *letter*
  anywhere, so `"1abc"` becomes `"1Abc"` instead of staying put. The spec says
  "first character." A real semantic deviation.
- `bsearch_rec` — emits `(a, n, target)` instead of the conventional
  `(a, lo, hi, target)`, so it doesn't even compile against a test that fixes the
  signature (and its recursion returns indices relative to a shifted pointer).
- `second_largest` — initializes the runner-up to `-1`, so it breaks on negative
  values. Confirmed by actually running it.

Full breakdown in [`results/poc_results.md`](results/poc_results.md).

## Reproduce

Requires a CUDA GPU (tested on RTX 4070 Laptop, 8 GB) and [`uv`](https://github.com/astral-sh/uv).

```bash
# 1. Build env (uv venv py3.12 + torch/transformers/peft/bitsandbytes + base model)
bash setup/c-llm-train-setup.sh            # -> ~/c-llm-train

# 2. Build/validate the dataset (writes data/poc_train.jsonl + data/poc_eval.jsonl)
python3 data/build_dataset.py

# 3. Sanity-check the behavioral tests against the reference implementations
python3 validate_refs.py                   # expect 12/12

# 4. Train (run from the project root that contains models/ and data/)
venv/bin/python train_qlora.py --data data/poc_train.jsonl --out out/poc-lora \
    --epochs 8 --batch 2 --accum 4 --lr 2e-4 --r 16

# 5. Evaluate on held-out instructions (compile-only, then behavioral)
venv/bin/python eval_poc.py
venv/bin/python eval_behavioral.py
```

The trainer targets **transformers 5.x** (`Trainer(processing_class=...)`, not `tokenizer=`).

## Using the trained adapter

```python
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-1.5B-Instruct")
base = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen2.5-Coder-1.5B-Instruct",
    quantization_config=BitsAndBytesConfig(
        load_in_4bit=True, bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16, bnb_4bit_use_double_quant=True),
    device_map="cuda")
model = PeftModel.from_pretrained(base, "adapter")   # this repo's adapter/
```

## Honest limitations

- **Format != correctness.** 12/12 compile in isolation, but only 9/12 pass
  behavioral tests. Trust it for common patterns; verify anything subtle.
- **Small-data PoC.** 68 training pairs demonstrate the pipeline and the ceiling, not
  production quality. The full build (15-30K verified pairs) is the next step.
- **Signature discipline.** Instructions that don't pin an exact function signature
  let the model drift (see `bsearch_rec`). The full dataset specifies signatures.
- **Specialization cost.** Fine-tuned to only emit C; it will not chat or do anything
  else, by design.

## Next steps

- Scale the dataset to ~15-30K pairs, every one compile-checked **and**
  behaviorally tested, with explicit signatures in each instruction.
- Full training run + behavioral eval of the scaled model.
- GGUF export for local inference.

---
Experimental project. Base model (c) Qwen team — `Qwen2.5-Coder-1.5B-Instruct`.