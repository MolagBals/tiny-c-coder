# PoC Results

## Setup
- **Hardware:** fent-reactor — NVIDIA RTX 4070 Laptop (8 GB, sm_89), driver 620.85.02
- **Env:** Python 3.12 (uv) · torch 2.16.0+cu132 · transformers 5.27.1 · peft 0.22.0 ·
  bitsandbytes 0.51.0 · gcc 16.2.1
- **Base:** `Qwen/Qwen2.5-Coder-1.5B-Instruct`, loaded 4-bit NF4 + double quant, bf16 compute

## Data
- 80 unique hand-written `(instruction -> C)` pairs, **all passing** `gcc -std=c11 -Wall -Werror`.
- Seeded split (seed=42): **68 train / 12 held-out eval**.
- Category counts: array 21, linked_list 15, string 15, math 11, tree 9, bit 5, misc 2, memory 1, stack 1.

## Training (QLoRA SFT)
- LoRA r=16, alpha=32, dropout 0.05, targets `q/k/v/o_proj` + `gate/up/down_proj`.
- epochs 8 · per-device batch 2 · grad accum 4 (effective batch 8) · lr 2e-4 · bf16 · grad checkpointing.
- Prompt tokens masked with `-100` (loss only on the assistant/code span); padding labels `-100`.
- Runtime ~90 s.

### Loss curve
| point | loss |
|---|---|
| start | 0.428 |
| early | 0.256 |
| end | 0.00014 |
| epoch avg | 0.039 |

The near-zero final loss means the 68 pairs are essentially **memorized** — the
meaningful signal is the held-out eval below, not the training loss.

## Held-out evaluation (12 unseen instructions)
Greedy decode, max 400 new tokens. Each generation was compiled with
`gcc -std=c11 -Wall -Werror` **and** manually reviewed for correctness.

**Compile rate: 12/12. Semantically correct: ~10/12.**

| # | instruction (short) | compiles | correct | note |
|---|---|:--:|:--:|---|
| 1 | capitalize_first | Y | Y | clean generalization |
| 2 | bsearch_rec | Y | **N** | returns index relative to shifted pointer |
| 3 | is_sorted | Y | Y | |
| 4 | count_char | Y | Y | |
| 5 | factorial | Y | Y | |
| 6 | second_largest | Y | **N** | `m1=-1` init breaks on negative values |
| 7 | middle | Y | Y | correct two-pointer, returns 2nd middle |
| 8 | my_strcpy | Y | Y | |
| 9 | remove_duplicates_sorted | Y | Y | |
| 10 | free_list | Y | Y | |
| 11 | insertion_sort | Y | Y | |
| 12 | is_power_of_two | Y | Y | |

## Sample generation — correct
**IN:** Write middle that returns a pointer to the middle node of a singly linked list;
if there are two middle nodes, return the second one.

```c
struct Node { int val; struct Node *next; };

struct Node *middle(struct Node *head) {
    struct Node *fast = head;
    struct Node *slow = head;
    while (fast != NULL && fast->next != NULL) {
        fast = fast->next->next;
        slow = slow->next;
    }
    return slow;
}
```

## Sample generation — compiles but wrong
**IN:** Define bsearch_rec, the recursive version of binary search, returning the index
of target in a sorted array or -1.

```c
int bsearch_rec(const int *a, int n, int target) {
    if (n <= 0) {
        return -1;
    }
    int mid = n / 2;
    if (a[mid] == target) {
        return mid;
    } else if (target < a[mid]) {
        return bsearch_rec(a, mid, target);
    } else {
        return bsearch_rec(a + mid + 1, n - mid - 1, target); // pointer shifted,
    }                                                          // returned index is not
}                                                              // adjusted back -> wrong
```

It compiles, but in the right-half branch the array pointer is advanced while the
returned `mid` stays relative to the shifted array, so the absolute index is wrong.

## Interpretation
- The model learned the **task format and common C idioms** strongly: for instructions
  it never saw, it emits the right struct definitions, null-termination handling,
  two-pointer loops, and accumulator patterns.
- It does **not** reliably get subtle logic right (recursive index tracking, negative
  values). That is the expected ceiling for a ~1.5B model on 68 examples.
- **Conclusion:** the distillation approach is feasible and works. Quality scales with
  data volume and with behavioral (run-time) eval rather than compile-only eval.
  The next step is the full dataset.