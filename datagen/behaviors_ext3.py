# Behavior pool extension 3: two-pointer / middle / cycle patterns (the v2 weak spot)
# plus a few gap-fills. All function names are distinct from the held-out benchmark.
# Each behavior: cat, fn, sig, desc, code (reference impl), test (main harness).

BEHAVIORS = [
    {"cat": "linked_list", "fn": "kth_from_start", "sig": "int kth_from_start(struct Node *head, int k)",
     "desc": "returns the value of the k-th node from the start (0-indexed), or -1 if k is out of range",
     "code": """struct Node { int val; struct Node *next; };

int kth_from_start(struct Node *head, int k) {
    struct Node *p = head;
    while (k > 0) {
        if (p == NULL) {
            return -1;
        }
        p = p->next;
        k--;
    }
    if (p == NULL) {
        return -1;
    }
    return p->val;
}""",
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *h = mk(1); h->next = mk(2); h->next->next = mk(3);
    if (kth_from_start(h, 0) != 1) return 1;
    if (kth_from_start(h, 1) != 2) return 1;
    if (kth_from_start(h, 2) != 3) return 1;
    if (kth_from_start(h, 5) != -1) return 1;
    if (kth_from_start(NULL, 0) != -1) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "delete_middle_node", "sig": "struct Node *delete_middle_node(struct Node *head)",
     "desc": "deletes and frees the middle node of the list (the second middle when there are two) and returns the head",
     "code": """struct Node { int val; struct Node *next; };

struct Node *delete_middle_node(struct Node *head) {
    if (head == NULL) {
        return NULL;
    }
    if (head->next == NULL) {
        free(head);
        return NULL;
    }
    struct Node *prev = NULL;
    struct Node *slow = head;
    struct Node *fast = head;
    while (fast != NULL && fast->next != NULL) {
        prev = slow;
        slow = slow->next;
        fast = fast->next->next;
    }
    if (prev == NULL) {
        head = slow->next;
        free(slow);
        return head;
    }
    prev->next = slow->next;
    free(slow);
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
    int v1[] = {1, 2, 4, 5};
    struct Node *a = mk(1); a->next = mk(2); a->next->next = mk(3); a->next->next->next = mk(4); a->next->next->next->next = mk(5);
    a = delete_middle_node(a);
    if (!list_eq(a, v1, 4)) return 1;
    int v2[] = {1, 2, 4};
    struct Node *b = mk(1); b->next = mk(2); b->next->next = mk(3); b->next->next->next = mk(4);
    b = delete_middle_node(b);
    if (!list_eq(b, v2, 3)) return 1;
    struct Node *c = mk(1);
    c = delete_middle_node(c);
    if (c != NULL) return 1;
    if (delete_middle_node(NULL) != NULL) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "happy_number", "sig": "bool happy_number(int n)",
     "desc": "returns true if n is a happy number (repeatedly summing the squares of its digits eventually reaches 1); non-positive inputs are not happy",
     "code": """bool happy_number(int n) {
    if (n <= 0) {
        return false;
    }
    while (n != 1 && n != 4) {
        int s = 0;
        while (n > 0) {
            int d = n % 10;
            s += d * d;
            n /= 10;
        }
        n = s;
    }
    return n == 1;
}""",
     "test": """int main(void) {
    if (!happy_number(1)) return 1;
    if (!happy_number(7)) return 1;
    if (!happy_number(19)) return 1;
    if (happy_number(4)) return 1;
    if (happy_number(2)) return 1;
    if (happy_number(0)) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "pair_sum_sorted", "sig": "bool pair_sum_sorted(const int *a, int n, int target)",
     "desc": "returns true if any two elements of the sorted array a sum to target (two-pointer technique)",
     "code": """bool pair_sum_sorted(const int *a, int n, int target) {
    int lo = 0;
    int hi = n - 1;
    while (lo < hi) {
        int s = a[lo] + a[hi];
        if (s == target) {
            return true;
        } else if (s < target) {
            lo++;
        } else {
            hi--;
        }
    }
    return false;
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 3, 4, 6};
    if (!pair_sum_sorted(a, 5, 6)) return 1;
    if (!pair_sum_sorted(a, 5, 7)) return 1;
    if (!pair_sum_sorted(a, 5, 3)) return 1;
    if (pair_sum_sorted(a, 5, 100)) return 1;
    if (pair_sum_sorted(a, 5, 2)) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "list_pop_front", "sig": "struct Node *list_pop_front(struct Node *head)",
     "desc": "removes and frees the head node, returning the new head (NULL if the list was empty)",
     "code": """struct Node { int val; struct Node *next; };

struct Node *list_pop_front(struct Node *head) {
    if (head == NULL) {
        return NULL;
    }
    struct Node *nxt = head->next;
    free(head);
    return nxt;
}""",
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *h = mk(1); h->next = mk(2); h->next->next = mk(3);
    h = list_pop_front(h);
    if (h == NULL || h->val != 2) return 1;
    if (h->next == NULL || h->next->val != 3) return 1;
    h = list_pop_front(h);
    if (h == NULL || h->val != 3) return 1;
    h = list_pop_front(h);
    if (h != NULL) return 1;
    if (list_pop_front(NULL) != NULL) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "all_digits", "sig": "bool all_digits(const char *s)",
     "desc": "returns true if the string is non-empty and consists only of decimal digit characters",
     "code": """bool all_digits(const char *s) {
    if (s == NULL || *s == '\\0') {
        return false;
    }
    for (const char *p = s; *p != '\\0'; p++) {
        if (*p < '0' || *p > '9') {
            return false;
        }
    }
    return true;
}""",
     "test": """int main(void) {
    if (!all_digits("123")) return 1;
    if (!all_digits("0")) return 1;
    if (all_digits("12a3")) return 1;
    if (all_digits("")) return 1;
    if (all_digits(" 1")) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "str_repeat", "sig": "char *str_repeat(char c, int n)",
     "desc": "allocates and returns a new string consisting of n copies of c (empty string if n <= 0)",
     "code": """char *str_repeat(char c, int n) {
    if (n <= 0) {
        char *e = malloc(1);
        if (e != NULL) {
            e[0] = '\\0';
        }
        return e;
    }
    char *out = malloc((size_t)n + 1);
    if (out == NULL) {
        return NULL;
    }
    for (int i = 0; i < n; i++) {
        out[i] = c;
    }
    out[n] = '\\0';
    return out;
}""",
     "test": """int main(void) {
    char *r = str_repeat('a', 3);
    if (strcmp(r, "aaa") != 0) return 1;
    free(r);
    r = str_repeat('x', 0);
    if (strcmp(r, "") != 0) return 1;
    free(r);
    r = str_repeat('b', 1);
    if (strcmp(r, "b") != 0) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "product_digits", "sig": "int product_digits(int n)",
     "desc": "returns the product of the decimal digits of a non-negative integer n (0 if n is 0)",
     "code": """int product_digits(int n) {
    if (n == 0) {
        return 0;
    }
    int p = 1;
    while (n > 0) {
        p *= n % 10;
        n /= 10;
    }
    return p;
}""",
     "test": """int main(void) {
    if (product_digits(0) != 0) return 1;
    if (product_digits(123) != 6) return 1;
    if (product_digits(9) != 9) return 1;
    if (product_digits(10) != 0) return 1;
    if (product_digits(111) != 1) return 1;
    return 0;
}"""},
    {"cat": "bit", "fn": "parity", "sig": "int parity(unsigned int x)",
     "desc": "returns 1 if x has an odd number of set bits, otherwise 0",
     "code": """int parity(unsigned int x) {
    int p = 0;
    while (x != 0) {
        p ^= (int)(x & 1u);
        x >>= 1;
    }
    return p;
}""",
     "test": """int main(void) {
    if (parity(0) != 0) return 1;
    if (parity(1) != 1) return 1;
    if (parity(3) != 0) return 1;
    if (parity(7) != 1) return 1;
    if (parity(0xFu) != 0) return 1;
    return 0;
}"""},
    {"cat": "tree", "fn": "tree_product", "sig": "long tree_product(const struct TNode *root)",
     "desc": "returns the product of all node values in the binary tree as a long (1 for an empty tree)",
     "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

long tree_product(const struct TNode *root) {
    if (root == NULL) {
        return 1;
    }
    return (long)root->val * tree_product(root->left) * tree_product(root->right);
}""",
     "test": """static struct TNode *mk(int v) { struct TNode *n = malloc(sizeof(struct TNode)); n->val = v; n->left = n->right = NULL; return n; }
int main(void) {
    if (tree_product(NULL) != 1) return 1;
    struct TNode *r = mk(2); r->left = mk(3); r->right = mk(4);
    if (tree_product(r) != 24) return 1;
    struct TNode *z = mk(5); z->left = mk(0);
    if (tree_product(z) != 0) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "array_product", "sig": "long array_product(const int *a, int n)",
     "desc": "returns the product of all elements of the array as a long (1 for an empty array)",
     "code": """long array_product(const int *a, int n) {
    long p = 1;
    for (int i = 0; i < n; i++) {
        p *= a[i];
    }
    return p;
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 3, 4};
    if (array_product(a, 4) != 24) return 1;
    int b[1] = {7};
    if (array_product(b, 0) != 1) return 1;
    int c[] = {0, 5};
    if (array_product(c, 2) != 0) return 1;
    return 0;
}"""},
]