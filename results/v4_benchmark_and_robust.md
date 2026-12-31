# v4 — robust / defensive C (the "hardening" release)

This release folds a batch of 20 hand-written **robust/defensive-C** behaviors into the
behaviorally-gated training pool and retrains. The batch targets the failure patterns a
tiny model actually makes: missing NULL-pointer guards, overflow checks done *after* the
operation (undefined behavior in C), invented features beyond the spec, and shift/bounds UB.

## What changed
- **Training pool 304 -> 384 pairs** (20 robust behaviors x 4 instruction phrasings).
- **Every reference gated** (`gcc -std=c11 -Wall -Werror` compile **and** run of its test
  harness). The gate caught 5 real bugs in the new references before training: enum-semicolon
  placement, a stray token, two wrong expected values, and a mismatched quote.
- PRELUDE gained `<limits.h>` (for `INT_MIN`/`INT_MAX` in `saturating_sub_int`).
- **LoRA rank r=16 -> r=32** (adapter ~148 MB) so the model can hold the original families
  *and* the robust patterns; `--batch 1 --accum 16` (effective batch 16) to fit 8 GB VRAM.

## Results (behavioral: compile **and** run)

### Robust-pattern benchmark (the 20 new behaviors): **19/20**
Only `saturating_sub_int` missed (a compile slip). The model now reliably emits NULL-guarded,
overflow-safe C — `safe_add_size`, `dup_bytes`, `slice_copy`, `parse_u32_strict`, `rotr32`,
`vec_push`, `cmp_bytes_ct`, `ring_init`, and the rest all pass.

### Original 28-task held-out benchmark: **17/28** (24/28 compile)
vs v3's 19/28. Adding the robust data shifted the shared representation enough to regress two
held-out tasks:
- `tree_height` reverts to `fmax()` (a double math fn, not int-safe) instead of integer compare.
- `palindrome_list` gains the NULL guard but its comparison logic has a bug.

`list_middle` and `remove_char` (which regressed in the r=16 run) were **recovered by r=32**.

## Trade-off
v4 is a net capability gain over v3: it gains robust/defensive-C skill (19/20) that v3 lacked
entirely, at the cost of 2 original-family held-out tasks (17/28 vs 19/28). For the intended
use — structured NL -> robust C — this is a win.

## Inference (ik_llama.cpp CUDA, RTX 4070 Laptop)
Q4_K_M GGUF (~1.09 GiB): **~183 t/s** decode (tg128), loads on CUDA, same size class as v3.

## Reproduce
```
# train (r=32, effective batch 16)
venv/bin/python train_qlora.py --data datagen/full_train.jsonl --out out/full5-lora --r 32 --batch 1 --accum 16
# eval
venv/bin/python run_eval.py --adapter out/full5-lora --eval datagen/full_eval.jsonl
venv/bin/python run_eval.py --adapter out/full5-lora --eval datagen/robust_eval.jsonl
# export
venv/bin/python merge_export.py --adapter out/full5-lora --out out/full5-merged
venv/bin/python llama.cpp/convert_hf_to_gguf.py out/full5-merged --outtype f16 --outfile out/model-f16.gguf
llama.cpp/build/bin/llama-quantize out/model-f16.gguf out/model-q4_k_m.gguf Q4_K_M
```
