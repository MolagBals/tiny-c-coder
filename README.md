# Tiny C Coder

An ultra-specialized tiny language model distilled to do exactly one job:
**turn structured natural language into C code.** Nothing else.

You describe a function in plain but precise English; the model emits a clean,
compiling C implementation. It is not a general assistant — it has been fine-tuned
until generic chatter is gone and the only thing it does is `request -> C`.

> **Status: full build complete, model exported.** Behaviorally-gated data generator +
> train/held-out split, validated end-to-end on an RTX 4070 Laptop (8 GB). Final
> held-out behavioral eval: **11/12** on the original benchmark and **19/28** on the
> expanded 28-task benchmark (compile 25/28), from **304 verified training pairs**, exported
> to GGUF. Runs at **~202 decode tok/s** on the RTX 4070 via ik_llama.cpp (CUDA). (The PoC
> showed why compiling alone lies: it said 12/12, the behavioral truth was 9/12.)
> Results: [`results/full_build_results.md`](results/full_build_results.md) ·
> Expanded benchmark + inference engine:
> [`results/expanded_benchmark_and_inference.md`](results/expanded_benchmark_and_inference.md) ·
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
5. **Export:** merge the adapter into the base and convert to **GGUF** for local inference.

## Repo layout

```
.
├── README.md
├── chat.sh                  # local chat launcher (auto-detects engine + weights)
├── chat_repl.py             # Ollama-style terminal REPL (streaming) used by chat.sh
├── train_qlora.py           # QLoRA SFT trainer (transformers 5.x)
├── eval_poc.py              # PoC: held-out generation + compile-only check
├── eval_behavioral.py       # PoC: held-out generation + compile AND run vs tests
├── behavioral_tests.py      # PoC per-task test harnesses
├── validate_refs.py         # sanity: every PoC test passes against its reference
├── setup/
│   └── c-llm-train-setup.sh # builds the uv/py3.12 env + downloads the base model
├── datagen/                 # behaviorally-gated data generator + export pipeline
│   ├── build_data.py        # base behavior pool + compile/run verify gate
│   ├── behaviors_ext.py     # linked-list / tree / stack behaviors
│   ├── behaviors_ext2.py    # sorting / binary search / more string-math-bit ops
│   ├── behaviors_ext3.py    # two-pointer / middle / cycle behaviors (fixed the weak spot)
│   ├── behaviors_eval_ext.py # 16 extra held-out eval behaviors (benchmark 12 -> 28)
│   ├── build_full.py        # train/eval split -> full_train.jsonl + full_eval.jsonl
│   ├── run_eval.py          # reusable behavioral eval for any adapter
│   ├── merge_export.py      # merge LoRA adapter into the base model
│   └── export_gguf.sh       # merge -> convert to GGUF -> quantize (Q4_K_M)
├── data/
│   ├── poc_pairs.py / poc_pairs2.py / build_dataset.py   # PoC dataset (hand-built)
│   ├── poc_train.jsonl / poc_eval.jsonl                  # PoC split
│   ├── full_train.jsonl     # 304 behaviorally-verified training pairs
│   └── full_eval.jsonl      # 28 held-out eval tasks (instruction + test + reference)
├── adapter/                 # trained LoRA adapter (v3, the shipped model)
│   ├── adapter_config.json
│   └── adapter_model.safetensors
└── results/
    ├── poc_results.md               # PoC: loss curve, eval tables, samples
    ├── full_build_results.md        # full build: progression v1->v3, 11/12, export
    ├── eval_generations.jsonl / eval_poc.log
    ├── eval_behavioral_generations.jsonl / eval_behavioral.log
    ├── full_eval_generations.jsonl          # v1 generations
    └── full3_eval_generations.jsonl / eval_full3.log   # v3 generations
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

## Full build — behaviorally-gated dataset (final: v3)

The scaled pipeline generates pairs from a hand-written behavior pool where **every
pair is gated by compiling AND running its test harness against the reference** before
it enters training (this auto-rejected real bugs in my own references during
generation). A fixed set of 12 behaviors is held out as a benchmark. Same QLoRA config
each run; only the data grew:

| run | train pairs | compile (held-out) | **behavioral (held-out)** |
|---|---|---|---|
| v1 | 144 | 11/12 | 10/12 |
| v2 | 260 | 12/12 | 10/12 |
| **v3** | **304** | **12/12** | **11/12** |

Adding two-pointer / middle / cycle behaviors fixed `list_middle` and `tree_height`.
The one remaining miss, `nth_from_end`, is a held-out task — training on it would
contaminate the eval, so it's documented as a known limitation rather than trained away.

Because 12 tasks is noisy, the benchmark was **expanded to 28 held-out tasks**; v3 scores
**19/28 behavioral (25/28 compile)** there — a lower-variance, more honest number than the
12-task 11/12. Per-task breakdown + analysis in
[`results/expanded_benchmark_and_inference.md`](results/expanded_benchmark_and_inference.md).
Generated code + analysis in [`results/full_build_results.md`](results/full_build_results.md).

## Reproduce

Requires a CUDA GPU (tested on RTX 4070 Laptop, 8 GB) and [`uv`](https://github.com/astral-sh/uv).

```bash
# 1. Build env (uv venv py3.12 + torch/transformers/peft/bitsandbytes + base model)
bash setup/c-llm-train-setup.sh            # -> ~/c-llm-train

# 2. Full behaviorally-gated dataset (run from datagen/, needs gcc)
cd datagen && python3 build_full.py        # -> full_train.jsonl (304) + full_eval.jsonl (12)

# 3. Train (run from the project root that contains models/ and data/)
venv/bin/python train_qlora.py --data full_train.jsonl --out out/full3-lora \
    --epochs 12 --batch 2 --accum 4 --lr 2e-4 --r 16

# 4. Behavioral eval on the held-out benchmark
venv/bin/python datagen/run_eval.py --adapter out/full3-lora

# 5. Export to GGUF (merge -> convert -> quantize)
bash datagen/export_gguf.sh                # -> tiny-c-coder-f16.gguf + tiny-c-coder-q4_k_m.gguf
```

The trainer targets **transformers 5.x** (`Trainer(processing_class=...)`, not `tokenizer=`).

## Using the model

**Easiest — local chat interface (`chat.sh`):** from a directory holding the GGUF and an
inference engine (the ik_llama.cpp wheel, a llama.cpp build, or llama.cpp on PATH), run:

```bash
./chat.sh            # Ollama-style terminal chat (default)
./chat.sh --web      # or the browser chat UI at http://127.0.0.1:8080
```

It auto-detects the model (`tiny-c-coder-q4_k_m.gguf`, else any `*.gguf` here / in
`models/` / `out/`) and the engine, starts `llama-server`, and drops you into a streaming
terminal REPL (`>>>` prompt, `/bye` to quit, `/clear` to reset). The terminal chat is the
default since the model is code-only; `--web` opens the browser UI instead. `--port`,
`--ctx`, `--model` and `--engine-bin` override the defaults.

**GGUF (llama.cpp / Ollama / LM Studio):** the exported `tiny-c-coder-q4_k_m.gguf`
(~934 MB) or `tiny-c-coder-f16.gguf` (~2.9 GB) run anywhere llama.cpp runs. On an RTX 4070
Laptop, **ik_llama.cpp (CUDA) decodes at ~202 tok/s** (~4.8x a CPU llama.cpp build) — see
[`results/expanded_benchmark_and_inference.md`](results/expanded_benchmark_and_inference.md).
Verified:

```bash
llama-cli -m tiny-c-coder-q4_k_m.gguf --jinja \
  -p "Write a C function with signature int max_index(const int *a, int n) that returns the index of the maximum element." \
  -n 220 --temp 0
```

**LoRA adapter (this repo's `adapter/`, the v3 model):**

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
model = PeftModel.from_pretrained(base, "adapter")
```

## Honest limitations

- **Format != correctness.** Compiling overstates quality every time we've measured
  it. Only the behavioral (run) number is trusted — currently **11/12** on the original
  benchmark and **19/28** on the expanded one.
- **One known miss.** `nth_from_end` (a held-out two-pointer task) is generated as a
  confused kth-from-start/two-pointer hybrid that dereferences NULL at `n == 0`. It's
  left as-is because training on a held-out task would defeat the eval.
- **Signature discipline.** Instructions pin an exact signature so outputs are
  testable and the model doesn't drift (the PoC's `bsearch_rec` failure).
- **Specialization cost.** Fine-tuned to only emit C; it will not chat or do anything
  else, by design.

## Next steps (if pushing further)

- More behaviorally-gated breadth (the gate keeps the data honest while scaling) — the
  expanded benchmark shows the current gap is generalization to re-skinned variants.
- ~~A larger held-out benchmark~~ — done: 12 -> 28 tasks (see
  [`results/expanded_benchmark_and_inference.md`](results/expanded_benchmark_and_inference.md)).
- Higher LoRA rank / longer training, or a 3B base within the 8 GB budget.

---
Experimental project. Base model (c) Qwen team — `Qwen2.5-Coder-1.5B-Instruct`.