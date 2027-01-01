#!/usr/bin/env python3
"""Build the FULL train/eval datasets from the behavior pool.

- Splits behaviors into a FIXED held-out EVAL benchmark and the rest TRAIN.
- TRAIN: generates phrased instruction->code pairs, each compile+behavior verified.
- EVAL: one clear instruction + test harness + reference code per held-out behavior;
  each eval test is sanity-checked to pass against its reference first.

Outputs full_train.jsonl (instruction->code) and full_eval.jsonl (instruction+test+ref).
"""
import json
import os

from build_data import BEHAVIORS, INSTR_TEMPLATES, verify
from behaviors_ext import BEHAVIORS as BEHAVIORS_EXT
from behaviors_ext2 import BEHAVIORS as BEHAVIORS_EXT2
from behaviors_ext3 import BEHAVIORS as BEHAVIORS_EXT3
from behaviors_eval_ext import BEHAVIORS as BEHAVIORS_EVAL_EXT
from behaviors_robust import BEHAVIORS as BEHAVIORS_ROBUST
from behaviors_leet import BEHAVIORS as BEHAVIORS_LEET
from behaviors_leet2 import BEHAVIORS as BEHAVIORS_LEET2
from behaviors_leet3 import BEHAVIORS as BEHAVIORS_LEET3
from behaviors_leet4 import BEHAVIORS as BEHAVIORS_LEET4

HERE = os.path.dirname(os.path.abspath(__file__))
POOL = (BEHAVIORS + BEHAVIORS_EXT + BEHAVIORS_EXT2 + BEHAVIORS_EXT3
        + BEHAVIORS_EVAL_EXT + BEHAVIORS_ROBUST
        + BEHAVIORS_LEET + BEHAVIORS_LEET2
        + BEHAVIORS_LEET3 + BEHAVIORS_LEET4)

# Fixed held-out behavioral benchmark — these functions are NEVER trained on.
# Spread across families so the eval probes generalization within each family.
EVAL_FNS = {
    "list_middle", "nth_from_end", "merge_sorted_lists", "has_cycle",
    "bst_contains", "tree_height", "mirror_tree", "count_leaves",
    "digit_sum", "clamp", "is_palindrome", "max_index",
    # expanded benchmark: 16 more held-out tasks
    "rotate_array", "merge_sorted_arrays", "count_negatives",
    "count_vowels", "remove_char", "to_title_case",
    "count_digits", "is_perfect_square", "ceil_div",
    "highest_set_bit", "reverse_byte",
    "delete_duplicates_sorted_list", "palindrome_list",
    "is_balanced_tree", "tree_diameter", "is_valid_parens",
    # problem-solving (LeetCode) holdout benchmark: 10 unseen algorithmic tasks.
    # Fairness: every held-out category keeps training counterparts, so the eval
    # measures generalization within a family, not an unseen paradigm. dp is still
    # trained via house_robber, search via search_insert, greedy via jump_game.
    "two_sum", "max_subarray", "product_except_self", "my_atoi",
    "valid_anagram", "roman_to_integer", "integer_to_roman", "add_binary",
    "climb_stairs", "binary_search",
}


def main():
    eval_behaviors = [b for b in POOL if b["fn"] in EVAL_FNS]
    train_behaviors = [b for b in POOL if b["fn"] not in EVAL_FNS]
    print(f"pool={len(POOL)}  train_behaviors={len(train_behaviors)}  eval_behaviors={len(eval_behaviors)}")

    # ---- EVAL: sanity-check each test against its reference, then record ----
    eval_recs = []
    eval_ok = 0
    for b in eval_behaviors:
        ok, stage, err = verify(b["code"], b["test"])
        if ok:
            eval_ok += 1
        else:
            print(f"[EVAL-REF FAIL] {b['fn']} ({stage}): {err[:140]}")
        instr = INSTR_TEMPLATES[0].format(sig=b["sig"], desc=b["desc"], fn=b["fn"])
        eval_recs.append({"cat": b["cat"], "fn": b["fn"], "instruction": instr,
                          "test": b["test"], "code": b["code"]})
    print(f"eval reference sanity: {eval_ok}/{len(eval_behaviors)} pass")

    with open(os.path.join(HERE, "full_eval.jsonl"), "w") as f:
        for r in eval_recs:
            f.write(json.dumps(r) + "\n")

    # ---- TRAIN: phrased pairs, compile+behavior verified ----
    pairs = []
    for b in train_behaviors:
        for tmpl in INSTR_TEMPLATES:
            instr = tmpl.format(sig=b["sig"], desc=b["desc"], fn=b["fn"])
            pairs.append({"cat": b["cat"], "fn": b["fn"], "instruction": instr,
                          "code": b["code"], "test": b["test"]})

    verified, failed = [], []
    for p in pairs:
        ok, stage, err = verify(p["code"], p["test"])
        if ok:
            verified.append(p)
        else:
            failed.append((p, stage, err))

    seen = set()
    uniq = []
    for p in verified:
        key = (p["instruction"], p["code"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(p)

    print(f"train generated={len(pairs)} verified={len(verified)} unique={len(uniq)} failed={len(failed)}")
    for p, stage, err in failed:
        print(f"--- TRAIN FAIL ({stage}) [{p['cat']}] {p['instruction'][:60]}")
        print("   " + (err[:200] if err else "?"))

    with open(os.path.join(HERE, "full_train.jsonl"), "w") as f:
        for p in uniq:
            f.write(json.dumps({"cat": p["cat"], "instruction": p["instruction"],
                                "code": p["code"]}) + "\n")
    print(f"wrote full_train.jsonl ({len(uniq)}) and full_eval.jsonl ({len(eval_recs)})")
    return 0 if (not failed and eval_ok == len(eval_behaviors)) else 1


if __name__ == "__main__":
    raise SystemExit(main())