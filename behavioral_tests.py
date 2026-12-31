# Behavioral test harnesses for the 12 held-out PoC eval tasks.
# Each value is a full main() that exercises the generated function with known
# inputs and returns 0 on pass, nonzero on fail. The runner compiles
# [prelude + generated_code + test] into a binary and runs it.
# Tests use conventional signatures; edge cases are chosen to catch real bugs
# (e.g. second_largest includes negatives to expose a bad -1 initializer).

TESTS = {
    "capitalize_first": r"""
int main(void) {
    char s1[] = "hello"; capitalize_first(s1);
    if (strcmp(s1, "Hello") != 0) return 1;
    char s2[] = "Hello"; capitalize_first(s2);
    if (strcmp(s2, "Hello") != 0) return 1;
    char s3[] = "1abc"; capitalize_first(s3);
    if (strcmp(s3, "1abc") != 0) return 1;
    char s4[] = ""; capitalize_first(s4);
    if (s4[0] != '\0') return 1;
    return 0;
}
""",
    "bsearch_rec": r"""
int main(void) {
    int a[] = {1, 3, 5, 7, 9, 11};
    if (bsearch_rec(a, 0, 5, 7) != 3) return 1;
    if (bsearch_rec(a, 0, 5, 1) != 0) return 1;
    if (bsearch_rec(a, 0, 5, 11) != 5) return 1;
    if (bsearch_rec(a, 0, 5, 4) != -1) return 1;
    return 0;
}
""",
    "is_sorted": r"""
int main(void) {
    int a[] = {1, 2, 3, 4, 4};
    if (!is_sorted(a, 5)) return 1;
    int b[] = {3, 1, 2};
    if (is_sorted(b, 3)) return 1;
    int c[] = {5};
    if (!is_sorted(c, 1)) return 1;
    return 0;
}
""",
    "count_char": r"""
int main(void) {
    if (count_char("banana", 'a') != 3) return 1;
    if (count_char("hello", 'l') != 2) return 1;
    if (count_char("", 'x') != 0) return 1;
    if (count_char("aaa", 'z') != 0) return 1;
    return 0;
}
""",
    "factorial": r"""
int main(void) {
    if (factorial(0) != 1ULL) return 1;
    if (factorial(1) != 1ULL) return 1;
    if (factorial(5) != 120ULL) return 1;
    if (factorial(10) != 3628800ULL) return 1;
    return 0;
}
""",
    "second_largest": r"""
int main(void) {
    int a[] = {1, 5, 3, 4, 2};
    if (second_largest(a, 5) != 4) return 1;
    int b[] = {9, 9, 4};
    if (second_largest(b, 3) != 4) return 1;
    int c[] = {-5, -2, -9};
    if (second_largest(c, 3) != -5) return 1;
    int d[] = {7};
    if (second_largest(d, 1) != 0) return 1;
    return 0;
}
""",
    "middle": r"""
static struct Node *bmk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *h = bmk(1); h->next = bmk(2); h->next->next = bmk(3); h->next->next->next = bmk(4); h->next->next->next->next = bmk(5);
    struct Node *m = middle(h);
    if (m == NULL || m->val != 3) return 1;
    struct Node *h2 = bmk(1); h2->next = bmk(2); h2->next->next = bmk(3); h2->next->next->next = bmk(4);
    struct Node *m2 = middle(h2);
    if (m2 == NULL || m2->val != 3) return 1;
    return 0;
}
""",
    "my_strcpy": r"""
int main(void) {
    char dst[32];
    my_strcpy(dst, "hello");
    if (strcmp(dst, "hello") != 0) return 1;
    char d2[32];
    my_strcpy(d2, "");
    if (d2[0] != '\0') return 1;
    char d3[32];
    my_strcpy(d3, "a b c");
    if (strcmp(d3, "a b c") != 0) return 1;
    return 0;
}
""",
    "remove_duplicates_sorted": r"""
int main(void) {
    int a[] = {1, 1, 2, 2, 2, 3};
    int n = remove_duplicates_sorted(a, 6);
    if (n != 3) return 1;
    if (a[0] != 1 || a[1] != 2 || a[2] != 3) return 1;
    int b[] = {5};
    if (remove_duplicates_sorted(b, 1) != 1) return 1;
    int c[1] = {0};
    if (remove_duplicates_sorted(c, 0) != 0) return 1;
    return 0;
}
""",
    "free_list": r"""
static struct Node *bmk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *h = bmk(1); h->next = bmk(2); h->next->next = bmk(3);
    free_list(h);
    return 0;
}
""",
    "insertion_sort": r"""
int main(void) {
    int a[] = {5, 2, 4, 1, 3};
    insertion_sort(a, 5);
    for (int i = 0; i < 5; i++) if (a[i] != i + 1) return 1;
    int b[] = {1};
    insertion_sort(b, 1);
    if (b[0] != 1) return 1;
    int c[] = {3, 3, 1};
    insertion_sort(c, 3);
    if (c[0] != 1 || c[1] != 3 || c[2] != 3) return 1;
    return 0;
}
""",
    "is_power_of_two": r"""
int main(void) {
    if (!is_power_of_two(1)) return 1;
    if (!is_power_of_two(2)) return 1;
    if (!is_power_of_two(16)) return 1;
    if (!is_power_of_two(1024)) return 1;
    if (is_power_of_two(0)) return 1;
    if (is_power_of_two(3)) return 1;
    if (is_power_of_two(6)) return 1;
    return 0;
}
""",
}