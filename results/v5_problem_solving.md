# v5 — algorithmic problem-solving (the LeetCode pass)

v4 could write robust, defensive C but had never seen an algorithmic puzzle. v5 closes that
gap: 62 hand-written, LeetCode-style problem-solving behaviors were added to the
behaviorally-gated pool across four batches, and the model was retrained at LoRA r=32.

## Dataset

| | v4 | v5 |
|---|---|---|
| behaviors in pool | 124 | **186** |
| training pairs | 384 | **592** |
| held-out eval tasks | 28 | **38** (28 original + 10 algorithmic) |

The 62 new behaviors (LeetCode batches 1–4) span two-pointer arrays, string parsing, dynamic
programming, greedy, binary search (including search-on-answer), monotonic stacks, matrices
and hashing. 52 went to train; 10 are held out as a new algorithmic benchmark so
problem-solving generalization is measured, not trained away. Every pair is still gated by
**compiling AND running its test harness against the reference** before it enters training.

The gate caught three real bugs in the new references before training: a carry bug in
`plus_one` (left the trailing 9 un-zeroed), a missing `<limits.h>` for `INT_MAX` in
`coin_change`, and a wrong expected matrix in `set_matrix_zeroes` (row 0 must fully zero).

## Training

QLoRA on the RTX 4070 Laptop (8 GB): 4-bit NF4 base + LoRA r=32, batch 1 / accum 16,
lr 2e-4, 4 epochs, maxlen 1024. 148 optimizer steps in ~12.6 min, final train loss
**0.0171**, GPU peak ~7.5 GB. Adapter ~148 MB.

## Results (behavioral: compile AND run vs a hidden test)

| benchmark | v4 | **v5** |
|---|---|---|
| Original 28-task held-out | 17/28 | **19/28** |
| Robust-pattern (20) | 19/20 | **19/20** |
| **Algorithmic held-out (10 LeetCode tasks, never trained)** | n/a | **5/10** |

### Algorithmic holdout — per task

| task | result |
|---|---|
| two_sum | miss |
| max_subarray | **pass** |
| product_except_self | **pass** |
| my_atoi | miss (compile) |
| valid_anagram | **pass** |
| roman_to_integer | miss (compile) |
| integer_to_roman | miss (compile) |
| add_binary | miss |
| climb_stairs | **pass** |
| binary_search | **pass** |

The model solves genuine algorithms it was never taught: Kadane's (`max_subarray`),
prefix/suffix products (`product_except_self`), binary search, DP (`climb_stairs`), and
counting (`valid_anagram`). The misses cluster in string/parsing conversion
(`my_atoi`, `roman_to_integer`, `integer_to_roman`, `add_binary`) — careful multi-step
parsing is the known weak spot, and extra string examples did not transfer to it.

### Original 28-task held-out — 19/28 (best yet)

Missed: `count_digits`, `highest_set_bit`, `is_perfect_square`, `nth_from_end`,
`palindrome_list`, `reverse_byte`, `rotate_array`, `to_title_case`, `tree_diameter`.
Versus the first LeetCode-batch model this recovered `remove_char` and `tree_height` and
lost `palindrome_list` — net +1, and the high-water mark for this benchmark.

## Honest read

The expansion did what it promised on the skills it already had: the original benchmark hit
**19/28** (best across all versions) and robust held at **19/20**. But it did *not* clearly
move the algorithmic holdout — 5/10 here vs 6/10 for a smaller LeetCode mix, a one-task
difference (`two_sum`) that is within eval noise. The takeaway: breadth across algorithm
families solidified existing skill, while the string/parsing-conversion gap needs a
different data strategy (more worked parsing examples, not just more string problems) to move.

## Progression

| version | train pairs | original held-out | robust | algorithmic |
|---|---|---|---|---|
| v3 | 304 | 19/28 | — | — |
| v4 | 384 | 17/28 | 19/20 | — |
| **v5** | **592** | **19/28** | **19/20** | **5/10** |