#!/usr/bin/env python3
"""Sanity-check the behavioral tests LOCALLY (no model): compile+run each test
against its REFERENCE implementation. A test that fails its own reference is a
broken test. Run this before trusting any behavioral eval result."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from behavioral_tests import TESTS  # noqa: E402

EVAL = os.path.join(HERE, "data", "poc_eval.jsonl")
PRELUDE = ("#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n"
           "#include <stdbool.h>\n#include <stdint.h>\n")
CC = os.environ.get("CC", "gcc")


def find_test(instruction):
    for name in TESTS:
        if name in instruction:
            return name, TESTS[name]
    return None, None


def build_and_run(code, test):
    src = PRELUDE + "\n" + code + "\n" + test + "\n"
    with tempfile.NamedTemporaryFile("w", suffix=".c", delete=False) as f:
        f.write(src)
        path = f.name
    binp = path + ".bin"
    try:
        c = subprocess.run([CC, "-std=c11", "-Wall", "-Werror", path, "-o", binp],
                           capture_output=True, text=True, timeout=30)
        if c.returncode != 0:
            return False, "COMPILE", (c.stderr or c.stdout).strip()[:400]
        r = subprocess.run([binp], capture_output=True, text=True, timeout=15)
        return (r.returncode == 0), ("RUN" if r.returncode != 0 else "OK"), r.stderr.strip()[:200]
    finally:
        for p in (path, binp):
            try:
                os.remove(p)
            except OSError:
                pass


def main():
    rows = [json.loads(l) for l in open(EVAL) if l.strip()]
    npass = 0
    for ex in rows:
        name, test = find_test(ex["instruction"])
        if test is None:
            print(f"[SKIP no-test] {ex['instruction'][:60]}")
            continue
        ok, stage, msg = build_and_run(ex["code"], test)
        npass += ok
        print(f"[{'PASS' if ok else 'FAIL'}] {name:26s} ({stage}) {ex['instruction'][:45]}")
        if not ok and msg:
            print("      " + msg.splitlines()[0])
    print(f"\nreference-vs-test pass: {npass}/{len(rows)}")
    return 0 if npass == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())