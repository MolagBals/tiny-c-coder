# Expanded benchmark + inference engine

This extends [`full_build_results.md`](full_build_results.md) with two things: a **larger
held-out benchmark** (12 -> 28 tasks) for a lower-variance quality number, and the
**fastest inference engine** found for the exported GGUF, with decode-throughput
measurements and a ceiling analysis.

## 1. Expanded held-out benchmark (28 tasks)

The original benchmark held out 12 behaviors. Twelve tasks is noisy (a single miss moves the
rate by ~8 points), so it was expanded to **28 held-out tasks** by adding 16 new behaviors
the model never trains on. Every new task's reference + test harness passes the same
compile-and-run gate as the training data before entering the benchmark (the gate caught two
real bugs in my new references during generation: an unbalanced-tree test case, and a dead
`stack` array flagged by `-Wunused-but-set-variable`).

**v3 result on the expanded benchmark: 19/28 behavioral, 25/28 compile.**

| # | task | compile | run | verdict |
|---|------|---------|-----|---------|
| 1 | max_index | Y | Y | PASS |
| 2 | clamp | Y | Y | PASS |
| 3 | digit_sum | Y | Y | PASS |
| 4 | is_palindrome | Y | Y | PASS |
| 5 | list_middle | Y | Y | PASS |
| 6 | nth_from_end | Y | N | FAIL |
| 7 | merge_sorted_lists | Y | Y | PASS |
| 8 | has_cycle | Y | Y | PASS |
| 9 | bst_contains | Y | Y | PASS |
| 10 | tree_height | Y | Y | PASS |
| 11 | mirror_tree | Y | Y | PASS |
| 12 | count_leaves | Y | Y | PASS |
| 13 | rotate_array | Y | N | FAIL |
| 14 | merge_sorted_arrays | Y | Y | PASS |
| 15 | count_negatives | Y | Y | PASS |
| 16 | count_vowels | Y | Y | PASS |
| 17 | remove_char | Y | Y | PASS |
| 18 | to_title_case | N | N | FAIL |
| 19 | count_digits | Y | N | FAIL |
| 20 | is_perfect_square | Y | N | FAIL |
| 21 | ceil_div | Y | Y | PASS |
| 22 | highest_set_bit | Y | N | FAIL |
| 23 | reverse_byte | Y | N | FAIL |
| 24 | delete_duplicates_sorted_list | Y | Y | PASS |
| 25 | palindrome_list | Y | Y | PASS |
| 26 | is_balanced_tree | N | N | FAIL |
| 27 | tree_diameter | N | N | FAIL |
| 28 | is_valid_parens | Y | Y | PASS |

### Reading the number honestly

- Original 12 tasks: **11/12** (only `nth_from_end` fails) — unchanged.
- New 16 tasks: **8/16**.
- **19/28 = 68%** is the truer generalization number. The old 11/12 = 92% was optimistic
  because 12 tasks is a small, forgiving sample. The bigger benchmark exposes the real
  limits: the model nails the patterns it trained near, but stumbles on held-out variants
  with different edge cases (`count_digits`, `highest_set_bit`, `reverse_byte`,
  `is_perfect_square`, `rotate_array`) and hallucinates helper functions on the recursion
  tasks (`is_balanced_tree`, `tree_diameter` — compile errors in a generated `height`
  helper) and string tasks (`to_title_case`).

This is the expected behavior of a 1.78 B model distilled on ~300 narrow pairs: it learns
the trained families well, but generalization to arbitrarily re-skinned variants is bounded.
Closing the gap means more behaviorally-gated breadth (the gate keeps it honest while
scaling), not more epochs on the same data.

## 2. Fastest inference engine: ik_llama.cpp

### Finding it (X research)

Searching X for a fast, **GGUF-agnostic** engine ("like strata, but not Qwen-only — works
with any GGUF") surfaced a consistent single-stream speed ranking on recent NVIDIA cards:
**ik_llama.cpp >= llama.cpp (head) > LM Studio > Ollama**. ik_llama.cpp is a llama.cpp fork
with mature speculative decoding, flash attention and KV quantization tuned together, and it
reads standard GGUF (any model, not just Qwen). Other GGUF-agnostic options seen: `aci-cpp`
(a llama.cpp fork) and `RustingStrata` (Rust, GGUF). ik_llama.cpp was the clear pick:
fastest, GGUF-agnostic, llama.cpp-compatible.

### Running it without a CUDA toolkit

The training box has no `nvcc` and no system CUDA libs (torch only works because it bundles
its own runtime). Rather than build from source, the prebuilt
[oobabooga/llama-cpp-binaries](https://github.com/oobabooga/llama-cpp-binaries) wheel ships
the **full ik_llama.cpp binary set + bundled CUDA 13 libs** — no toolkit required:

```bash
# on the training box (RTX 4070 Laptop, driver 620.x)
uv venv infer-venv --python 3.12
uv pip install --python infer-venv/bin/python \
  "https://github.com/oobabooga/llama-cpp-binaries/releases/download/v0.138.0/ik_llama_cpp_binaries-0.138.0%2Bcu131-py3-none-linux_x86_64.whl"

BIN=infer-venv/lib/python3.12/site-packages/ik_llama_cpp_binaries/bin
export LD_LIBRARY_PATH="$BIN"   # libggml.so, libllama.so, libcudart.so.13, libcublas.so.13
"$BIN/llama-bench" -m tiny-c-coder-q4_k_m.gguf -ngl 99 -p 128 -n 128 -r 6
```

The wheel ships `llama-bench`, `llama-cli`, `llama-server` and `llama-lookup` (n-gram
speculative decoding), plus the shared libs.

### Decode throughput + ceiling

`llama-bench`, tg128 (decode), median of 6 runs, RTX 4070 Laptop (sm_89, 7.8 GB VRAM):

| config | decode t/s | note |
|---|---|---|
| llama.cpp (CPU build, earlier smoke) | ~42 | baseline |
| **ik_llama.cpp CUDA, baseline** | **202.8 +/- 0.9** | **~4.8x the CPU baseline** |
| ik_llama.cpp CUDA + flash-attn | 203.1 +/- 0.4 | noise — no gain |
| ik_llama.cpp CUDA + KV q8_0 | 199.1 +/- 0.4 | slightly worse at short ctx |

Prompt processing: ~6095 t/s (pp128). CUDA graphs confirmed active in the run log.

**Ceiling:** decode on a dense model is weight-read bound. Q4_K_M is ~1.17 GB and every
weight is read per token, so 202 t/s x 1.17 GB ~= **236 GB/s effective read bandwidth** —
about **92% of the RTX 4070 Laptop's ~256 GB/s** theoretical. Flash-attn and KV-quant land
inside noise (they help attention/KV, not the dominant weight reads), so **~202 t/s is the
practical decode ceiling for Q4_K_M on this GPU.** Going faster would need a smaller quant
(a quality trade) or speculative decoding (output-dependent), not a config flag.

### Correctness check

End-to-end through the ik engine (temp 0), the model emits correct C:

```c
int add(int a, int b) {
    return a + b;
}
```

The GGUF is byte-identical to the CPU-tested export, and ik_llama.cpp is a llama.cpp fork
reading the same format, so outputs match the verified CPU path — only speed changes.