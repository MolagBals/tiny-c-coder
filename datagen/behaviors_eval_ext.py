# Additional HELD-OUT eval behaviors (never trained on). Expands the benchmark.
# All function names are distinct from the existing 88-name pool. Each behavior:
# cat, fn, sig, desc, code (reference impl), test (main harness).
BEHAVIORS = [
    {"cat": "array", "fn": "rotate_array", "sig": "void rotate_array(int *a, int n, int k)",
     "desc": "rotates the array left by k positions in place (k may exceed n), using the reversal algorithm",
     "code": """static void rot_reverse(int *a, int lo, int hi) {
    while (lo < hi) {
        int t = a[lo];
        a[lo] = a[hi];
        a[hi] = t;
        lo++;
        hi--;
    }
}

void rotate_array(int *a, int n, int k) {
    if (n <= 1) {
        return;
    }
    k %= n;
    if (k < 0) {
        k += n;
    }
    if (k == 0) {
        return;
    }
    rot_reverse(a, 0, k - 1);
    rot_reverse(a, k, n - 1);
    rot_reverse(a, 0, n - 1);
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 3, 4, 5};
    rotate_array(a, 5, 2);
    int e[] = {3, 4, 5, 1, 2};
    for (int i = 0; i < 5; i++) if (a[i] != e[i]) return 1;
    int b[] = {1, 2, 3};
    rotate_array(b, 3, 0);
    if (b[0] != 1 || b[1] != 2 || b[2] != 3) return 1;
    int c[] = {1, 2, 3, 4, 5};
    rotate_array(c, 5, 5);
    if (c[0] != 1 || c[4] != 5) return 1;
    int d[] = {1, 2, 3};
    rotate_array(d, 3, 7);
    if (d[0] != 2 || d[1] != 3 || d[2] != 1) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "merge_sorted_arrays", "sig": "int merge_sorted_arrays(const int *a, int na, const int *b, int nb, int *out)",
     "desc": "merges two sorted arrays a and b into out and returns the total number of elements written",
     "code": """int merge_sorted_arrays(const int *a, int na, const int *b, int nb, int *out) {
    int i = 0, j = 0, k = 0;
    while (i < na && j < nb) {
        if (a[i] <= b[j]) {
            out[k++] = a[i++];
        } else {
            out[k++] = b[j++];
        }
    }
    while (i < na) {
        out[k++] = a[i++];
    }
    while (j < nb) {
        out[k++] = b[j++];
    }
    return k;
}""",
     "test": """int main(void) {
    int a[] = {1, 3, 5}, b[] = {2, 4, 6}, out[10];
    int n = merge_sorted_arrays(a, 3, b, 3, out);
    if (n != 6) return 1;
    int e[] = {1, 2, 3, 4, 5, 6};
    for (int i = 0; i < 6; i++) if (out[i] != e[i]) return 1;
    int c[] = {9};
    int m = merge_sorted_arrays(c, 1, b, 0, out);
    if (m != 1 || out[0] != 9) return 1;
    int d[1] = {0};
    if (merge_sorted_arrays(d, 0, c, 1, out) != 1 || out[0] != 9) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "count_negatives", "sig": "int count_negatives(const int *a, int n)",
     "desc": "returns how many elements of the array are negative",
     "code": """int count_negatives(const int *a, int n) {
    int c = 0;
    for (int i = 0; i < n; i++) {
        if (a[i] < 0) {
            c++;
        }
    }
    return c;
}""",
     "test": """int main(void) {
    int a[] = {-1, -2, 3, 0, -5};
    if (count_negatives(a, 5) != 3) return 1;
    int b[] = {1, 2, 3};
    if (count_negatives(b, 3) != 0) return 1;
    int c[1] = {0};
    if (count_negatives(c, 0) != 0) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "count_vowels", "sig": "int count_vowels(const char *s)",
     "desc": "returns the number of vowels (a, e, i, o, u, case-insensitive) in the string",
     "code": """int count_vowels(const char *s) {
    int c = 0;
    for (const char *p = s; *p != '\\0'; p++) {
        char ch = *p;
        if (ch >= 'a' && ch <= 'z') {
            ch = ch - ('a' - 'A');
        }
        if (ch == 'A' || ch == 'E' || ch == 'I' || ch == 'O' || ch == 'U') {
            c++;
        }
    }
    return c;
}""",
     "test": """int main(void) {
    if (count_vowels("Hello World") != 3) return 1;
    if (count_vowels("AEIOU") != 5) return 1;
    if (count_vowels("aeiou") != 5) return 1;
    if (count_vowels("xyz") != 0) return 1;
    if (count_vowels("") != 0) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "remove_char", "sig": "void remove_char(char *s, char c)",
     "desc": "removes every occurrence of the character c from the string in place",
     "code": """void remove_char(char *s, char c) {
    int w = 0;
    for (int r = 0; s[r] != '\\0'; r++) {
        if (s[r] != c) {
            s[w++] = s[r];
        }
    }
    s[w] = '\\0';
}""",
     "test": """int main(void) {
    char a[] = "abcdef";
    remove_char(a, 'c');
    if (strcmp(a, "abdef") != 0) return 1;
    char b[] = "abcdef";
    remove_char(b, 'z');
    if (strcmp(b, "abcdef") != 0) return 1;
    char c[] = "aaa";
    remove_char(c, 'a');
    if (strcmp(c, "") != 0) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "to_title_case", "sig": "void to_title_case(char *s)",
     "desc": "uppercases the first character of each whitespace-separated word in place, leaving all other characters unchanged",
     "code": """void to_title_case(char *s) {
    bool at_start = true;
    for (char *p = s; *p != '\\0'; p++) {
        if (*p == ' ' || *p == '\\t') {
            at_start = true;
        } else {
            if (at_start && *p >= 'a' && *p <= 'z') {
                *p = *p - ('a' - 'A');
            }
            at_start = false;
        }
    }
}""",
     "test": """int main(void) {
    char a[] = "hello world";
    to_title_case(a);
    if (strcmp(a, "Hello World") != 0) return 1;
    char b[] = "hello";
    to_title_case(b);
    if (strcmp(b, "Hello") != 0) return 1;
    char c[] = "HELLO world";
    to_title_case(c);
    if (strcmp(c, "HELLO World") != 0) return 1;
    char d[] = "one two three";
    to_title_case(d);
    if (strcmp(d, "One Two Three") != 0) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "count_digits", "sig": "int count_digits(int n)",
     "desc": "returns the number of decimal digits in n (0 counts as one digit; the sign of n is ignored)",
     "code": """int count_digits(int n) {
    if (n == 0) {
        return 1;
    }
    if (n < 0) {
        n = -n;
    }
    int c = 0;
    while (n > 0) {
        c++;
        n /= 10;
    }
    return c;
}""",
     "test": """int main(void) {
    if (count_digits(0) != 1) return 1;
    if (count_digits(5) != 1) return 1;
    if (count_digits(10) != 2) return 1;
    if (count_digits(123) != 3) return 1;
    if (count_digits(-45) != 2) return 1;
    if (count_digits(999999) != 6) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "is_perfect_square", "sig": "bool is_perfect_square(int n)",
     "desc": "returns true if n is a perfect square (n must be non-negative)",
     "code": """bool is_perfect_square(int n) {
    if (n < 0) {
        return false;
    }
    if (n == 0) {
        return true;
    }
    long r = 1;
    while (r * r < n) {
        r++;
    }
    return r * r == n;
}""",
     "test": """int main(void) {
    if (!is_perfect_square(0)) return 1;
    if (!is_perfect_square(1)) return 1;
    if (!is_perfect_square(4)) return 1;
    if (!is_perfect_square(16)) return 1;
    if (!is_perfect_square(144)) return 1;
    if (is_perfect_square(2)) return 1;
    if (is_perfect_square(15)) return 1;
    if (is_perfect_square(-1)) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "ceil_div", "sig": "int ceil_div(int a, int b)",
     "desc": "returns the ceiling of a divided by b for non-negative a and positive b (0 otherwise)",
     "code": """int ceil_div(int a, int b) {
    if (b <= 0 || a <= 0) {
        return 0;
    }
    return (a + b - 1) / b;
}""",
     "test": """int main(void) {
    if (ceil_div(7, 3) != 3) return 1;
    if (ceil_div(6, 3) != 2) return 1;
    if (ceil_div(1, 3) != 1) return 1;
    if (ceil_div(0, 5) != 0) return 1;
    if (ceil_div(10, 1) != 10) return 1;
    if (ceil_div(5, 10) != 1) return 1;
    return 0;
}"""},
    {"cat": "bit", "fn": "highest_set_bit", "sig": "int highest_set_bit(unsigned int x)",
     "desc": "returns the 0-based index of the highest set bit of x, or -1 if x is zero",
     "code": """int highest_set_bit(unsigned int x) {
    if (x == 0) {
        return -1;
    }
    int idx = -1;
    while (x > 0) {
        idx++;
        x >>= 1;
    }
    return idx;
}""",
     "test": """int main(void) {
    if (highest_set_bit(0) != -1) return 1;
    if (highest_set_bit(1) != 0) return 1;
    if (highest_set_bit(2) != 1) return 1;
    if (highest_set_bit(8) != 3) return 1;
    if (highest_set_bit(255) != 7) return 1;
    return 0;
}"""},
    {"cat": "bit", "fn": "reverse_byte", "sig": "unsigned char reverse_byte(unsigned char b)",
     "desc": "reverses the order of the 8 bits of the byte",
     "code": """unsigned char reverse_byte(unsigned char b) {
    unsigned char r = 0;
    for (int i = 0; i < 8; i++) {
        r = (unsigned char)((r << 1) | ((b >> i) & 1));
    }
    return r;
}""",
     "test": """int main(void) {
    if (reverse_byte(0x00) != 0x00) return 1;
    if (reverse_byte(0x01) != 0x80) return 1;
    if (reverse_byte(0x80) != 0x01) return 1;
    if (reverse_byte(0xFF) != 0xFF) return 1;
    if (reverse_byte(0x0F) != 0xF0) return 1;
    if (reverse_byte(0x10) != 0x08) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "delete_duplicates_sorted_list", "sig": "struct Node *delete_duplicates_sorted_list(struct Node *head)",
     "desc": "removes duplicate values from a sorted singly linked list in place and returns the head",
     "code": """struct Node { int val; struct Node *next; };

struct Node *delete_duplicates_sorted_list(struct Node *head) {
    struct Node *cur = head;
    while (cur != NULL && cur->next != NULL) {
        if (cur->val == cur->next->val) {
            struct Node *dup = cur->next;
            cur->next = dup->next;
            free(dup);
        } else {
            cur = cur->next;
        }
    }
    return head;
}""",
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
static int list_eq(struct Node *h, const int *vals, int n) {
    for (int i = 0; i < n; i++) {
        if (h == NULL || h->val != vals[i]) {
            return 0;
        }
        h = h->next;
    }
    return h == NULL;
}
int main(void) {
    int v1[] = {1, 2, 3};
    struct Node *a = mk(1); a->next = mk(1); a->next->next = mk(2); a->next->next->next = mk(2); a->next->next->next->next = mk(2); a->next->next->next->next->next = mk(3);
    a = delete_duplicates_sorted_list(a);
    if (!list_eq(a, v1, 3)) return 1;
    int v2[] = {5};
    struct Node *b = mk(5);
    b = delete_duplicates_sorted_list(b);
    if (!list_eq(b, v2, 1)) return 1;
    if (delete_duplicates_sorted_list(NULL) != NULL) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "palindrome_list", "sig": "bool palindrome_list(struct Node *head)",
     "desc": "returns true if the sequence of values in the linked list reads the same forwards and backwards",
     "code": """struct Node { int val; struct Node *next; };

static bool pal_check(const int *arr, int n) {
    int lo = 0, hi = n - 1;
    while (lo < hi) {
        if (arr[lo] != arr[hi]) {
            return false;
        }
        lo++;
        hi--;
    }
    return true;
}

bool palindrome_list(struct Node *head) {
    int n = 0;
    for (struct Node *p = head; p != NULL; p = p->next) {
        n++;
    }
    if (n <= 1) {
        return true;
    }
    int *arr = malloc(sizeof(int) * (size_t)n);
    if (arr == NULL) {
        return false;
    }
    int i = 0;
    for (struct Node *p = head; p != NULL; p = p->next) {
        arr[i++] = p->val;
    }
    bool ok = pal_check(arr, n);
    free(arr);
    return ok;
}""",
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *a = mk(1); a->next = mk(2); a->next->next = mk(1);
    if (!palindrome_list(a)) return 1;
    struct Node *b = mk(1); b->next = mk(2); b->next->next = mk(2); b->next->next->next = mk(1);
    if (!palindrome_list(b)) return 1;
    struct Node *c = mk(1); c->next = mk(2); c->next->next = mk(3);
    if (palindrome_list(c)) return 1;
    struct Node *d = mk(5);
    if (!palindrome_list(d)) return 1;
    if (!palindrome_list(NULL)) return 1;
    return 0;
}"""},
    {"cat": "tree", "fn": "is_balanced_tree", "sig": "bool is_balanced_tree(struct TNode *root)",
     "desc": "returns true if the binary tree is height-balanced (at every node the two subtree heights differ by at most 1)",
     "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

static int bal_h(const struct TNode *root) {
    if (root == NULL) {
        return 0;
    }
    int l = bal_h(root->left);
    if (l == -1) {
        return -1;
    }
    int r = bal_h(root->right);
    if (r == -1) {
        return -1;
    }
    if (l > r + 1 || r > l + 1) {
        return -1;
    }
    return 1 + (l > r ? l : r);
}

bool is_balanced_tree(struct TNode *root) {
    return bal_h(root) != -1;
}""",
     "test": """static struct TNode *mk(int v) { struct TNode *n = malloc(sizeof(struct TNode)); n->val = v; n->left = n->right = NULL; return n; }
int main(void) {
    struct TNode *a = mk(2); a->left = mk(1); a->right = mk(3);
    if (!is_balanced_tree(a)) return 1;
    struct TNode *b = mk(1); b->left = mk(2); b->left->left = mk(3);
    if (is_balanced_tree(b)) return 1;
    struct TNode *c = mk(4); c->left = mk(2); c->right = mk(6); c->left->left = mk(1); c->left->right = mk(3); c->right->left = mk(5); c->right->right = mk(7);
    if (!is_balanced_tree(c)) return 1;
    if (!is_balanced_tree(NULL)) return 1;
    return 0;
}"""},
    {"cat": "tree", "fn": "tree_diameter", "sig": "int tree_diameter(const struct TNode *root)",
     "desc": "returns the length of the longest path between any two nodes in the binary tree, measured in edges",
     "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

static int diam_h(const struct TNode *root, int *best) {
    if (root == NULL) {
        return 0;
    }
    int l = diam_h(root->left, best);
    int r = diam_h(root->right, best);
    if (l + r > *best) {
        *best = l + r;
    }
    return 1 + (l > r ? l : r);
}

int tree_diameter(const struct TNode *root) {
    int best = 0;
    diam_h(root, &best);
    return best;
}""",
     "test": """static struct TNode *mk(int v) { struct TNode *n = malloc(sizeof(struct TNode)); n->val = v; n->left = n->right = NULL; return n; }
int main(void) {
    struct TNode *a = mk(1); a->left = mk(2); a->left->left = mk(3);
    if (tree_diameter(a) != 2) return 1;
    struct TNode *b = mk(2); b->left = mk(1); b->right = mk(3);
    if (tree_diameter(b) != 2) return 1;
    struct TNode *c = mk(5);
    if (tree_diameter(c) != 0) return 1;
    if (tree_diameter(NULL) != 0) return 1;
    return 0;
}"""},
    {"cat": "stack", "fn": "is_valid_parens", "sig": "bool is_valid_parens(const char *s)",
     "desc": "returns true if the parentheses in the string are well-balanced and properly nested (other characters are ignored)",
     "code": """bool is_valid_parens(const char *s) {
    int top = 0;
    for (const char *p = s; *p != '\\0'; p++) {
        if (*p == '(') {
            top++;
        } else if (*p == ')') {
            if (top == 0) {
                return false;
            }
            top--;
        }
    }
    return top == 0;
}""",
     "test": """int main(void) {
    if (!is_valid_parens("()")) return 1;
    if (!is_valid_parens("(())")) return 1;
    if (!is_valid_parens("()()")) return 1;
    if (!is_valid_parens("a(b)c")) return 1;
    if (!is_valid_parens("")) return 1;
    if (is_valid_parens("(")) return 1;
    if (is_valid_parens(")")) return 1;
    if (is_valid_parens(")(")) return 1;
    if (is_valid_parens("((()))(")) return 1;
    return 0;
}"""},
]