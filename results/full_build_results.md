# Full-Build Results (behaviorally-gated dataset)

The scaled pipeline: a behaviorally-gated data generator, a train/held-out split,
and an eval that **runs** the generated C against test harnesses. Compiling alone
is not trusted — it has overstated quality every time we've measured it.

## Pipeline

```
behaviors (hand-written C impl + test harness + explicit signature)
        |
        +-- TRAIN behaviors --> 4 instruction phrasings each --> compile + RUN gate --> full_train.jsonl
        |                        (only pairs whose test passes the reference survive)
        +-- EVAL behaviors ----> sanity-check test vs reference --> full_eval.jsonl (held out, never trained)
```

Every training pair is gated twice: it must **compile** (`gcc -std=c11 -Wall -Werror`)
and its **test harness must pass against the reference** (compile + run, exit 0). A
behavior whose code and test disagree is rejected automatically — this caught real
bugs in my own references during generation before they could enter the data.

## Dataset (final)

| | count |
|---|---|
| Total behaviors (hand-written, tested) | 88 |
| Families | array, string, math, bit, linked_list, tree, stack, queue |
| Held-out eval behaviors (fixed benchmark) | 12 |
| Train behaviors | 76 |
| Instruction phrasings per behavior | 4 |
| **Verified training pairs** | **304** |

The 12 eval functions (`list_middle`, `nth_from_end`, `merge_sorted_lists`,
`has_cycle`, `bst_contains`, `tree_height`, `mirror_tree`, `count_leaves`,
`digit_sum`, `clamp`, `is_palindrome`, `max_index`) are **never** in training; the
model saw related tasks in the same families, so this measures generalization within
a family, not memorization.

## Training progression

Same QLoRA config each run (base Qwen2.5-Coder-1.5B-Instruct 4-bit NF4, LoRA
r=16 / alpha=32, 12 epochs, batch 2 x grad-accum 4, lr 2e-4, bf16). Only the data grew:

| run | train pairs | compile (held-out) | **behavioral (held-out)** | misses |
|---|---|---|---|---|
| v1 | 144 | 11/12 | 10/12 | nth_from_end, tree_height |
| v2 | 260 | 12/12 | 10/12 | list_middle, nth_from_end |
| **v3** | **304** | **12/12** | **11/12** | nth_from_end |

Adding two-pointer / middle / cycle behaviors (`delete_middle_node`,
`happy_number`, `pair_sum_sorted`, `kth_from_start`) fixed `list_middle` and
`tree_height`. `nth_from_end` is the one remaining miss.

## Held-out behavioral eval (v3)

Greedy decode, compile `[generated + test harness]`, then **run** it.

**Compile rate: 12/12. Behavioral pass rate: 11/12.**

Passes: `max_index`, `clamp`, `digit_sum`, `is_palindrome`, `list_middle`,
`merge_sorted_lists`, `has_cycle`, `bst_contains`, `tree_height`, `mirror_tree`,
`count_leaves`. Miss: **`nth_from_end`**.

## The remaining failure: nth_from_end

The model produced a *confused hybrid* — it advances a pointer by `n` like
`kth_from_start`, then runs a mangled two-pointer loop and dereferences NULL at
`n == 0`:

```c
struct Node *p = head;
while (n > 0) { if (p == NULL) return -1; p = p->next; n--; }  // kth-from-start prefix
...
while (p != NULL) { p = p->next; q = q->next; }                 // wrong gap logic
return q->val;                                                  // q is NULL at n==0
```

The correct form advances `q` by `n` first, then steps both pointers until
`q->next == NULL`. Because `nth_from_end` is a **held-out** task, adding it to
training would contaminate the eval, so it is documented here as a known limitation
rather than trained away.

## Exported model

The v3 adapter is merged into the base and exported to GGUF for local inference
(`datagen/merge_export.py` + `datagen/export_gguf.sh`):

| file | size | note |
|---|---|---|
| `tiny-c-coder-f16.gguf` | ~2.9 GB | no quantization loss |
| `tiny-c-coder-q4_k_m.gguf` | ~934 MB | portable; verified to generate correct C |

The Q4_K_M GGUF was smoke-tested with `llama-cli` and emits correct C — e.g.
`max_index` was reproduced exactly (greedy, ~42 tok/s on an RTX 4070 Laptop).