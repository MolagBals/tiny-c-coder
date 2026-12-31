#!/usr/bin/env python3
"""Build the PoC dataset: merge batches, compile-validate, dedupe, split held-out.
Writes data/train.jsonl and data/eval.jsonl (relative to ~/c-llm-train when shipped).
Locally writes to ./poc_train.jsonl and ./poc_eval.jsonl."""
import json
import os
import random
import subprocess
import sys
import tempfile
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from poc_pairs import PAIRS as P1  # noqa: E402
from poc_pairs2 import PAIRS as P2  # noqa: E402

PRELUDE = """#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <stdint.h>
"""
CC = os.environ.get("CC", "gcc")


def compile_one(code):
    src = PRELUDE + "\n" + code + "\n"
    with tempfile.NamedTemporaryFile("w", suffix=".c", delete=False) as f:
        f.write(src)
        path = f.name
    obj = path + ".o"
    try:
        r = subprocess.run([CC, "-std=c11", "-Wall", "-Werror", "-c", path, "-o", obj],
                           capture_output=True, text=True, timeout=30)
        return r.returncode == 0, (r.stderr or r.stdout)
    finally:
        for p in (path, obj):
            try:
                os.remove(p)
            except OSError:
                pass


def main():
    all_pairs = P1 + P2
    # dedupe by instruction
    seen = set()
    uniq = []
    for p in all_pairs:
        key = p["instruction"].strip().lower()
        if key in seen:
            continue
        seen.add(key)
        uniq.append(p)

    passed, failed = [], []
    for p in uniq:
        ok, err = compile_one(p["code"])
        (passed if ok else failed).append((p, err))

    print(f"merged={len(all_pairs)} unique={len(uniq)} passed={len(passed)} failed={len(failed)}")
    for p, err in failed:
        print(f"\n--- FAIL: {p['instruction'][:70]}")
        print(err.strip()[:600])

    rows = [{"instruction": p["instruction"], "code": p["code"], "cat": p.get("cat", "?")}
           for p, _ in passed]

    # seeded split: ~15% held out for eval
    rng = random.Random(42)
    rng.shuffle(rows)
    n_eval = max(6, round(len(rows) * 0.15))
    eval_rows, train_rows = rows[:n_eval], rows[n_eval:]

    cats = Counter(r["cat"] for r in rows)
    print("category counts:", dict(sorted(cats.items())))

    def dump(path, rs):
        with open(path, "w") as f:
            for r in rs:
                f.write(json.dumps({"instruction": r["instruction"], "code": r["code"]}) + "\n")

    dump(os.path.join(HERE, "poc_train.jsonl"), train_rows)
    dump(os.path.join(HERE, "poc_eval.jsonl"), eval_rows)
    print(f"wrote train={len(train_rows)} eval={len(eval_rows)}")
    print("eval instructions:")
    for r in eval_rows:
        print("  -", r["instruction"][:80])
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())