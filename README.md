# Tiny C Coder

An ultra-specialized tiny language model distilled to do exactly one job:
**turn structured natural language into C code.** Nothing else.

You describe a function in plain but precise English; the model emits a clean,
compiling C implementation. It is not a general assistant — it has been fine-tuned
until generic chatter is gone and the only thing it does is `request -> C`.

> **Status: full-build pipeline running.** A behaviorally-gated data generator +
> train/held-out split, validated end-to-end on an RTX 4070 Laptop (8 GB). Latest
> held-out behavioral eval: **10/12** from 144 verified training pairs. (The PoC
> showed why compiling alone lies: it said 12/12, the behavioral truth was 9/12.)
> Current: [`results/full_build_results.md`](results/full_build_results.md) ·
> PoC history: [`results/poc_results.md`](results/poc_results.md).

## Approach: distillation, not pretraining

A from-scratch tiny model would be worse than fine-tuning an existing one, so this
is **distillation**:

1. **Base:** `Qwen/Qwen2.5-Coder-1.5B-Instruct` (already speaks code + follows instructions).
2. **Data:** synthetic `(instruction -> C function)` pairs from a hand-written behavior
   pool. Every pair is gated by **compiling AND running its test harness against the
   reference** before it enters training. Instructions always pin the exact signature.
3. **Train:** **QLoRA** (4-bit NF4 base + LoRA r=16) so the whole thing fits in 8 GB VRAM.
4. **Eval:** a fixed set of held-out behaviors the model never trains on — generated C
   is compiled **and run** against a per-task test harness. Compilation alone is not trusted.

## Repo layout

```
.
├── README.md
├── train_qlora.py           # QLoRA SFT trainer (transformers 5.x)
├── eval_poc.py              # PoC: held-out generation + compile-only check
├── eval_behavioral.py       # PoC: held-out generation + compile AND run vs tests
├── behavioral_tests.py      # PoC per-task test harnesses
├── validate_refs.py         # sanity: every PoC test passes against its reference
├── setup/
│   └── c-llm-train-setup.sh # builds the uv/py3.12 env + downloads the base model
├── datagen/                 # behaviorally-gated data generator (full-build pipeline)
│   ├── build_data.py        # base behavior pool + compile/run verify gate
│   ├── behaviors_ext.py     # linked-list / tree / stack behaviors
│   ├── build_full.py        # train/eval split -> full_train.jsonl + full_eval.jsonl
│   └── run_eval.py          # reusable behavioral eval for any adapter
├── data/
│   ├── poc_pairs.py / poc_pairs2.py / build_dataset.py   # PoC dataset (hand-built)
│   ├── poc_train.jsonl / poc_eval.jsonl                  # PoC split
│   ├── full_train.jsonl     # 144 behaviorally-verified training pairs
│   └── full_eval.jsonl      # 12 held-out eval tasks (instruction + test + reference)
├── adapter/                 # PoC LoRA adapter (9/12); final model exported at the end
│   ├── adapter_config.json
│   └── adapter_model.safetensors
└── results/
    ├── poc_results.md               # PoC: loss curve, eval tables, samples
    ├── full_build_results.md        # full-build v1: 10/12 + failure analysis
    ├── eval_generations.jsonl / eval_poc.log
    ├── eval_behavioral_generations.jsonl / eval_behavioral.log
    └── full_eval_generations.jsonl
```

## Results (PoC) — why compiling lies

| Metric | Value |
|---|---|
| Training pairs | 68 (12 held out) |
| Compile rate (function in isolation) | 12/12 |
| Compile rate (vs testable signature) | 11/12 |
| **Behavioral pass rate (compile + run + correct)** | **9/12** |

The behavioral eval caught three things compile-only missed: `capitalize_first`
uppercases the first *letter* instead of the first *character*; `bsearch_rec` drifts
to a non-testable signature; `second_largest` breaks on negatives. Full breakdown in
[`results/poc_results.md`](results/poc_results.md).

## Full build (v1) — behaviorally-gated dataset

The scaled pipeline generates pairs from a hand-written behavior pool where **every
pair is gated by compiling AND running its test harness against the reference** before
it enters training (this auto-rejected a real bug in my own reference during
generation). A fixed set of 12 behaviors is held out as a benchmark.

| Metric | Value |
|---|---|
| Verified training pairs | 144 (36 behaviors x 4 phrasings) |
| Held-out eval tasks | 12 (never trained) |
| Training | QLoRA r=16, 12 epochs, ~289 s |
| Compile rate (held-out) | 11/12 |
| **Behavioral pass rate (held-out)** | **10/12** |

The two misses are specific and fixable: `nth_from_end` gets a two-pointer boundary
wrong (`while (q != NULL)` runs the cursor off the end at `n == 0`), and
`tree_height` hallucinates a non-standard `max()` instead of the ternary. More
verified breadth targets exactly these. Generated code + analysis in
[`results/full_build_results.md`](results/full_build_results.md).

## Reproduce

Requires a CUDA GPU (tested on RTX 4070 Laptop, 8 GB) and [`uv`](https://github.com/astral-sh/uv).

```bash
# 1. Build env (uv venv py3.12 + torch/transformers/peft/bitsandbytes + base model)
bash setup/c-llm-train-setup.sh            # -> ~/c-llm-train

# 2a. PoC dataset (hand-built)
python3 data/build_dataset.py
python3 validate_refs.py                   # expect 12/12

# 2b. Full behaviorally-gated dataset (run from datagen/, needs gcc)
cd datagen && python3 build_full.py        # -> full_train.jsonl + full_eval.jsonl

# 3. Train (run from the project root that contains models/ and data/)
venv/bin/python train_qlora.py --data full_train.jsonl --out out/full-lora \
    --epochs 12 --batch 2 --accum 4 --lr 2e-4 --r 16

# 4. Behavioral eval on the held-out benchmark
venv/bin/python datagen/run_eval.py --adapter out/full-lora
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

- **Format != correctness.** Compiling overstates quality every time we've measured
  it. Only the behavioral (run) number is trusted — currently 10/12 held-out.
- **Scaling in progress.** 144 verified pairs already generalize to 10/12; more
  behaviorally-gated breadth is the main lever to push higher.
- **Signature discipline.** Instructions pin an exact signature so outputs are
  testable and the model doesn't drift (the PoC's `bsearch_rec` failure).
- **Specialization cost.** Fine-tuned to only emit C; it will not chat or do anything
  else, by design.

## Next steps

- Expand the behavior pool (sorting, more string/math/bit/list/tree ops); every pair
  passes the same compile+run gate.
- Retrain + re-measure on the fixed held-out benchmark; push the behavioral number up.
- Export the best model to GGUF for local inference.

---
Experimental project. Base model (c) Qwen team — `Qwen2.5-Coder-1.5B-Instruct`.