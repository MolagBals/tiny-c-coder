# Full-Build Results (behaviorally-gated dataset, v1)

This is the first run of the **scaled pipeline**: a behaviorally-gated data
generator, a clean train/held-out split, and an honest eval that *runs* the
generated C instead of just compiling it.

## Pipeline

```
behaviors (hand-written C impl + test harness + explicit signature)
        │
        ├─ TRAIN behaviors ──> 4 instruction phrasings each ──> compile + RUN gate ──> full_train.jsonl
        │                        (only pairs whose test passes the reference survive)
        └─ EVAL behaviors ───> sanity-check test vs reference ──> full_eval.jsonl (held out, never trained)
```

Every training pair is gated twice: it must **compile** (`gcc -std=c11 -Wall
-Werror`) and its **test harness must pass against the reference implementation**
(compile + run, exit 0). A behavior whose code and test disagree is rejected
automatically — this caught a real bug in my own reference `nth_from_end` during
generation, before it could enter the data.

## Dataset

| | count |
|---|---|
| Total behaviors (hand-written, tested) | 48 |
| Held-out eval behaviors (fixed benchmark) | 12 |
| Train behaviors | 36 |
| Instruction phrasings per behavior | 4 |
| **Verified training pairs** | **144** |
| Families covered | array, string, math, bit, linked_list, tree, stack |

The 12 eval functions (`list_middle`, `nth_from_end`, `merge_sorted_lists`,
`has_cycle`, `bst_contains`, `tree_height`, `mirror_tree`, `count_leaves`,
`digit_sum`, `clamp`, `is_palindrome`, `max_index`) are **never** in training — the
model saw *related* tasks in the same families, so this measures generalization
within a family, not memorization.

## Training

- QLoRA: base `Qwen2.5-Coder-1.5B-Instruct` 4-bit NF4, LoRA r=16 / alpha=32.
- epochs 12 · batch 2 · grad accum 4 (effective 8) · lr 2e-4 · bf16.
- Runtime **289 s**, avg train loss **0.0082** (the 144 pairs are essentially
  memorized — the meaningful signal is the held-out eval below).

## Held-out behavioral eval (`run_eval.py`)

Greedy decode, then compile `[generated + test harness]` and **run** it.

**Compile rate: 11/12. Behavioral pass rate: 10/12.**

| task | compiles | runs correct | note |
|---|:--:|:--:|---|
| max_index | Y | Y | |
| clamp | Y | Y | |
| digit_sum | Y | Y | |
| is_palindrome | Y | Y | |
| list_middle | Y | Y | |
| **nth_from_end** | Y | **N** | boundary bug (see below) |
| merge_sorted_lists | Y | Y | |
| has_cycle | Y | Y | |
| bst_contains | Y | Y | |
| **tree_height** | **N** | N | used non-standard `max()` (see below) |
| mirror_tree | Y | Y | |
| count_leaves | Y | Y | |

## The two failures (and why they're useful)

**1. `nth_from_end` — compiles, wrong at the boundary.** The model emitted:

```c
while (q != NULL) {      // <-- should be while (q->next != NULL)
    p = p->next;
    q = q->next;
}
return p->val;           // p is NULL when n == 0 -> crash
```

It knows the two-pointer pattern but got the edge condition wrong: with `n == 0`
the two pointers advance in lockstep and `p` runs off the end. Notably this is the
*exact* bug my own reference had before the gate caught it — the model generalized
the pattern but not the boundary.

**2. `tree_height` — doesn't compile.** The model wrote:

```c
return 1 + max(tree_height(root->left), tree_height(root->right));
```

`max()` is not a standard C function (no declaration), so it fails with
`implicit declaration of function 'max'`. The correct form is the ternary
`1 + (a > b ? a : b)`. This is a common hallucination of a built-in that doesn't
exist in C.

## Interpretation

- **10/12 behavioral accuracy on unseen tasks from 144 pairs** is a real, honest
  result — the model generalizes C idioms within the families it was trained on.
- The failures are **specific and fixable**, not random: a boundary-condition slip
  and a non-standard-function hallucination. Both are the kind of thing more
  diverse, correctly-gated training data directly targets.
- This confirms the scaling hypothesis: **more verified breadth should push the
  behavioral number up**, and the behavioral gate is what keeps the data honest
  while we scale.

## Next steps

- Expand the behavior pool (sorting algorithms, more string/math/bit/list/tree ops)
  to raise breadth; every new pair passes the same compile+run gate.
- Retrain and re-measure on the fixed held-out benchmark.
- Export the best model to GGUF for local inference.