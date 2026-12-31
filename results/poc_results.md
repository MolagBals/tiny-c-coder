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
Greedy decode, max 400 new tokens. Two eval passes:
- **Compile-only** (`eval_poc.py`): compile the generated function in isolation.
- **Behavioral** (`eval_behavioral.py`): compile `[generated + test harness]` and
  **run** it; the harness returns 0 only if the function is correct on known inputs.
  Each harness was first sanity-checked against its reference implementation
  (`validate_refs.py` -> 12/12), so a failure means the *model* is wrong, not the test.

### Compile-only
**12/12 compile** — but this is the optimistic number. It only proves the function is
syntactically valid, not that it does the right thing.

### Behavioral (the honest metric)
**9/12 pass.** Three failures:

| # | task | compiles | runs correct | why it failed |
|---|---|:--:|:--:|---|
| 1 | capitalize_first | Y | **N** | uppercases first *letter* anywhere (`"1abc"` -> `"1Abc"`); spec says first *character* |
| 2 | bsearch_rec | **N** | N | signature `(a,n,target)` != testable `(a,lo,hi,target)`; also returns indices relative to a shifted pointer |
| 6 | second_largest | Y | **N** | runner-up initialized to `-1`, breaks on negative values |
| 3,4,5,7,8,9,10,11,12 | is_sorted, count_char, factorial, middle, my_strcpy, remove_duplicates_sorted, free_list, insertion_sort, is_power_of_two | Y | Y | correct |

**Takeaway:** compile-only said 12/12; behavioral says **9/12**. Running the code caught
a semantic deviation (`capitalize_first`) and a signature drift (`bsearch_rec`) that
compilation could not see.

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
  two-pointer loops, and accumulator patterns. 9/12 held-out tasks are fully correct.
- It does **not** reliably get subtle things right: semantic edge cases
  (`capitalize_first` on a non-letter-first string), signature conformance
  (`bsearch_rec`), and value-range bugs (`second_largest` on negatives). That is the
  expected ceiling for a ~1.5B model on 68 examples.
- **Compile-only eval overstates quality** (12/12 vs the true 9/12). Behavioral
  eval — actually running the generated C — is the metric that matters, and it is now
  part of the pipeline's quality gate.
- **Conclusion:** the distillation approach is feasible and works. Quality scales with
  data volume, explicit signatures in instructions, and behavioral (run-time) testing.
  The next step is the full dataset with all three.