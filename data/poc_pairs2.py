# PoC dataset batch 2: more distinct structured-NL -> C pairs.
# Instruction openers are deliberately varied (Write / Implement / Create / Define / Give me)
# to add phrasing diversity without a separate paraphrase pass.

PAIRS = [
    # ---------- linked lists (more) ----------
    {
        "cat": "linked_list",
        "instruction": "Implement free_list, which walks a singly linked list and frees every node.",
        "code": """struct Node { int val; struct Node *next; };

void free_list(struct Node *head) {
    while (head != NULL) {
        struct Node *nxt = head->next;
        free(head);
        head = nxt;
    }
}""",
    },
    {
        "cat": "linked_list",
        "instruction": "Create a C function list_search that returns a pointer to the first node whose value equals val, or NULL if there is no such node.",
        "code": """struct Node { int val; struct Node *next; };

struct Node *list_search(struct Node *head, int val) {
    for (struct Node *p = head; p != NULL; p = p->next) {
        if (p->val == val) {
            return p;
        }
    }
    return NULL;
}""",
    },
    {
        "cat": "linked_list",
        "instruction": "Define insert_sorted, which inserts val into an already-sorted singly linked list keeping it sorted, and returns the head.",
        "code": """struct Node { int val; struct Node *next; };

struct Node *insert_sorted(struct Node *head, int val) {
    struct Node *n = malloc(sizeof *n);
    if (n == NULL) {
        return head;
    }
    n->val = val;
    n->next = NULL;
    if (head == NULL || val <= head->val) {
        n->next = head;
        return n;
    }
    struct Node *p = head;
    while (p->next != NULL && p->next->val < val) {
        p = p->next;
    }
    n->next = p->next;
    p->next = n;
    return head;
}""",
    },
    {
        "cat": "linked_list",
        "instruction": "Write list_from_array that builds a singly linked list from an int array of length n and returns the head.",
        "code": """struct Node { int val; struct Node *next; };

struct Node *list_from_array(const int *a, int n) {
    struct Node *head = NULL;
    struct Node **tail = &head;
    for (int i = 0; i < n; i++) {
        struct Node *node = malloc(sizeof *node);
        if (node == NULL) {
            break;
        }
        node->val = a[i];
        node->next = NULL;
        *tail = node;
        tail = &node->next;
    }
    return head;
}""",
    },
    {
        "cat": "linked_list",
        "instruction": "Give me a function count_occurrences that counts how many nodes in a singly linked list hold a given value.",
        "code": """struct Node { int val; struct Node *next; };

int count_occurrences(struct Node *head, int val) {
    int c = 0;
    for (struct Node *p = head; p != NULL; p = p->next) {
        if (p->val == val) {
            c++;
        }
    }
    return c;
}""",
    },
    {
        "cat": "linked_list",
        "instruction": "Implement list_is_sorted that returns true if a singly linked list is in non-decreasing order.",
        "code": """struct Node { int val; struct Node *next; };

bool list_is_sorted(struct Node *head) {
    for (struct Node *p = head; p != NULL && p->next != NULL; p = p->next) {
        if (p->val > p->next->val) {
            return false;
        }
    }
    return true;
}""",
    },

    # ---------- strings (more) ----------
    {
        "cat": "string",
        "instruction": "Write my_strlen, a hand-rolled version of strlen that returns the length of a null-terminated string.",
        "code": """size_t my_strlen(const char *s) {
    const char *p = s;
    while (*p != '\\0') {
        p++;
    }
    return (size_t)(p - s);
}""",
    },
    {
        "cat": "string",
        "instruction": "Implement my_strcpy, which copies the null-terminated string src into dst and returns dst.",
        "code": """char *my_strcpy(char *dst, const char *src) {
    char *d = dst;
    while (*src != '\\0') {
        *d = *src;
        d++;
        src++;
    }
    *d = '\\0';
    return dst;
}""",
    },
    {
        "cat": "string",
        "instruction": "Create my_strcmp that compares two strings lexicographically and returns a negative, zero, or positive value like strcmp.",
        "code": """int my_strcmp(const char *a, const char *b) {
    while (*a != '\\0' && *a == *b) {
        a++;
        b++;
    }
    return (int)(unsigned char)*a - (int)(unsigned char)*b;
}""",
    },
    {
        "cat": "string",
        "instruction": "Define str_find that returns a pointer to the first occurrence of needle in hay, or NULL if needle is not present.",
        "code": """char *str_find(const char *hay, const char *needle) {
    if (*needle == '\\0') {
        return (char *)hay;
    }
    for (const char *p = hay; *p != '\\0'; p++) {
        const char *a = p;
        const char *b = needle;
        while (*a != '\\0' && *b != '\\0' && *a == *b) {
            a++;
            b++;
        }
        if (*b == '\\0') {
            return (char *)p;
        }
    }
    return NULL;
}""",
    },
    {
        "cat": "string",
        "instruction": "Write capitalize_first that lowercases nothing but uppercases the first character of the string in place.",
        "code": """void capitalize_first(char *s) {
    if (s == NULL || *s == '\\0') {
        return;
    }
    if (*s >= 'a' && *s <= 'z') {
        *s = *s - ('a' - 'A');
    }
}""",
    },
    {
        "cat": "string",
        "instruction": "Implement count_char that returns how many times the character c appears in the string s.",
        "code": """int count_char(const char *s, char c) {
    int n = 0;
    for (const char *p = s; *p != '\\0'; p++) {
        if (*p == c) {
            n++;
        }
    }
    return n;
}""",
    },
    {
        "cat": "string",
        "instruction": "Give me remove_char, which deletes every occurrence of c from the string s in place, keeping the result null-terminated.",
        "code": """void remove_char(char *s, char c) {
    if (s == NULL) {
        return;
    }
    char *w = s;
    for (const char *r = s; *r != '\\0'; r++) {
        if (*r != c) {
            *w++ = *r;
        }
    }
    *w = '\\0';
}""",
    },
    {
        "cat": "string",
        "instruction": "Write is_anagram that returns true if two strings are anagrams of each other (same characters, possibly different order).",
        "code": """bool is_anagram(const char *a, const char *b) {
    int ca[256] = {0};
    int cb[256] = {0};
    for (const char *p = a; *p != '\\0'; p++) {
        ca[(unsigned char)*p]++;
    }
    for (const char *p = b; *p != '\\0'; p++) {
        cb[(unsigned char)*p]++;
    }
    for (int i = 0; i < 256; i++) {
        if (ca[i] != cb[i]) {
            return false;
        }
    }
    return true;
}""",
    },
    {
        "cat": "string",
        "instruction": "Implement my_atoi that converts a string to an int, handling an optional leading sign and skipping leading whitespace.",
        "code": """int my_atoi(const char *s) {
    while (*s == ' ' || *s == '\\t') {
        s++;
    }
    int sign = 1;
    if (*s == '-') {
        sign = -1;
        s++;
    } else if (*s == '+') {
        s++;
    }
    int n = 0;
    while (*s >= '0' && *s <= '9') {
        n = n * 10 + (*s - '0');
        s++;
    }
    return sign * n;
}""",
    },
    {
        "cat": "string",
        "instruction": "Define count_words that returns the number of whitespace-separated words in a string.",
        "code": """int count_words(const char *s) {
    int n = 0;
    bool in_word = false;
    for (const char *p = s; ; p++) {
        if (*p == ' ' || *p == '\\t' || *p == '\\n' || *p == '\\0') {
            if (in_word) {
                n++;
                in_word = false;
            }
            if (*p == '\\0') {
                break;
            }
        } else {
            in_word = true;
        }
    }
    return n;
}""",
    },

    # ---------- arrays (more) ----------
    {
        "cat": "array",
        "instruction": "Write second_largest that returns the second largest distinct value in an int array (0 if there are fewer than two elements).",
        "code": """int second_largest(const int *a, int n) {
    if (n < 2) {
        return 0;
    }
    int first = INT32_MIN;
    int second = INT32_MIN;
    for (int i = 0; i < n; i++) {
        if (a[i] > first) {
            second = first;
            first = a[i];
        } else if (a[i] > second && a[i] < first) {
            second = a[i];
        }
    }
    return (second == INT32_MIN) ? 0 : second;
}""",
    },
    {
        "cat": "array",
        "instruction": "Implement merge_sorted_arrays that merges two sorted int arrays a and b into out, returning the total number of elements written.",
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
    },
    {
        "cat": "array",
        "instruction": "Create remove_duplicates_sorted that removes duplicates from a sorted int array in place and returns the new length.",
        "code": """int remove_duplicates_sorted(int *a, int n) {
    if (n == 0) {
        return 0;
    }
    int w = 1;
    for (int r = 1; r < n; r++) {
        if (a[r] != a[w - 1]) {
            a[w++] = a[r];
        }
    }
    return w;
}""",
    },
    {
        "cat": "array",
        "instruction": "Define dot_product that computes the dot product of two int arrays of length n, returning it as a long.",
        "code": """long dot_product(const int *a, const int *b, int n) {
    long s = 0;
    for (int i = 0; i < n; i++) {
        s += (long)a[i] * b[i];
    }
    return s;
}""",
    },
    {
        "cat": "array",
        "instruction": "Write prefix_sum that fills out with the running prefix sums of the int array a.",
        "code": """void prefix_sum(const int *a, int n, long *out) {
    long s = 0;
    for (int i = 0; i < n; i++) {
        s += a[i];
        out[i] = s;
    }
}""",
    },
    {
        "cat": "array",
        "instruction": "Implement selection_sort that sorts an int array in place by repeatedly selecting the minimum.",
        "code": """void selection_sort(int *a, int n) {
    for (int i = 0; i < n - 1; i++) {
        int mi = i;
        for (int j = i + 1; j < n; j++) {
            if (a[j] < a[mi]) {
                mi = j;
            }
        }
        int t = a[i];
        a[i] = a[mi];
        a[mi] = t;
    }
}""",
    },
    {
        "cat": "array",
        "instruction": "Give me max_subarray implementing Kadane's algorithm to find the largest sum of any contiguous subarray.",
        "code": """int max_subarray(const int *a, int n) {
    if (n <= 0) {
        return 0;
    }
    int best = a[0];
    int cur = a[0];
    for (int i = 1; i < n; i++) {
        cur = (a[i] > cur + a[i]) ? a[i] : cur + a[i];
        if (cur > best) {
            best = cur;
        }
    }
    return best;
}""",
    },
    {
        "cat": "array",
        "instruction": "Write rotate_right that rotates an int array right by k positions using reversals.",
        "code": """static void rr_rev(int *a, int n) {
    for (int i = 0, j = n - 1; i < j; i++, j--) {
        int t = a[i];
        a[i] = a[j];
        a[j] = t;
    }
}

void rotate_right(int *a, int n, int k) {
    if (n <= 1) {
        return;
    }
    k = ((k % n) + n) % n;
    rr_rev(a, n);
    rr_rev(a, k);
    rr_rev(a + k, n - k);
}""",
    },
    {
        "cat": "array",
        "instruction": "Define bsearch_rec, the recursive version of binary search, returning the index of target in a sorted array or -1.",
        "code": """int bsearch_rec(const int *a, int lo, int hi, int target) {
    if (lo > hi) {
        return -1;
    }
    int mid = lo + (hi - lo) / 2;
    if (a[mid] == target) {
        return mid;
    }
    if (a[mid] < target) {
        return bsearch_rec(a, mid + 1, hi, target);
    }
    return bsearch_rec(a, lo, mid - 1, target);
}""",
    },
    {
        "cat": "array",
        "instruction": "Implement two_sum that finds two indices in an int array whose values add up to target and writes them into out (sets both to -1 if none exist).",
        "code": """void two_sum(const int *a, int n, int target, int *out) {
    out[0] = -1;
    out[1] = -1;
    for (int i = 0; i < n; i++) {
        for (int j = i + 1; j < n; j++) {
            if (a[i] + a[j] == target) {
                out[0] = i;
                out[1] = j;
                return;
            }
        }
    }
}""",
    },
    {
        "cat": "array",
        "instruction": "Write array_avg that returns the average of an int array as a double (0.0 if empty).",
        "code": """double array_avg(const int *a, int n) {
    if (n <= 0) {
        return 0.0;
    }
    long s = 0;
    for (int i = 0; i < n; i++) {
        s += a[i];
    }
    return (double)s / n;
}""",
    },

    # ---------- trees (more) ----------
    {
        "cat": "tree",
        "instruction": "Create tree_sum that returns the sum of all values in a binary tree as a long.",
        "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

long tree_sum(const struct TNode *root) {
    if (root == NULL) {
        return 0;
    }
    return root->val + tree_sum(root->left) + tree_sum(root->right);
}""",
    },
    {
        "cat": "tree",
        "instruction": "Implement tree_min that returns the smallest value stored in a binary tree.",
        "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

int tree_min(const struct TNode *root) {
    if (root == NULL) {
        return 0;
    }
    int m = root->val;
    if (root->left != NULL) {
        int l = tree_min(root->left);
        if (l < m) {
            m = l;
        }
    }
    if (root->right != NULL) {
        int r = tree_min(root->right);
        if (r < m) {
            m = r;
        }
    }
    return m;
}""",
    },
    {
        "cat": "tree",
        "instruction": "Write mirror_tree that inverts a binary tree (swaps every node's left and right subtrees) and returns the root.",
        "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

struct TNode *mirror_tree(struct TNode *root) {
    if (root == NULL) {
        return NULL;
    }
    struct TNode *l = mirror_tree(root->left);
    struct TNode *r = mirror_tree(root->right);
    root->left = r;
    root->right = l;
    return root;
}""",
    },
    {
        "cat": "tree",
        "instruction": "Define count_leaves that returns how many leaf nodes a binary tree has.",
        "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

int count_leaves(const struct TNode *root) {
    if (root == NULL) {
        return 0;
    }
    if (root->left == NULL && root->right == NULL) {
        return 1;
    }
    return count_leaves(root->left) + count_leaves(root->right);
}""",
    },
    {
        "cat": "tree",
        "instruction": "Give me inorder_to_array that fills out with the inorder traversal of a binary tree and returns how many values were written.",
        "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

static void inorder_fill(const struct TNode *root, int *out, int *idx) {
    if (root == NULL) {
        return;
    }
    inorder_fill(root->left, out, idx);
    out[(*idx)++] = root->val;
    inorder_fill(root->right, out, idx);
}

int inorder_to_array(const struct TNode *root, int *out) {
    int idx = 0;
    inorder_fill(root, out, &idx);
    return idx;
}""",
    },

    # ---------- bit manipulation ----------
    {
        "cat": "bit",
        "instruction": "Write popcount that returns the number of set bits (population count) in an unsigned integer.",
        "code": """int popcount(unsigned int x) {
    int c = 0;
    while (x != 0) {
        x &= x - 1;
        c++;
    }
    return c;
}""",
    },
    {
        "cat": "bit",
        "instruction": "Implement is_power_of_two that returns true if x is a power of two (and not zero).",
        "code": """bool is_power_of_two(unsigned int x) {
    return x != 0 && (x & (x - 1)) == 0;
}""",
    },
    {
        "cat": "bit",
        "instruction": "Create reverse_bits that reverses the order of the 32 bits of an unsigned integer.",
        "code": """unsigned int reverse_bits(unsigned int x) {
    unsigned int r = 0;
    for (int i = 0; i < 32; i++) {
        r = (r << 1) | ((x >> i) & 1u);
    }
    return r;
}""",
    },
    {
        "cat": "bit",
        "instruction": "Define toggle_bit that flips the bit at position pos of x and returns the result.",
        "code": """unsigned int toggle_bit(unsigned int x, int pos) {
    return x ^ (1u << pos);
}""",
    },
    {
        "cat": "bit",
        "instruction": "Write count_trailing_zeros that returns the number of trailing zero bits of a nonzero unsigned integer, or -1 if x is zero.",
        "code": """int count_trailing_zeros(unsigned int x) {
    if (x == 0) {
        return -1;
    }
    int c = 0;
    while ((x & 1u) == 0) {
        x >>= 1;
        c++;
    }
    return c;
}""",
    },

    # ---------- math (more) ----------
    {
        "cat": "math",
        "instruction": "Implement lcm that returns the least common multiple of two integers (0 if either is 0).",
        "code": """int lcm(int a, int b) {
    if (a == 0 || b == 0) {
        return 0;
    }
    int x = a;
    int y = b;
    while (y != 0) {
        int t = x % y;
        x = y;
        y = t;
    }
    int g = (x < 0) ? -x : x;
    return (a / g) * b;
}""",
    },
    {
        "cat": "math",
        "instruction": "Write is_perfect_square that returns true if n is a perfect square.",
        "code": """bool is_perfect_square(int n) {
    if (n < 0) {
        return false;
    }
    long r = 0;
    while (r * r < n) {
        r++;
    }
    return r * r == n;
}""",
    },
    {
        "cat": "math",
        "instruction": "Define int_pow that raises an integer base to a non-negative integer exponent using fast exponentiation.",
        "code": """int int_pow(int base, int exp) {
    int result = 1;
    while (exp > 0) {
        if (exp & 1) {
            result *= base;
        }
        base *= base;
        exp >>= 1;
    }
    return result;
}""",
    },

    # ---------- misc ----------
    {
        "cat": "misc",
        "instruction": "Create is_valid_parens that checks whether a string of parentheses, braces, and brackets is properly balanced and nested.",
        "code": """bool is_valid_parens(const char *s) {
    char stack[1024] = {0};
    int top = 0;
    for (const char *p = s; *p != '\\0'; p++) {
        char c = *p;
        if (c == '(' || c == '{' || c == '[') {
            stack[top++] = c;
        } else if (c == ')' || c == '}' || c == ']') {
            if (top == 0) {
                return false;
            }
            char o = stack[--top];
            if ((c == ')' && o != '(') ||
                (c == '}' && o != '{') ||
                (c == ']' && o != '[')) {
                return false;
            }
        }
    }
    return top == 0;
}""",
    },
]