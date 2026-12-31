# PoC dataset: structured natural language -> C function pairs.
# Each pair: instruction (what the user asks for) + code (the C implementation).
# Outputs are pure code (no prose), matching an "input -> good C only" model.
# Categories are tagged for organization; training uses instruction+code only.

PAIRS = [
    # ---------- linked lists ----------
    {
        "cat": "linked_list",
        "instruction": "Write a function called revlist that takes a pointer to the head node of a singly linked list and reverses it in place, returning the new head pointer.",
        "code": """struct Node { int val; struct Node *next; };

struct Node *revlist(struct Node *head) {
    struct Node *prev = NULL;
    struct Node *curr = head;
    while (curr != NULL) {
        struct Node *nxt = curr->next;
        curr->next = prev;
        prev = curr;
        curr = nxt;
    }
    return prev;
}""",
    },
    {
        "cat": "linked_list",
        "instruction": "Implement list_length, which counts and returns the number of nodes in a singly linked list given its head.",
        "code": """struct Node { int val; struct Node *next; };

int list_length(const struct Node *head) {
    int n = 0;
    for (const struct Node *p = head; p != NULL; p = p->next) {
        n++;
    }
    return n;
}""",
    },
    {
        "cat": "linked_list",
        "instruction": "Write push_front, which allocates a new node holding val and inserts it at the head of the list, returning the new head. Return the original head if allocation fails.",
        "code": """struct Node { int val; struct Node *next; };

struct Node *push_front(struct Node *head, int val) {
    struct Node *n = malloc(sizeof *n);
    if (n == NULL) {
        return head;
    }
    n->val = val;
    n->next = head;
    return n;
}""",
    },
    {
        "cat": "linked_list",
        "instruction": "Write append that adds a node with the given value to the tail of a singly linked list and returns the head.",
        "code": """struct Node { int val; struct Node *next; };

struct Node *append(struct Node *head, int val) {
    struct Node *n = malloc(sizeof *n);
    if (n == NULL) {
        return head;
    }
    n->val = val;
    n->next = NULL;
    if (head == NULL) {
        return n;
    }
    struct Node *p = head;
    while (p->next != NULL) {
        p = p->next;
    }
    p->next = n;
    return head;
}""",
    },
    {
        "cat": "linked_list",
        "instruction": "Write nth_from_end that returns the value of the n-th node counted from the end of a singly linked list, or -1 if n is out of range. Use the two-pointer technique.",
        "code": """struct Node { int val; struct Node *next; };

int nth_from_end(struct Node *head, int n) {
    struct Node *fast = head;
    struct Node *slow = head;
    for (int i = 0; i < n; i++) {
        if (fast == NULL) {
            return -1;
        }
        fast = fast->next;
    }
    while (fast != NULL) {
        fast = fast->next;
        slow = slow->next;
    }
    return slow->val;
}""",
    },
    {
        "cat": "linked_list",
        "instruction": "Write delete_val that removes every node whose value equals val from a singly linked list and frees those nodes, returning the new head.",
        "code": """struct Node { int val; struct Node *next; };

struct Node *delete_val(struct Node *head, int val) {
    while (head != NULL && head->val == val) {
        struct Node *nxt = head->next;
        free(head);
        head = nxt;
    }
    struct Node *cur = head;
    while (cur != NULL && cur->next != NULL) {
        if (cur->next->val == val) {
            struct Node *nxt = cur->next->next;
            free(cur->next);
            cur->next = nxt;
        } else {
            cur = cur->next;
        }
    }
    return head;
}""",
    },
    {
        "cat": "linked_list",
        "instruction": "Write merge_sorted that takes two sorted singly linked lists and merges them into one sorted list, reusing the existing nodes.",
        "code": """struct Node { int val; struct Node *next; };

struct Node *merge_sorted(struct Node *a, struct Node *b) {
    struct Node dummy = {.val = 0, .next = NULL};
    struct Node *tail = &dummy;
    while (a != NULL && b != NULL) {
        if (a->val <= b->val) {
            tail->next = a;
            a = a->next;
        } else {
            tail->next = b;
            b = b->next;
        }
        tail = tail->next;
    }
    tail->next = (a != NULL) ? a : b;
    return dummy.next;
}""",
    },
    {
        "cat": "linked_list",
        "instruction": "Write has_cycle using Floyd's tortoise and hare algorithm to detect whether a singly linked list contains a cycle.",
        "code": """struct Node { int val; struct Node *next; };

bool has_cycle(struct Node *head) {
    struct Node *slow = head;
    struct Node *fast = head;
    while (fast != NULL && fast->next != NULL) {
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) {
            return true;
        }
    }
    return false;
}""",
    },
    {
        "cat": "linked_list",
        "instruction": "Write middle that returns a pointer to the middle node of a singly linked list; if there are two middle nodes, return the second one.",
        "code": """struct Node { int val; struct Node *next; };

struct Node *middle(struct Node *head) {
    struct Node *slow = head;
    struct Node *fast = head;
    while (fast != NULL && fast->next != NULL) {
        slow = slow->next;
        fast = fast->next->next;
    }
    return slow;
}""",
    },

    # ---------- strings ----------
    {
        "cat": "string",
        "instruction": "Write rev_str that reverses a null-terminated string in place.",
        "code": """void rev_str(char *s) {
    if (s == NULL) {
        return;
    }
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
    },
    {
        "cat": "string",
        "instruction": "Write is_palindrome that returns true if the given string reads the same forwards and backwards.",
        "code": """bool is_palindrome(const char *s) {
    if (s == NULL) {
        return false;
    }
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
    },
    {
        "cat": "string",
        "instruction": "Write count_vowels that returns how many vowel characters (a, e, i, o, u, case insensitive) appear in a string.",
        "code": """int count_vowels(const char *s) {
    int n = 0;
    for (const char *p = s; *p != '\\0'; p++) {
        char c = *p;
        if (c == 'a' || c == 'e' || c == 'i' || c == 'o' || c == 'u' ||
            c == 'A' || c == 'E' || c == 'I' || c == 'O' || c == 'U') {
            n++;
        }
    }
    return n;
}""",
    },
    {
        "cat": "string",
        "instruction": "Write concat that allocates a new string containing a followed by b, and returns it (NULL on allocation failure).",
        "code": """char *concat(const char *a, const char *b) {
    size_t la = strlen(a);
    size_t lb = strlen(b);
    char *out = malloc(la + lb + 1);
    if (out == NULL) {
        return NULL;
    }
    memcpy(out, a, la);
    memcpy(out + la, b, lb + 1);
    return out;
}""",
    },
    {
        "cat": "string",
        "instruction": "Write trim_spaces that returns a newly allocated copy of the string with leading and trailing spaces and tabs removed.",
        "code": """char *trim_spaces(const char *s) {
    while (*s == ' ' || *s == '\\t') {
        s++;
    }
    const char *end = s + strlen(s);
    while (end > s && (end[-1] == ' ' || end[-1] == '\\t')) {
        end--;
    }
    size_t len = (size_t)(end - s);
    char *out = malloc(len + 1);
    if (out == NULL) {
        return NULL;
    }
    memcpy(out, s, len);
    out[len] = '\\0';
    return out;
}""",
    },

    # ---------- arrays ----------
    {
        "cat": "array",
        "instruction": "Write bsearch_iter that performs an iterative binary search on a sorted int array and returns the index of target, or -1 if absent.",
        "code": """int bsearch_iter(const int *a, int n, int target) {
    int lo = 0;
    int hi = n - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] == target) {
            return mid;
        } else if (a[mid] < target) {
            lo = mid + 1;
        } else {
            hi = mid - 1;
        }
    }
    return -1;
}""",
    },
    {
        "cat": "array",
        "instruction": "Write insertion_sort that sorts an int array in ascending order in place.",
        "code": """void insertion_sort(int *a, int n) {
    for (int i = 1; i < n; i++) {
        int key = a[i];
        int j = i - 1;
        while (j >= 0 && a[j] > key) {
            a[j + 1] = a[j];
            j--;
        }
        a[j + 1] = key;
    }
}""",
    },
    {
        "cat": "array",
        "instruction": "Write bubble_sort that sorts an int array in place, with an early exit when a pass makes no swaps.",
        "code": """void bubble_sort(int *a, int n) {
    for (int i = 0; i < n - 1; i++) {
        bool swapped = false;
        for (int j = 0; j < n - 1 - i; j++) {
            if (a[j] > a[j + 1]) {
                int t = a[j];
                a[j] = a[j + 1];
                a[j + 1] = t;
                swapped = true;
            }
        }
        if (!swapped) {
            break;
        }
    }
}""",
    },
    {
        "cat": "array",
        "instruction": "Write array_max that returns the largest element of an int array (return 0 if the array is empty).",
        "code": """int array_max(const int *a, int n) {
    if (n <= 0) {
        return 0;
    }
    int m = a[0];
    for (int i = 1; i < n; i++) {
        if (a[i] > m) {
            m = a[i];
        }
    }
    return m;
}""",
    },
    {
        "cat": "array",
        "instruction": "Write array_min that returns the smallest element of an int array (return 0 if the array is empty).",
        "code": """int array_min(const int *a, int n) {
    if (n <= 0) {
        return 0;
    }
    int m = a[0];
    for (int i = 1; i < n; i++) {
        if (a[i] < m) {
            m = a[i];
        }
    }
    return m;
}""",
    },
    {
        "cat": "array",
        "instruction": "Write reverse_array that reverses an int array in place.",
        "code": """void reverse_array(int *a, int n) {
    for (int i = 0, j = n - 1; i < j; i++, j--) {
        int t = a[i];
        a[i] = a[j];
        a[j] = t;
    }
}""",
    },
    {
        "cat": "array",
        "instruction": "Write rotate_left that rotates an int array left by k positions using the reversal algorithm.",
        "code": """static void rev_range(int *a, int n) {
    for (int i = 0, j = n - 1; i < j; i++, j--) {
        int t = a[i];
        a[i] = a[j];
        a[j] = t;
    }
}

void rotate_left(int *a, int n, int k) {
    if (n <= 1) {
        return;
    }
    k = ((k % n) + n) % n;
    rev_range(a, k);
    rev_range(a + k, n - k);
    rev_range(a, n);
}""",
    },
    {
        "cat": "array",
        "instruction": "Write sum_array that returns the sum of all elements of an int array as a long.",
        "code": """long sum_array(const int *a, int n) {
    long s = 0;
    for (int i = 0; i < n; i++) {
        s += a[i];
    }
    return s;
}""",
    },
    {
        "cat": "array",
        "instruction": "Write linear_search that scans an int array and returns the index of target, or -1 if not found.",
        "code": """int linear_search(const int *a, int n, int target) {
    for (int i = 0; i < n; i++) {
        if (a[i] == target) {
            return i;
        }
    }
    return -1;
}""",
    },
    {
        "cat": "array",
        "instruction": "Write is_sorted that returns true if an int array is in non-decreasing order.",
        "code": """bool is_sorted(const int *a, int n) {
    for (int i = 1; i < n; i++) {
        if (a[i] < a[i - 1]) {
            return false;
        }
    }
    return true;
}""",
    },

    # ---------- trees ----------
    {
        "cat": "tree",
        "instruction": "Write bst_insert that inserts val into a binary search tree rooted at root and returns the new root.",
        "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

struct TNode *bst_insert(struct TNode *root, int val) {
    if (root == NULL) {
        struct TNode *n = malloc(sizeof *n);
        if (n == NULL) {
            return NULL;
        }
        n->val = val;
        n->left = NULL;
        n->right = NULL;
        return n;
    }
    if (val < root->val) {
        root->left = bst_insert(root->left, val);
    } else if (val > root->val) {
        root->right = bst_insert(root->right, val);
    }
    return root;
}""",
    },
    {
        "cat": "tree",
        "instruction": "Write bst_contains that returns true if val exists in a binary search tree rooted at root.",
        "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

bool bst_contains(struct TNode *root, int val) {
    while (root != NULL) {
        if (root->val == val) {
            return true;
        }
        root = (val < root->val) ? root->left : root->right;
    }
    return false;
}""",
    },
    {
        "cat": "tree",
        "instruction": "Write tree_height that returns the height of a binary tree (number of nodes on the longest root-to-leaf path; 0 for an empty tree).",
        "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

int tree_height(const struct TNode *root) {
    if (root == NULL) {
        return 0;
    }
    int l = tree_height(root->left);
    int r = tree_height(root->right);
    return 1 + (l > r ? l : r);
}""",
    },
    {
        "cat": "tree",
        "instruction": "Write count_nodes that returns the total number of nodes in a binary tree.",
        "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

int count_nodes(const struct TNode *root) {
    if (root == NULL) {
        return 0;
    }
    return 1 + count_nodes(root->left) + count_nodes(root->right);
}""",
    },

    # ---------- stack / queue ----------
    {
        "cat": "stack",
        "instruction": "Implement a fixed-capacity int stack: stack_new allocates one, stack_push adds a value (false if full), and stack_pop removes and returns the top value (0 if empty).",
        "code": """struct Stack { int *data; int size; int cap; };

struct Stack *stack_new(int cap) {
    struct Stack *s = malloc(sizeof *s);
    if (s == NULL) {
        return NULL;
    }
    s->data = malloc(sizeof(int) * (size_t)cap);
    if (s->data == NULL) {
        free(s);
        return NULL;
    }
    s->size = 0;
    s->cap = cap;
    return s;
}

bool stack_push(struct Stack *s, int v) {
    if (s->size >= s->cap) {
        return false;
    }
    s->data[s->size++] = v;
    return true;
}

int stack_pop(struct Stack *s) {
    if (s->size <= 0) {
        return 0;
    }
    return s->data[--s->size];
}""",
    },

    # ---------- math / utilities ----------
    {
        "cat": "math",
        "instruction": "Write gcd that returns the greatest common divisor of two integers using the Euclidean algorithm.",
        "code": """int gcd(int a, int b) {
    while (b != 0) {
        int t = a % b;
        a = b;
        b = t;
    }
    return a < 0 ? -a : a;
}""",
    },
    {
        "cat": "math",
        "instruction": "Write factorial that returns n! computed iteratively as an unsigned long long.",
        "code": """unsigned long long factorial(int n) {
    unsigned long long r = 1;
    for (int i = 2; i <= n; i++) {
        r *= (unsigned long long)i;
    }
    return r;
}""",
    },
    {
        "cat": "math",
        "instruction": "Write fib that returns the n-th Fibonacci number (fib(0)=0, fib(1)=1) computed iteratively.",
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
    },
    {
        "cat": "math",
        "instruction": "Write is_prime that returns true if n is a prime number.",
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
    },
    {
        "cat": "math",
        "instruction": "Write ipow that computes base raised to a non-negative integer exponent using fast (binary) exponentiation.",
        "code": """double ipow(double base, int exp) {
    double result = 1.0;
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
    {
        "cat": "math",
        "instruction": "Write max3 that returns the largest of three integers.",
        "code": """int max3(int a, int b, int c) {
    int m = a;
    if (b > m) {
        m = b;
    }
    if (c > m) {
        m = c;
    }
    return m;
}""",
    },
    {
        "cat": "math",
        "instruction": "Write digit_sum that returns the sum of the decimal digits of a non-negative integer.",
        "code": """int digit_sum(int n) {
    int s = 0;
    while (n > 0) {
        s += n % 10;
        n /= 10;
    }
    return s;
}""",
    },
    {
        "cat": "math",
        "instruction": "Write clamp that restricts a value to lie within the inclusive range [lo, hi].",
        "code": """int clamp(int v, int lo, int hi) {
    if (v < lo) {
        return lo;
    }
    if (v > hi) {
        return hi;
    }
    return v;
}""",
    },

    # ---------- memory / misc ----------
    {
        "cat": "memory",
        "instruction": "Write my_strdup that returns a freshly allocated copy of a string, or NULL if s is NULL or allocation fails.",
        "code": """char *my_strdup(const char *s) {
    if (s == NULL) {
        return NULL;
    }
    size_t len = strlen(s) + 1;
    char *dup = malloc(len);
    if (dup == NULL) {
        return NULL;
    }
    memcpy(dup, s, len);
    return dup;
}""",
    },
    {
        "cat": "misc",
        "instruction": "Write swap that exchanges the values pointed to by two int pointers.",
        "code": """void swap(int *a, int *b) {
    int t = *a;
    *a = *b;
    *b = t;
}""",
    },
]