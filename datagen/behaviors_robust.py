# Behavior pool extension: robust / defensive C (the v4 gap).
# Targets the failure patterns seen in real outputs: NULL-pointer guards before
# dereference, overflow/underflow checks BEFORE the operation (post-hoc checks are
# UB in C), no invented features beyond the spec, and shift/bounds UB elimination.
# Each behavior: cat, fn, sig, desc, code (reference impl), test (main harness).
# All function names are distinct from the held-out benchmark and prior pools.

BEHAVIORS = [
    {"cat": "math", "fn": "safe_add_size", "sig": "int safe_add_size(size_t a, size_t b, size_t *out)",
     "desc": "stores a + b in *out and returns 0, or returns -1 without writing when out is NULL or a + b would overflow size_t",
     "code": """int safe_add_size(size_t a, size_t b, size_t *out) {
    if (out == NULL || a > SIZE_MAX - b) {
        return -1;
    }
    *out = a + b;
    return 0;
}""",
     "test": """int main(void) {
    size_t o;
    if (safe_add_size(2, 3, &o) != 0 || o != 5) return 1;
    if (safe_add_size(SIZE_MAX, 1, &o) != -1) return 1;
    if (safe_add_size(SIZE_MAX, SIZE_MAX, &o) != -1) return 1;
    if (safe_add_size(0, 0, &o) != 0 || o != 0) return 1;
    if (safe_add_size(1, 2, NULL) != -1) return 1;
    return 0;
}"""},
    {"cat": "mem", "fn": "zero_bytes", "sig": "void zero_bytes(void *dst, size_t len)",
     "desc": "zeroes len bytes at dst with memset, doing nothing when dst is NULL or len is 0",
     "code": """void zero_bytes(void *dst, size_t len) {
    if (dst == NULL || len == 0) {
        return;
    }
    memset(dst, 0, len);
}""",
     "test": """int main(void) {
    unsigned char buf[8] = {1, 2, 3, 4, 5, 6, 7, 8};
    zero_bytes(buf, 4);
    for (int i = 0; i < 4; i++) if (buf[i] != 0) return 1;
    for (int i = 4; i < 8; i++) if (buf[i] != (unsigned char)(i + 1)) return 1;
    zero_bytes(NULL, 5);
    zero_bytes(buf, 0);
    if (buf[0] != 0) return 1;
    return 0;
}"""},
    {"cat": "mem", "fn": "dup_bytes", "sig": "void *dup_bytes(const void *src, size_t len)",
     "desc": "allocates len bytes with malloc and copies src into them, returning NULL if src is NULL, len is 0, or allocation fails",
     "code": """void *dup_bytes(const void *src, size_t len) {
    if (src == NULL || len == 0) {
        return NULL;
    }
    void *out = malloc(len);
    if (out == NULL) {
        return NULL;
    }
    memcpy(out, src, len);
    return out;
}""",
     "test": """int main(void) {
    const char *s = "hello";
    char *d = (char *)dup_bytes(s, 6);
    if (d == NULL || memcmp(d, s, 6) != 0) return 1;
    free(d);
    if (dup_bytes(NULL, 4) != NULL) return 1;
    if (dup_bytes(s, 0) != NULL) return 1;
    return 0;
}"""},
    {"cat": "mem", "fn": "slice_copy", "sig": "int slice_copy(unsigned char *dst, size_t dst_cap, const unsigned char *src, size_t src_len, size_t offset, size_t len)",
     "desc": "copies len bytes from src + offset into dst without overflow or out-of-bounds access, returning 0 on success or -1 if any pointer is NULL, offset or len is out of range, or len exceeds dst_cap",
     "code": """int slice_copy(unsigned char *dst, size_t dst_cap, const unsigned char *src, size_t src_len, size_t offset, size_t len) {
    if (dst == NULL || src == NULL) {
        return -1;
    }
    if (offset > src_len || len > src_len - offset || len > dst_cap) {
        return -1;
    }
    if (len > 0) {
        memcpy(dst, src + offset, len);
    }
    return 0;
}""",
     "test": """int main(void) {
    unsigned char src[5] = {10, 20, 30, 40, 50};
    unsigned char dst[8];
    if (slice_copy(dst, 8, src, 5, 1, 3) != 0) return 1;
    if (dst[0] != 20 || dst[1] != 30 || dst[2] != 40) return 1;
    if (slice_copy(dst, 2, src, 5, 0, 3) != -1) return 1;
    if (slice_copy(dst, 8, src, 5, 4, 2) != -1) return 1;
    if (slice_copy(dst, 8, src, 5, 6, 0) != -1) return 1;
    if (slice_copy(NULL, 8, src, 5, 0, 1) != -1) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "cstr_len_bounded", "sig": "size_t cstr_len_bounded(const char *s, size_t max_len)",
     "desc": "returns the length of s without reading past max_len bytes, returning 0 when s is NULL",
     "code": """size_t cstr_len_bounded(const char *s, size_t max_len) {
    if (s == NULL) {
        return 0;
    }
    size_t i = 0;
    while (i < max_len && s[i] != '\\0') {
        i++;
    }
    return i;
}""",
     "test": """int main(void) {
    if (cstr_len_bounded("hello", 10) != 5) return 1;
    if (cstr_len_bounded("hello", 3) != 3) return 1;
    if (cstr_len_bounded("", 5) != 0) return 1;
    if (cstr_len_bounded(NULL, 5) != 0) return 1;
    if (cstr_len_bounded("abc", 0) != 0) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "parse_u32_strict", "sig": "int parse_u32_strict(const char *s, uint32_t *out)",
     "desc": "parses a non-empty base-10 digit string into *out, returning 0 on success or -1 if s or out is NULL, the string is empty, contains any non-digit, or overflows uint32_t",
     "code": """int parse_u32_strict(const char *s, uint32_t *out) {
    if (s == NULL || out == NULL || *s == '\\0') {
        return -1;
    }
    uint32_t val = 0;
    for (size_t i = 0; s[i] != '\\0'; i++) {
        unsigned char c = (unsigned char)s[i];
        if (c < '0' || c > '9') {
            return -1;
        }
        uint32_t digit = (uint32_t)(c - '0');
        if (val > (UINT32_MAX - digit) / 10u) {
            return -1;
        }
        val = val * 10u + digit;
    }
    *out = val;
    return 0;
}""",
     "test": """int main(void) {
    uint32_t o;
    if (parse_u32_strict("123", &o) != 0 || o != 123u) return 1;
    if (parse_u32_strict("0", &o) != 0 || o != 0u) return 1;
    if (parse_u32_strict("4294967295", &o) != 0 || o != 4294967295u) return 1;
    if (parse_u32_strict("4294967296", &o) != -1) return 1;
    if (parse_u32_strict("", &o) != -1) return 1;
    if (parse_u32_strict("12a", &o) != -1) return 1;
    if (parse_u32_strict("-5", &o) != -1) return 1;
    if (parse_u32_strict(NULL, &o) != -1) return 1;
    if (parse_u32_strict("5", NULL) != -1) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "ends_with", "sig": "int ends_with(const char *s, const char *suffix)",
     "desc": "returns 1 if s ends with suffix and 0 otherwise, returning 0 for NULL inputs or when suffix is longer than s",
     "code": """int ends_with(const char *s, const char *suffix) {
    if (s == NULL || suffix == NULL) {
        return 0;
    }
    size_t s_len = strlen(s);
    size_t suf_len = strlen(suffix);
    if (suf_len > s_len) {
        return 0;
    }
    return memcmp(s + (s_len - suf_len), suffix, suf_len) == 0;
}""",
     "test": """int main(void) {
    if (!ends_with("file.c", ".c")) return 1;
    if (!ends_with("abc", "")) return 1;
    if (!ends_with("abc", "abc")) return 1;
    if (ends_with("abc", "abcd")) return 1;
    if (ends_with("abc", "bd")) return 1;
    if (ends_with(NULL, "a") != 0) return 1;
    if (ends_with("abc", NULL) != 0) return 1;
    return 0;
}"""},
    {"cat": "mem", "fn": "swap_ints", "sig": "void swap_ints(int *a, int *b)",
     "desc": "swaps the two ints pointed to by a and b, doing nothing when either pointer is NULL",
     "code": """void swap_ints(int *a, int *b) {
    if (a == NULL || b == NULL) {
        return;
    }
    int t = *a;
    *a = *b;
    *b = t;
}""",
     "test": """int main(void) {
    int x = 1, y = 2;
    swap_ints(&x, &y);
    if (x != 2 || y != 1) return 1;
    swap_ints(&x, &x);
    if (x != 2) return 1;
    swap_ints(NULL, &y);
    if (y != 1) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "find_int", "sig": "const int *find_int(const int *arr, size_t len, int target)",
     "desc": "returns a pointer to the first element equal to target, or NULL when arr is NULL or target is absent",
     "code": """const int *find_int(const int *arr, size_t len, int target) {
    if (arr == NULL) {
        return NULL;
    }
    for (size_t i = 0; i < len; i++) {
        if (arr[i] == target) {
            return &arr[i];
        }
    }
    return NULL;
}""",
     "test": """int main(void) {
    int a[4] = {5, 3, 8, 1};
    const int *p = find_int(a, 4, 8);
    if (p == NULL || *p != 8) return 1;
    p = find_int(a, 4, 3);
    if (p == NULL || *p != 3) return 1;
    if (find_int(a, 4, 100) != NULL) return 1;
    if (find_int(NULL, 4, 1) != NULL) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "dedup_sorted", "sig": "size_t dedup_sorted(int *arr, size_t len)",
     "desc": "removes consecutive duplicates from the sorted array in place and returns the new length, returning 0 when arr is NULL or len is 0",
     "code": """size_t dedup_sorted(int *arr, size_t len) {
    if (arr == NULL || len == 0) {
        return 0;
    }
    size_t w = 1;
    for (size_t r = 1; r < len; r++) {
        if (arr[r] != arr[w - 1]) {
            arr[w++] = arr[r];
        }
    }
    return w;
}""",
     "test": """int main(void) {
    int a[6] = {1, 1, 2, 2, 2, 3};
    if (dedup_sorted(a, 6) != 3) return 1;
    if (a[0] != 1 || a[1] != 2 || a[2] != 3) return 1;
    int b[1] = {7};
    if (dedup_sorted(b, 1) != 1) return 1;
    if (dedup_sorted(NULL, 3) != 0) return 1;
    int c[1] = {0};
    if (dedup_sorted(c, 0) != 0) return 1;
    return 0;
}"""},
    {"cat": "bit", "fn": "rotr32", "sig": "uint32_t rotr32(uint32_t x, unsigned n)",
     "desc": "rotates x right by n bits with no undefined behavior for any n, treating n >= 32 modulo 32 and n == 0 as a no-op",
     "code": """uint32_t rotr32(uint32_t x, unsigned n) {
    unsigned shift = n & 31u;
    if (shift == 0) {
        return x;
    }
    return (x >> shift) | (x << (32u - shift));
}""",
     "test": """int main(void) {
    if (rotr32(0x12345678u, 0) != 0x12345678u) return 1;
    if (rotr32(0x12345678u, 4) != 0x81234567u) return 1;
    if (rotr32(0x00000001u, 1) != 0x80000000u) return 1;
    if (rotr32(0x80000000u, 1) != 0x40000000u) return 1;
    if (rotr32(0x12345678u, 32) != 0x12345678u) return 1;
    if (rotr32(0x12345678u, 36) != 0x81234567u) return 1;
    return 0;
}"""},
    {"cat": "bit", "fn": "is_pow2_u64", "sig": "int is_pow2_u64(uint64_t x)",
     "desc": "returns 1 if x is a power of two and 0 otherwise, with zero not counting as a power of two",
     "code": """int is_pow2_u64(uint64_t x) {
    return (x != 0 && (x & (x - 1u)) == 0) ? 1 : 0;
}""",
     "test": """int main(void) {
    if (!is_pow2_u64(1)) return 1;
    if (!is_pow2_u64(2)) return 1;
    if (!is_pow2_u64(1024)) return 1;
    if (!is_pow2_u64(1ULL << 63)) return 1;
    if (is_pow2_u64(0)) return 1;
    if (is_pow2_u64(3)) return 1;
    if (is_pow2_u64(6)) return 1;
    return 0;
}"""},
    {"cat": "bit", "fn": "pack_be32", "sig": "uint32_t pack_be32(const unsigned char b[4])",
     "desc": "packs 4 bytes into a big-endian uint32_t using only shifts and ORs, with no alignment or strict-aliasing undefined behavior",
     "code": """uint32_t pack_be32(const unsigned char b[4]) {
    return ((uint32_t)b[0] << 24) | ((uint32_t)b[1] << 16) | ((uint32_t)b[2] << 8) | ((uint32_t)b[3]);
}""",
     "test": """int main(void) {
    unsigned char b1[4] = {0x12, 0x34, 0x56, 0x78};
    if (pack_be32(b1) != 0x12345678u) return 1;
    unsigned char b2[4] = {0x00, 0x00, 0x00, 0x01};
    if (pack_be32(b2) != 0x01u) return 1;
    unsigned char b3[4] = {0xFF, 0xFF, 0xFF, 0xFF};
    if (pack_be32(b3) != 0xFFFFFFFFu) return 1;
    return 0;
}"""},
    {"cat": "mem", "fn": "vec_push", "sig": "int vec_push(struct VecU8 *v, uint8_t byte)",
     "desc": "appends byte to a vector of type struct VecU8 { uint8_t *data; size_t len; size_t cap; }, growing its capacity geometrically and overflow-safely; returns 0 on success or -1 if v is NULL, len is SIZE_MAX, the doubled capacity would overflow, or realloc fails",
     "code": """struct VecU8 { uint8_t *data; size_t len; size_t cap; };

int vec_push(struct VecU8 *v, uint8_t byte) {
    if (v == NULL || v->len == SIZE_MAX) {
        return -1;
    }
    if (v->len == v->cap) {
        size_t new_cap = (v->cap == 0) ? 16 : v->cap;
        if (v->cap != 0) {
            if (new_cap > SIZE_MAX / 2) {
                return -1;
            }
            new_cap *= 2;
        }
        uint8_t *grown = realloc(v->data, new_cap);
        if (grown == NULL) {
            return -1;
        }
        v->data = grown;
        v->cap = new_cap;
    }
    v->data[v->len++] = byte;
    return 0;
}""",
     "test": """int main(void) {
    struct VecU8 v = {NULL, 0, 0};
    for (int i = 0; i < 40; i++) {
        if (vec_push(&v, (uint8_t)i) != 0) return 1;
    }
    if (v.len != 40 || v.cap < 40) return 1;
    for (int i = 0; i < 40; i++) if (v.data[i] != (uint8_t)i) return 1;
    if (vec_push(NULL, 0) != -1) return 1;
    free(v.data);
    return 0;
}"""},
    {"cat": "mem", "fn": "vec_free", "sig": "void vec_free(struct VecU8 *v)",
     "desc": "frees the data pointer of struct VecU8 { uint8_t *data; size_t len; size_t cap; }, sets it to NULL, and resets len and cap to 0; does nothing when v is NULL",
     "code": """struct VecU8 { uint8_t *data; size_t len; size_t cap; };

void vec_free(struct VecU8 *v) {
    if (v == NULL) {
        return;
    }
    free(v->data);
    v->data = NULL;
    v->len = 0;
    v->cap = 0;
}""",
     "test": """int main(void) {
    struct VecU8 v = {NULL, 0, 0};
    vec_free(&v);
    if (v.data != NULL || v.len != 0 || v.cap != 0) return 1;
    struct VecU8 *w = (struct VecU8 *)malloc(sizeof(struct VecU8));
    w->data = (uint8_t *)malloc(8);
    w->len = 8;
    w->cap = 8;
    vec_free(w);
    if (w->data != NULL || w->len != 0 || w->cap != 0) return 1;
    free(w);
    vec_free(NULL);
    return 0;
}"""},
    {"cat": "state", "fn": "step_parser", "sig": "enum ParseState step_parser(enum ParseState st, char c)",
     "desc": "advances a state machine over enum ParseState { PS_START, PS_NUM, PS_DONE, PS_ERR } on character c: from PS_START a digit goes to PS_NUM else PS_ERR; from PS_NUM a digit stays PS_NUM, a NUL ends to PS_DONE, anything else PS_ERR; PS_DONE and PS_ERR are sticky and always return PS_ERR",
     "code": """enum ParseState { PS_START, PS_NUM, PS_DONE, PS_ERR };

enum ParseState step_parser(enum ParseState st, char c) {
    switch (st) {
        case PS_START:
            return (c >= '0' && c <= '9') ? PS_NUM : PS_ERR;
        case PS_NUM:
            if (c >= '0' && c <= '9') {
                return PS_NUM;
            }
            return (c == '\\0') ? PS_DONE : PS_ERR;
        case PS_DONE:
        case PS_ERR:
        default:
            return PS_ERR;
    }
}""",
     "test": """int main(void) {
    if (step_parser(PS_START, '5') != PS_NUM) return 1;
    if (step_parser(PS_START, 'x') != PS_ERR) return 1;
    if (step_parser(PS_NUM, '7') != PS_NUM) return 1;
    if (step_parser(PS_NUM, '\\0') != PS_DONE) return 1;
    if (step_parser(PS_NUM, 'x') != PS_ERR) return 1;
    if (step_parser(PS_DONE, '1') != PS_ERR) return 1;
    if (step_parser(PS_ERR, '1') != PS_ERR) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "saturating_sub_int", "sig": "int saturating_sub_int(int a, int b)",
     "desc": "computes a - b clamped to [INT_MIN, INT_MAX] without signed overflow undefined behavior, checking for underflow and overflow BEFORE the subtraction",
     "code": """int saturating_sub_int(int a, int b) {
    if (b > 0 && a < INT_MIN + b) {
        return INT_MIN;
    }
    if (b < 0 && a > INT_MAX + b) {
        return INT_MAX;
    }
    return a - b;
}""",
     "test": """int main(void) {
    if (saturating_sub_int(10, 3) != 7) return 1;
    if (saturating_sub_int(-10, 3) != -13) return 1;
    if (saturating_sub_int(INT_MIN, 1) != INT_MIN) return 1;
    if (saturating_sub_int(INT_MAX, -1) != INT_MAX) return 1;
    if (saturating_sub_int(INT_MIN + 5, 10) != INT_MIN) return 1;
    if (saturating_sub_int(0, 0) != 0) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "binary_search_u32", "sig": "size_t binary_search_u32(const uint32_t *arr, size_t len, uint32_t target)",
     "desc": "returns the index of target in the sorted array or len if not found, using a half-open [lo, hi) range so len == 0 and mid never underflow, and returning len for a NULL array",
     "code": """size_t binary_search_u32(const uint32_t *arr, size_t len, uint32_t target) {
    if (arr == NULL || len == 0) {
        return len;
    }
    size_t lo = 0;
    size_t hi = len;
    while (lo < hi) {
        size_t mid = lo + (hi - lo) / 2;
        if (arr[mid] == target) {
            return mid;
        } else if (arr[mid] < target) {
            lo = mid + 1;
        } else {
            hi = mid;
        }
    }
    return len;
}""",
     "test": """int main(void) {
    uint32_t a[5] = {1, 3, 5, 7, 9};
    if (binary_search_u32(a, 5, 5) != 2) return 1;
    if (binary_search_u32(a, 5, 1) != 0) return 1;
    if (binary_search_u32(a, 5, 9) != 4) return 1;
    if (binary_search_u32(a, 5, 4) != 5) return 1;
    if (binary_search_u32(a, 0, 1) != 0) return 1;
    if (binary_search_u32(NULL, 5, 1) != 5) return 1;
    return 0;
}"""},
    {"cat": "mem", "fn": "cmp_bytes_ct", "sig": "int cmp_bytes_ct(const unsigned char *a, const unsigned char *b, size_t len)",
     "desc": "compares len bytes of a and b in constant time, returning 0 if equal and 1 if different, treating a NULL array as equal only to itself",
     "code": """int cmp_bytes_ct(const unsigned char *a, const unsigned char *b, size_t len) {
    if (a == NULL || b == NULL) {
        return (a == b) ? 0 : 1;
    }
    unsigned diff = 0;
    for (size_t i = 0; i < len; i++) {
        diff |= (unsigned)(a[i] ^ b[i]);
    }
    return (diff == 0) ? 0 : 1;
}""",
     "test": """int main(void) {
    unsigned char a[3] = {1, 2, 3};
    unsigned char b[3] = {1, 2, 3};
    unsigned char c[3] = {1, 2, 4};
    if (cmp_bytes_ct(a, b, 3) != 0) return 1;
    if (cmp_bytes_ct(a, c, 3) != 1) return 1;
    if (cmp_bytes_ct(a, a, 3) != 0) return 1;
    if (cmp_bytes_ct(NULL, NULL, 3) != 0) return 1;
    if (cmp_bytes_ct(NULL, a, 3) != 1) return 1;
    if (cmp_bytes_ct(a, NULL, 3) != 1) return 1;
    return 0;
}"""},
    {"cat": "mem", "fn": "ring_init", "sig": "void ring_init(struct RingBuf *rb)",
     "desc": "zeroes every field of struct RingBuf { unsigned char data[64]; size_t head; size_t tail; size_t count; } with memset, doing nothing when rb is NULL",
     "code": """struct RingBuf { unsigned char data[64]; size_t head; size_t tail; size_t count; };

void ring_init(struct RingBuf *rb) {
    if (rb == NULL) {
        return;
    }
    memset(rb, 0, sizeof(*rb));
}""",
     "test": """int main(void) {
    struct RingBuf rb;
    rb.head = 5;
    rb.tail = 3;
    rb.count = 2;
    rb.data[0] = 9;
    ring_init(&rb);
    if (rb.head != 0 || rb.tail != 0 || rb.count != 0 || rb.data[0] != 0) return 1;
    ring_init(NULL);
    return 0;
}"""},
]