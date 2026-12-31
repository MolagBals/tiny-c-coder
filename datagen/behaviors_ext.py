# Extended behavior set: linked lists, trees, stacks/queues.
# Each behavior: cat, fn, sig, desc, code (reference impl), test (main harness).
# struct Node / struct TNode are defined in the code; tests rely on them.

BEHAVIORS = [
    # ---------------- linked lists ----------------
    {"cat": "linked_list", "fn": "list_length", "sig": "int list_length(const struct Node *head)",
     "desc": "returns the number of nodes in a singly linked list",
     "code": """struct Node { int val; struct Node *next; };

int list_length(const struct Node *head) {
    int n = 0;
    for (const struct Node *p = head; p != NULL; p = p->next) {
        n++;
    }
    return n;
}""",
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    if (list_length(NULL) != 0) return 1;
    struct Node *h = mk(1); h->next = mk(2); h->next->next = mk(3);
    if (list_length(h) != 3) return 1;
    if (list_length(mk(9)) != 1) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "list_search", "sig": "struct Node *list_search(struct Node *head, int val)",
     "desc": "returns a pointer to the first node whose value equals val, or NULL",
     "code": """struct Node { int val; struct Node *next; };

struct Node *list_search(struct Node *head, int val) {
    for (struct Node *p = head; p != NULL; p = p->next) {
        if (p->val == val) {
            return p;
        }
    }
    return NULL;
}""",
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *h = mk(1); h->next = mk(5); h->next->next = mk(3);
    struct Node *f = list_search(h, 5);
    if (f == NULL || f->val != 5) return 1;
    if (list_search(h, 99) != NULL) return 1;
    if (list_search(NULL, 1) != NULL) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "push_front", "sig": "struct Node *push_front(struct Node *head, int val)",
     "desc": "allocates a node holding val and inserts it at the head, returning the new head (original head if allocation fails)",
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
     "test": """int main(void) {
    struct Node *h = NULL;
    h = push_front(h, 2);
    h = push_front(h, 1);
    if (h->val != 1) return 1;
    if (h->next == NULL || h->next->val != 2) return 1;
    if (h->next->next != NULL) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "append", "sig": "struct Node *append(struct Node *head, int val)",
     "desc": "adds a node with the given value to the tail of the list and returns the head",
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
     "test": """int main(void) {
    struct Node *h = NULL;
    h = append(h, 1);
    h = append(h, 2);
    h = append(h, 3);
    if (h->val != 1) return 1;
    if (h->next->val != 2) return 1;
    if (h->next->next->val != 3) return 1;
    if (h->next->next->next != NULL) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "insert_sorted", "sig": "struct Node *insert_sorted(struct Node *head, int val)",
     "desc": "inserts val into an already-sorted singly linked list keeping it sorted, returning the head",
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
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *h = mk(1); h->next = mk(3);
    h = insert_sorted(h, 2);
    if (h->val != 1 || h->next->val != 2 || h->next->next->val != 3) return 1;
    h = insert_sorted(h, 0);
    if (h->val != 0) return 1;
    h = insert_sorted(h, 4);
    struct Node *p = h; int prev = -1; bool ok = true;
    while (p) { if (p->val < prev) ok = false; prev = p->val; p = p->next; }
    if (!ok) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "reverse_list", "sig": "struct Node *reverse_list(struct Node *head)",
     "desc": "reverses a singly linked list in place and returns the new head",
     "code": """struct Node { int val; struct Node *next; };

struct Node *reverse_list(struct Node *head) {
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
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *h = mk(1); h->next = mk(2); h->next->next = mk(3);
    struct Node *r = reverse_list(h);
    if (r->val != 3 || r->next->val != 2 || r->next->next->val != 1) return 1;
    if (r->next->next->next != NULL) return 1;
    if (reverse_list(NULL) != NULL) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "free_list", "sig": "void free_list(struct Node *head)",
     "desc": "walks the list and frees every node",
     "code": """struct Node { int val; struct Node *next; };

void free_list(struct Node *head) {
    while (head != NULL) {
        struct Node *nxt = head->next;
        free(head);
        head = nxt;
    }
}""",
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *h = mk(1); h->next = mk(2); h->next->next = mk(3);
    free_list(h);
    free_list(NULL);
    return 0;
}"""},
    {"cat": "linked_list", "fn": "list_middle", "sig": "struct Node *list_middle(struct Node *head)",
     "desc": "returns a pointer to the middle node; with two middles, returns the second",
     "code": """struct Node { int val; struct Node *next; };

struct Node *list_middle(struct Node *head) {
    struct Node *slow = head;
    struct Node *fast = head;
    while (fast != NULL && fast->next != NULL) {
        slow = slow->next;
        fast = fast->next->next;
    }
    return slow;
}""",
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *h = mk(1); h->next = mk(2); h->next->next = mk(3); h->next->next->next = mk(4); h->next->next->next->next = mk(5);
    struct Node *m = list_middle(h);
    if (m == NULL || m->val != 3) return 1;
    struct Node *h2 = mk(1); h2->next = mk(2); h2->next->next = mk(3); h2->next->next->next = mk(4);
    struct Node *m2 = list_middle(h2);
    if (m2 == NULL || m2->val != 3) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "nth_from_end", "sig": "int nth_from_end(struct Node *head, int n)",
     "desc": "returns the value of the node n positions from the end, where n=0 is the last node, or -1 if out of range (two-pointer technique)",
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
    while (fast->next != NULL) {
        fast = fast->next;
        slow = slow->next;
    }
    return slow->val;
}""",
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *h = mk(1); h->next = mk(2); h->next->next = mk(3); h->next->next->next = mk(4); h->next->next->next->next = mk(5);
    if (nth_from_end(h, 0) != 5) return 1;
    if (nth_from_end(h, 1) != 4) return 1;
    if (nth_from_end(h, 4) != 1) return 1;
    if (nth_from_end(h, 9) != -1) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "merge_sorted_lists", "sig": "struct Node *merge_sorted_lists(struct Node *a, struct Node *b)",
     "desc": "merges two sorted singly linked lists into one sorted list, reusing the existing nodes",
     "code": """struct Node { int val; struct Node *next; };

struct Node *merge_sorted_lists(struct Node *a, struct Node *b) {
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
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *a = mk(1); a->next = mk(4); a->next->next = mk(7);
    struct Node *b = mk(2); b->next = mk(3); b->next->next = mk(5);
    struct Node *m = merge_sorted_lists(a, b);
    int expect[] = {1, 2, 3, 4, 5, 7};
    struct Node *p = m;
    for (int i = 0; i < 6; i++) {
        if (p == NULL || p->val != expect[i]) return 1;
        p = p->next;
    }
    if (p != NULL) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "delete_value", "sig": "struct Node *delete_value(struct Node *head, int val)",
     "desc": "removes every node whose value equals val and frees those nodes, returning the new head",
     "code": """struct Node { int val; struct Node *next; };

struct Node *delete_value(struct Node *head, int val) {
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
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *h = mk(1); h->next = mk(2); h->next->next = mk(2); h->next->next->next = mk(3);
    h = delete_value(h, 2);
    if (h->val != 1 || h->next->val != 3 || h->next->next != NULL) return 1;
    struct Node *h2 = mk(5); h2->next = mk(5);
    h2 = delete_value(h2, 5);
    if (h2 != NULL) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "has_cycle", "sig": "bool has_cycle(struct Node *head)",
     "desc": "detects whether a singly linked list contains a cycle (Floyd's tortoise and hare)",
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
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *a = mk(1); a->next = mk(2); a->next->next = mk(3);
    if (has_cycle(a)) return 1;
    struct Node *b = mk(1); b->next = mk(2); b->next->next = b;
    if (!has_cycle(b)) return 1;
    if (has_cycle(NULL)) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "count_occurrences", "sig": "int count_occurrences(struct Node *head, int val)",
     "desc": "counts how many nodes in the list hold the given value",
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
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *h = mk(1); h->next = mk(2); h->next->next = mk(1); h->next->next->next = mk(1);
    if (count_occurrences(h, 1) != 3) return 1;
    if (count_occurrences(h, 2) != 1) return 1;
    if (count_occurrences(h, 9) != 0) return 1;
    return 0;
}"""},
    {"cat": "linked_list", "fn": "list_is_sorted", "sig": "bool list_is_sorted(struct Node *head)",
     "desc": "returns true if the singly linked list is in non-decreasing order",
     "code": """struct Node { int val; struct Node *next; };

bool list_is_sorted(struct Node *head) {
    for (struct Node *p = head; p != NULL && p->next != NULL; p = p->next) {
        if (p->val > p->next->val) {
            return false;
        }
    }
    return true;
}""",
     "test": """static struct Node *mk(int v) { struct Node *n = malloc(sizeof(struct Node)); n->val = v; n->next = NULL; return n; }
int main(void) {
    struct Node *a = mk(1); a->next = mk(2); a->next->next = mk(2);
    if (!list_is_sorted(a)) return 1;
    struct Node *b = mk(2); b->next = mk(1);
    if (list_is_sorted(b)) return 1;
    if (!list_is_sorted(NULL)) return 1;
    if (!list_is_sorted(mk(5))) return 1;
    return 0;
}"""},

    # ---------------- trees ----------------
    {"cat": "tree", "fn": "bst_insert", "sig": "struct TNode *bst_insert(struct TNode *root, int val)",
     "desc": "inserts val into a binary search tree rooted at root and returns the new root",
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
     "test": """int main(void) {
    struct TNode *root = NULL;
    root = bst_insert(root, 5);
    root = bst_insert(root, 3);
    root = bst_insert(root, 8);
    root = bst_insert(root, 4);
    if (root->val != 5 || root->left->val != 3 || root->right->val != 8) return 1;
    if (root->left->right == NULL || root->left->right->val != 4) return 1;
    return 0;
}"""},
    {"cat": "tree", "fn": "bst_contains", "sig": "bool bst_contains(struct TNode *root, int val)",
     "desc": "returns true if val exists in the binary search tree rooted at root",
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
     "test": """static struct TNode *mk(int v) { struct TNode *n = malloc(sizeof(struct TNode)); n->val = v; n->left = n->right = NULL; return n; }
int main(void) {
    struct TNode *r = mk(5); r->left = mk(3); r->right = mk(8); r->left->right = mk(4);
    if (!bst_contains(r, 5)) return 1;
    if (!bst_contains(r, 4)) return 1;
    if (bst_contains(r, 99)) return 1;
    if (bst_contains(NULL, 1)) return 1;
    return 0;
}"""},
    {"cat": "tree", "fn": "tree_height", "sig": "int tree_height(const struct TNode *root)",
     "desc": "returns the height of the binary tree (nodes on the longest root-to-leaf path; 0 if empty)",
     "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

int tree_height(const struct TNode *root) {
    if (root == NULL) {
        return 0;
    }
    int l = tree_height(root->left);
    int r = tree_height(root->right);
    return 1 + (l > r ? l : r);
}""",
     "test": """static struct TNode *mk(int v) { struct TNode *n = malloc(sizeof(struct TNode)); n->val = v; n->left = n->right = NULL; return n; }
int main(void) {
    if (tree_height(NULL) != 0) return 1;
    struct TNode *r = mk(1); r->left = mk(2); r->left->left = mk(3);
    if (tree_height(r) != 3) return 1;
    if (tree_height(mk(9)) != 1) return 1;
    return 0;
}"""},
    {"cat": "tree", "fn": "count_nodes", "sig": "int count_nodes(const struct TNode *root)",
     "desc": "returns the total number of nodes in the binary tree",
     "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

int count_nodes(const struct TNode *root) {
    if (root == NULL) {
        return 0;
    }
    return 1 + count_nodes(root->left) + count_nodes(root->right);
}""",
     "test": """static struct TNode *mk(int v) { struct TNode *n = malloc(sizeof(struct TNode)); n->val = v; n->left = n->right = NULL; return n; }
int main(void) {
    if (count_nodes(NULL) != 0) return 1;
    struct TNode *r = mk(1); r->left = mk(2); r->right = mk(3); r->left->left = mk(4);
    if (count_nodes(r) != 4) return 1;
    return 0;
}"""},
    {"cat": "tree", "fn": "tree_sum", "sig": "long tree_sum(const struct TNode *root)",
     "desc": "returns the sum of all node values in the binary tree as a long",
     "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

long tree_sum(const struct TNode *root) {
    if (root == NULL) {
        return 0;
    }
    return root->val + tree_sum(root->left) + tree_sum(root->right);
}""",
     "test": """static struct TNode *mk(int v) { struct TNode *n = malloc(sizeof(struct TNode)); n->val = v; n->left = n->right = NULL; return n; }
int main(void) {
    if (tree_sum(NULL) != 0) return 1;
    struct TNode *r = mk(1); r->left = mk(2); r->right = mk(3);
    if (tree_sum(r) != 6) return 1;
    struct TNode *s = mk(-5); s->left = mk(5);
    if (tree_sum(s) != 0) return 1;
    return 0;
}"""},
    {"cat": "tree", "fn": "tree_min", "sig": "int tree_min(const struct TNode *root)",
     "desc": "returns the smallest value stored in the binary tree",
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
     "test": """static struct TNode *mk(int v) { struct TNode *n = malloc(sizeof(struct TNode)); n->val = v; n->left = n->right = NULL; return n; }
int main(void) {
    struct TNode *r = mk(5); r->left = mk(2); r->right = mk(8); r->left->left = mk(-1);
    if (tree_min(r) != -1) return 1;
    struct TNode *s = mk(7); s->left = mk(3); s->right = mk(9);
    if (tree_min(s) != 3) return 1;
    return 0;
}"""},
    {"cat": "tree", "fn": "mirror_tree", "sig": "struct TNode *mirror_tree(struct TNode *root)",
     "desc": "inverts the binary tree by swapping every node's left and right subtrees, returning the root",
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
     "test": """static struct TNode *mk(int v) { struct TNode *n = malloc(sizeof(struct TNode)); n->val = v; n->left = n->right = NULL; return n; }
int main(void) {
    struct TNode *r = mk(1); r->left = mk(2); r->right = mk(3);
    mirror_tree(r);
    if (r->left->val != 3 || r->right->val != 2) return 1;
    if (mirror_tree(NULL) != NULL) return 1;
    return 0;
}"""},
    {"cat": "tree", "fn": "count_leaves", "sig": "int count_leaves(const struct TNode *root)",
     "desc": "returns how many leaf nodes the binary tree has",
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
     "test": """static struct TNode *mk(int v) { struct TNode *n = malloc(sizeof(struct TNode)); n->val = v; n->left = n->right = NULL; return n; }
int main(void) {
    if (count_leaves(NULL) != 0) return 1;
    if (count_leaves(mk(1)) != 1) return 1;
    struct TNode *r = mk(1); r->left = mk(2); r->right = mk(3); r->left->left = mk(4);
    if (count_leaves(r) != 2) return 1;
    return 0;
}"""},

    # ---------------- stack / queue ----------------
    {"cat": "stack", "fn": "int_stack", "sig": "struct Stack *stack_new(int cap); bool stack_push(struct Stack *s, int v); int stack_pop(struct Stack *s)",
     "desc": "implements a fixed-capacity int stack: stack_new allocates one, stack_push adds a value (false if full), stack_pop removes and returns the top (0 if empty)",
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
     "test": """int main(void) {
    struct Stack *s = stack_new(3);
    if (!stack_push(s, 1) || !stack_push(s, 2) || !stack_push(s, 3)) return 1;
    if (stack_push(s, 4)) return 1;
    if (stack_pop(s) != 3) return 1;
    if (stack_pop(s) != 2) return 1;
    if (stack_pop(s) != 1) return 1;
    if (stack_pop(s) != 0) return 1;
    return 0;
}"""},
]