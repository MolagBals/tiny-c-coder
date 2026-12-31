#!/usr/bin/env python3
"""Generate + behaviorally verify (instruction -> C) training pairs.

Quality gate: every pair must (1) compile with `gcc -std=c11 -Wall -Werror` and
(2) have its test harness PASS against the reference implementation (compiled and
RUN, exit 0). Only verified pairs are written. A behavior whose code and test
disagree is rejected automatically, so generator bugs cannot leak into the data.

Instructions always state the exact function signature, so the model learns to
conform to a testable contract.
"""
import json
import os
import subprocess
import tempfile

from behaviors_ext import BEHAVIORS as BEHAVIORS_EXT

HERE = os.path.dirname(os.path.abspath(__file__))
PRELUDE = ("#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n"
           "#include <stdbool.h>\n#include <stdint.h>\n#include <limits.h>\n")
CC = os.environ.get("CC", "gcc")

# Instruction phrasings; {sig}, {desc}, {fn} are filled per behavior.
INSTR_TEMPLATES = [
    "Write a C function with signature `{sig}` that {desc}.",
    "Implement `{fn}`, a C function declared as `{sig}`, which {desc}.",
    "Create a C function `{fn}` (signature `{sig}`) that {desc}.",
    "Define `{fn}` with signature `{sig}`; it should {desc}.",
]

# Each behavior: cat, fn, sig, desc, code (reference impl), test (main harness).
BEHAVIORS = [
    # ---------------- arrays ----------------
    {"cat": "array", "fn": "sum_array", "sig": "long sum_array(const int *a, int n)",
     "desc": "returns the sum of all n elements of the array as a long",
     "code": """long sum_array(const int *a, int n) {
    long s = 0;
    for (int i = 0; i < n; i++) {
        s += a[i];
    }
    return s;
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 3, 4};
    if (sum_array(a, 4) != 10) return 1;
    int b[] = {-5, 5, -3};
    if (sum_array(b, 3) != -3) return 1;
    int c[1] = {0};
    if (sum_array(c, 0) != 0) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "array_max", "sig": "int array_max(const int *a, int n)",
     "desc": "returns the largest element (n >= 1)",
     "code": """int array_max(const int *a, int n) {
    int m = a[0];
    for (int i = 1; i < n; i++) {
        if (a[i] > m) {
            m = a[i];
        }
    }
    return m;
}""",
     "test": """int main(void) {
    int a[] = {3, 9, 2, 8};
    if (array_max(a, 4) != 9) return 1;
    int b[] = {-7, -2, -9};
    if (array_max(b, 3) != -2) return 1;
    int c[] = {5};
    if (array_max(c, 1) != 5) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "array_min", "sig": "int array_min(const int *a, int n)",
     "desc": "returns the smallest element (n >= 1)",
     "code": """int array_min(const int *a, int n) {
    int m = a[0];
    for (int i = 1; i < n; i++) {
        if (a[i] < m) {
            m = a[i];
        }
    }
    return m;
}""",
     "test": """int main(void) {
    int a[] = {3, 9, 2, 8};
    if (array_min(a, 4) != 2) return 1;
    int b[] = {-7, -2, -9};
    if (array_min(b, 3) != -9) return 1;
    int c[] = {5};
    if (array_min(c, 1) != 5) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "linear_search", "sig": "int linear_search(const int *a, int n, int target)",
     "desc": "returns the index of target, or -1 if it is not present",
     "code": """int linear_search(const int *a, int n, int target) {
    for (int i = 0; i < n; i++) {
        if (a[i] == target) {
            return i;
        }
    }
    return -1;
}""",
     "test": """int main(void) {
    int a[] = {4, 7, 1, 9};
    if (linear_search(a, 4, 7) != 1) return 1;
    if (linear_search(a, 4, 4) != 0) return 1;
    if (linear_search(a, 4, 100) != -1) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "count_even", "sig": "int count_even(const int *a, int n)",
     "desc": "returns how many elements of the array are even",
     "code": """int count_even(const int *a, int n) {
    int c = 0;
    for (int i = 0; i < n; i++) {
        if (a[i] % 2 == 0) {
            c++;
        }
    }
    return c;
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 3, 4, 6};
    if (count_even(a, 5) != 3) return 1;
    int b[] = {1, 3, 5};
    if (count_even(b, 3) != 0) return 1;
    int c[] = {-2, 4};
    if (count_even(c, 2) != 2) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "reverse_array", "sig": "void reverse_array(int *a, int n)",
     "desc": "reverses the array in place",
     "code": """void reverse_array(int *a, int n) {
    for (int i = 0, j = n - 1; i < j; i++, j--) {
        int t = a[i];
        a[i] = a[j];
        a[j] = t;
    }
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 3, 4, 5};
    reverse_array(a, 5);
    for (int i = 0; i < 5; i++) if (a[i] != 5 - i) return 1;
    int b[] = {9};
    reverse_array(b, 1);
    if (b[0] != 9) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "is_sorted", "sig": "bool is_sorted(const int *a, int n)",
     "desc": "returns true if the array is in non-decreasing order",
     "code": """bool is_sorted(const int *a, int n) {
    for (int i = 1; i < n; i++) {
        if (a[i] < a[i - 1]) {
            return false;
        }
    }
    return true;
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 2, 5};
    if (!is_sorted(a, 4)) return 1;
    int b[] = {2, 1, 3};
    if (is_sorted(b, 3)) return 1;
    int c[] = {7};
    if (!is_sorted(c, 1)) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "max_index", "sig": "int max_index(const int *a, int n)",
     "desc": "returns the index of the largest element (first one on ties; n >= 1)",
     "code": """int max_index(const int *a, int n) {
    int bi = 0;
    for (int i = 1; i < n; i++) {
        if (a[i] > a[bi]) {
            bi = i;
        }
    }
    return bi;
}""",
     "test": """int main(void) {
    int a[] = {3, 9, 2, 9};
    if (max_index(a, 4) != 1) return 1;
    int b[] = {-1, -5, -2};
    if (max_index(b, 3) != 0) return 1;
    return 0;
}"""},
    # ---------------- math ----------------
    {"cat": "math", "fn": "gcd", "sig": "int gcd(int a, int b)",
     "desc": "returns the greatest common divisor of a and b (Euclidean algorithm)",
     "code": """int gcd(int a, int b) {
    while (b != 0) {
        int t = a % b;
        a = b;
        b = t;
    }
    return a < 0 ? -a : a;
}""",
     "test": """int main(void) {
    if (gcd(12, 18) != 6) return 1;
    if (gcd(7, 13) != 1) return 1;
    if (gcd(0, 5) != 5) return 1;
    if (gcd(48, 36) != 12) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "factorial", "sig": "unsigned long long factorial(int n)",
     "desc": "returns n! computed iteratively (factorial(0) == 1)",
     "code": """unsigned long long factorial(int n) {
    unsigned long long r = 1;
    for (int i = 2; i <= n; i++) {
        r *= (unsigned long long)i;
    }
    return r;
}""",
     "test": """int main(void) {
    if (factorial(0) != 1ULL) return 1;
    if (factorial(1) != 1ULL) return 1;
    if (factorial(5) != 120ULL) return 1;
    if (factorial(10) != 3628800ULL) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "fib", "sig": "unsigned long long fib(int n)",
     "desc": "returns the n-th Fibonacci number iteratively (fib(0)=0, fib(1)=1)",
     "code": """unsigned long long fib(int n) {
    if (n < 2) {
        return (unsigned long long)n;
    }
    unsigned long long a = 0;
    unsigned long long b = 1;
    for (int i = 2; i <= n; i++) {
        unsigned long long t = a + b;
        a = b;
        b = t;
    }
    return b;
}""",
     "test": """int main(void) {
    if (fib(0) != 0ULL) return 1;
    if (fib(1) != 1ULL) return 1;
    if (fib(2) != 1ULL) return 1;
    if (fib(10) != 55ULL) return 1;
    if (fib(20) != 6765ULL) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "is_prime", "sig": "bool is_prime(int n)",
     "desc": "returns true if n is a prime number",
     "code": """bool is_prime(int n) {
    if (n < 2) {
        return false;
    }
    for (int i = 2; (long)i * i <= n; i++) {
        if (n % i == 0) {
            return false;
        }
    }
    return true;
}""",
     "test": """int main(void) {
    if (!is_prime(2)) return 1;
    if (!is_prime(3)) return 1;
    if (!is_prime(17)) return 1;
    if (is_prime(0)) return 1;
    if (is_prime(1)) return 1;
    if (is_prime(4)) return 1;
    if (is_prime(25)) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "clamp", "sig": "int clamp(int v, int lo, int hi)",
     "desc": "restricts v to lie within the inclusive range [lo, hi]",
     "code": """int clamp(int v, int lo, int hi) {
    if (v < lo) {
        return lo;
    }
    if (v > hi) {
        return hi;
    }
    return v;
}""",
     "test": """int main(void) {
    if (clamp(5, 0, 10) != 5) return 1;
    if (clamp(-3, 0, 10) != 0) return 1;
    if (clamp(42, 0, 10) != 10) return 1;
    if (clamp(0, 0, 10) != 0) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "digit_sum", "sig": "int digit_sum(int n)",
     "desc": "returns the sum of the decimal digits of a non-negative integer n",
     "code": """int digit_sum(int n) {
    int s = 0;
    while (n > 0) {
        s += n % 10;
        n /= 10;
    }
    return s;
}""",
     "test": """int main(void) {
    if (digit_sum(0) != 0) return 1;
    if (digit_sum(9) != 9) return 1;
    if (digit_sum(123) != 6) return 1;
    if (digit_sum(9999) != 36) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "min3", "sig": "int min3(int a, int b, int c)",
     "desc": "returns the smallest of three integers",
     "code": """int min3(int a, int b, int c) {
    int m = a;
    if (b < m) {
        m = b;
    }
    if (c < m) {
        m = c;
    }
    return m;
}""",
     "test": """int main(void) {
    if (min3(1, 2, 3) != 1) return 1;
    if (min3(3, 1, 2) != 1) return 1;
    if (min3(-5, -2, -9) != -9) return 1;
    if (min3(4, 4, 4) != 4) return 1;
    return 0;
}"""},
    # ---------------- bits ----------------
    {"cat": "bit", "fn": "popcount", "sig": "int popcount(unsigned int x)",
     "desc": "returns the number of set bits (population count) in x",
     "code": """int popcount(unsigned int x) {
    int c = 0;
    while (x != 0) {
        x &= x - 1;
        c++;
    }
    return c;
}""",
     "test": """int main(void) {
    if (popcount(0) != 0) return 1;
    if (popcount(1) != 1) return 1;
    if (popcount(7) != 3) return 1;
    if (popcount(255) != 8) return 1;
    if (popcount(0xFFFFFFFFu) != 32) return 1;
    return 0;
}"""},
    {"cat": "bit", "fn": "is_pow2", "sig": "bool is_pow2(unsigned int x)",
     "desc": "returns true if x is a power of two (and not zero)",
     "code": """bool is_pow2(unsigned int x) {
    return x != 0 && (x & (x - 1)) == 0;
}""",
     "test": """int main(void) {
    if (!is_pow2(1)) return 1;
    if (!is_pow2(2)) return 1;
    if (!is_pow2(64)) return 1;
    if (is_pow2(0)) return 1;
    if (is_pow2(3)) return 1;
    if (is_pow2(6)) return 1;
    return 0;
}"""},
    {"cat": "bit", "fn": "toggle_bit", "sig": "unsigned int toggle_bit(unsigned int x, int pos)",
     "desc": "flips the bit at position pos of x and returns the result",
     "code": """unsigned int toggle_bit(unsigned int x, int pos) {
    return x ^ (1u << pos);
}""",
     "test": """int main(void) {
    if (toggle_bit(0b0000, 0) != 0b0001) return 1;
    if (toggle_bit(0b0001, 0) != 0b0000) return 1;
    if (toggle_bit(0b1010, 1) != 0b1000) return 1;
    if (toggle_bit(0xFF, 7) != 0x7F) return 1;
    return 0;
}"""},
    {"cat": "bit", "fn": "set_bit", "sig": "unsigned int set_bit(unsigned int x, int pos)",
     "desc": "sets the bit at position pos of x to 1 and returns the result",
     "code": """unsigned int set_bit(unsigned int x, int pos) {
    return x | (1u << pos);
}""",
     "test": """int main(void) {
    if (set_bit(0b0000, 2) != 0b0100) return 1;
    if (set_bit(0b0100, 2) != 0b0100) return 1;
    if (set_bit(0, 7) != 128) return 1;
    return 0;
}"""},
    {"cat": "bit", "fn": "clear_bit", "sig": "unsigned int clear_bit(unsigned int x, int pos)",
     "desc": "sets the bit at position pos of x to 0 and returns the result",
     "code": """unsigned int clear_bit(unsigned int x, int pos) {
    return x & ~(1u << pos);
}""",
     "test": """int main(void) {
    if (clear_bit(0b0100, 2) != 0b0000) return 1;
    if (clear_bit(0b0000, 2) != 0b0000) return 1;
    if (clear_bit(255, 0) != 254) return 1;
    return 0;
}"""},
    # ---------------- strings ----------------
    {"cat": "string", "fn": "my_strlen", "sig": "size_t my_strlen(const char *s)",
     "desc": "returns the length of the null-terminated string s",
     "code": """size_t my_strlen(const char *s) {
    const char *p = s;
    while (*p != '\\0') {
        p++;
    }
    return (size_t)(p - s);
}""",
     "test": """int main(void) {
    if (my_strlen("") != 0) return 1;
    if (my_strlen("hello") != 5) return 1;
    if (my_strlen("a b c") != 5) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "my_strcmp", "sig": "int my_strcmp(const char *a, const char *b)",
     "desc": "compares two strings lexicographically, returning negative, zero, or positive like strcmp",
     "code": """int my_strcmp(const char *a, const char *b) {
    while (*a != '\\0' && *a == *b) {
        a++;
        b++;
    }
    return (int)(unsigned char)*a - (int)(unsigned char)*b;
}""",
     "test": """int main(void) {
    if (my_strcmp("abc", "abc") != 0) return 1;
    if (my_strcmp("abc", "abd") >= 0) return 1;
    if (my_strcmp("abd", "abc") <= 0) return 1;
    if (my_strcmp("", "a") >= 0) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "str_reverse", "sig": "void str_reverse(char *s)",
     "desc": "reverses the null-terminated string s in place",
     "code": """void str_reverse(char *s) {
    int lo = 0;
    int hi = (int)strlen(s) - 1;
    while (lo < hi) {
        char t = s[lo];
        s[lo] = s[hi];
        s[hi] = t;
        lo++;
        hi--;
    }
}""",
     "test": """int main(void) {
    char a[] = "hello";
    str_reverse(a);
    if (strcmp(a, "olleh") != 0) return 1;
    char b[] = "ab";
    str_reverse(b);
    if (strcmp(b, "ba") != 0) return 1;
    char c[] = "";
    str_reverse(c);
    if (strcmp(c, "") != 0) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "is_palindrome", "sig": "bool is_palindrome(const char *s)",
     "desc": "returns true if the string reads the same forwards and backwards",
     "code": """bool is_palindrome(const char *s) {
    const char *a = s;
    const char *b = s + strlen(s) - 1;
    while (a < b) {
        if (*a != *b) {
            return false;
        }
        a++;
        b--;
    }
    return true;
}""",
     "test": """int main(void) {
    if (!is_palindrome("racecar")) return 1;
    if (!is_palindrome("abba")) return 1;
    if (!is_palindrome("")) return 1;
    if (is_palindrome("hello")) return 1;
    if (is_palindrome("ab")) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "count_char", "sig": "int count_char(const char *s, char c)",
     "desc": "returns how many times the character c appears in the string s",
     "code": """int count_char(const char *s, char c) {
    int n = 0;
    for (const char *p = s; *p != '\\0'; p++) {
        if (*p == c) {
            n++;
        }
    }
    return n;
}""",
     "test": """int main(void) {
    if (count_char("banana", 'a') != 3) return 1;
    if (count_char("hello", 'l') != 2) return 1;
    if (count_char("", 'x') != 0) return 1;
    if (count_char("aaa", 'z') != 0) return 1;
    return 0;
}"""},
]


def verify(code, test):
    src = PRELUDE + "\n" + code + "\n" + test + "\n"
    with tempfile.NamedTemporaryFile("w", suffix=".c", delete=False) as f:
        f.write(src)
        path = f.name
    binp = path + ".bin"
    try:
        c = subprocess.run([CC, "-std=c11", "-Wall", "-Werror", path, "-o", binp],
                           capture_output=True, text=True, timeout=30)
        if c.returncode != 0:
            return False, "COMPILE", (c.stderr or c.stdout).strip()[:300]
        r = subprocess.run([binp], capture_output=True, text=True, timeout=15)
        return (r.returncode == 0), ("RUN" if r.returncode != 0 else "OK"), ""
    finally:
        for p in (path, binp):
            try:
                os.remove(p)
            except OSError:
                pass


def main():
    pairs = []
    for b in (BEHAVIORS + BEHAVIORS_EXT):
        for ti, tmpl in enumerate(INSTR_TEMPLATES):
            instr = tmpl.format(sig=b["sig"], desc=b["desc"], fn=b["fn"])
            pairs.append({"cat": b["cat"], "instruction": instr,
                          "code": b["code"], "test": b["test"]})

    verified, failed = [], []
    for p in pairs:
        ok, stage, err = verify(p["code"], p["test"])
        if ok:
            verified.append(p)
        else:
            failed.append((p, stage, err))

    # dedupe identical (instruction, code)
    seen = set()
    uniq = []
    for p in verified:
        key = (p["instruction"], p["code"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(p)

    print(f"behaviors={len(BEHAVIORS + BEHAVIORS_EXT)} generated={len(pairs)} "
          f"verified={len(verified)} unique={len(uniq)} failed={len(failed)}")
    for p, stage, err in failed:
        print(f"\n--- FAIL ({stage}) [{p['cat']}] {p['instruction'][:70]}")
        print("   " + (err[:400] if err else "?"))

    out = os.path.join(HERE, "gen_train.jsonl")
    with open(out, "w") as f:
        for p in uniq:
            f.write(json.dumps({"cat": p["cat"], "instruction": p["instruction"],
                                "code": p["code"]}) + "\n")
    print(f"wrote {len(uniq)} verified pairs -> {out}")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())