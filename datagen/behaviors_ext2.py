# Behavior pool extension 2: sorting, binary search, more string/math/bit/list/tree/queue.
# None of these function names collide with the fixed held-out eval benchmark.
# Each behavior: cat, fn, sig, desc, code (reference impl), test (main harness).

BEHAVIORS = [
    # ---------------- sorting ----------------
    {"cat": "array", "fn": "bubble_sort", "sig": "void bubble_sort(int *a, int n)",
     "desc": "sorts the int array in ascending order in place, exiting early when a pass makes no swaps",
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
     "test": """int main(void) {
    int a[] = {5, 2, 4, 1, 3};
    bubble_sort(a, 5);
    for (int i = 0; i < 5; i++) if (a[i] != i + 1) return 1;
    int b[] = {3, 3, 1};
    bubble_sort(b, 3);
    if (b[0] != 1 || b[1] != 3 || b[2] != 3) return 1;
    int c[] = {9};
    bubble_sort(c, 1);
    if (c[0] != 9) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "selection_sort", "sig": "void selection_sort(int *a, int n)",
     "desc": "sorts the int array in place by repeatedly selecting the minimum",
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
     "test": """int main(void) {
    int a[] = {5, 2, 4, 1, 3};
    selection_sort(a, 5);
    for (int i = 0; i < 5; i++) if (a[i] != i + 1) return 1;
    int b[] = {2, 2, 1};
    selection_sort(b, 3);
    if (b[0] != 1 || b[1] != 2 || b[2] != 2) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "insertion_sort", "sig": "void insertion_sort(int *a, int n)",
     "desc": "sorts the int array in place using the insertion-sort algorithm",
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
     "test": """int main(void) {
    int a[] = {5, 2, 4, 1, 3};
    insertion_sort(a, 5);
    for (int i = 0; i < 5; i++) if (a[i] != i + 1) return 1;
    int b[] = {1};
    insertion_sort(b, 1);
    if (b[0] != 1) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "quicksort", "sig": "void quicksort(int *a, int lo, int hi)",
     "desc": "sorts a[lo..hi] in place using recursive quicksort (Lomuto partition)",
     "code": """static void qs_swap(int *a, int *b) {
    int t = *a;
    *a = *b;
    *b = t;
}

static int qs_partition(int *a, int lo, int hi) {
    int pivot = a[hi];
    int i = lo - 1;
    for (int j = lo; j < hi; j++) {
        if (a[j] <= pivot) {
            i++;
            qs_swap(&a[i], &a[j]);
        }
    }
    qs_swap(&a[i + 1], &a[hi]);
    return i + 1;
}

void quicksort(int *a, int lo, int hi) {
    if (lo < hi) {
        int p = qs_partition(a, lo, hi);
        quicksort(a, lo, p - 1);
        quicksort(a, p + 1, hi);
    }
}""",
     "test": """int main(void) {
    int a[] = {5, 2, 4, 1, 3};
    quicksort(a, 0, 4);
    for (int i = 0; i < 5; i++) if (a[i] != i + 1) return 1;
    int b[] = {9, 7, 5};
    quicksort(b, 0, 2);
    if (b[0] != 5 || b[1] != 7 || b[2] != 9) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "bsearch_iter", "sig": "int bsearch_iter(const int *a, int n, int target)",
     "desc": "performs an iterative binary search on a sorted array, returning the index of target or -1",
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
     "test": """int main(void) {
    int a[] = {1, 3, 5, 7, 9};
    if (bsearch_iter(a, 5, 7) != 3) return 1;
    if (bsearch_iter(a, 5, 1) != 0) return 1;
    if (bsearch_iter(a, 5, 9) != 4) return 1;
    if (bsearch_iter(a, 5, 4) != -1) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "bsearch_rec", "sig": "int bsearch_rec(const int *a, int lo, int hi, int target)",
     "desc": "performs a recursive binary search on a[lo..hi], returning the index of target or -1",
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
     "test": """int main(void) {
    int a[] = {1, 3, 5, 7, 9};
    if (bsearch_rec(a, 0, 4, 7) != 3) return 1;
    if (bsearch_rec(a, 0, 4, 1) != 0) return 1;
    if (bsearch_rec(a, 0, 4, 9) != 4) return 1;
    if (bsearch_rec(a, 0, 4, 4) != -1) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "remove_duplicates_sorted", "sig": "int remove_duplicates_sorted(int *a, int n)",
     "desc": "removes duplicates from a sorted int array in place and returns the new length",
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
     "test": """int main(void) {
    int a[] = {1, 1, 2, 2, 2, 3};
    int n = remove_duplicates_sorted(a, 6);
    if (n != 3) return 1;
    if (a[0] != 1 || a[1] != 2 || a[2] != 3) return 1;
    int b[] = {5};
    if (remove_duplicates_sorted(b, 1) != 1) return 1;
    int c[1] = {0};
    if (remove_duplicates_sorted(c, 0) != 0) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "move_zeros", "sig": "void move_zeros(int *a, int n)",
     "desc": "moves all zeros in the array to the end while preserving the relative order of the non-zero elements, in place",
     "code": """void move_zeros(int *a, int n) {
    int w = 0;
    for (int r = 0; r < n; r++) {
        if (a[r] != 0) {
            int t = a[w];
            a[w] = a[r];
            a[r] = t;
            w++;
        }
    }
}""",
     "test": """int main(void) {
    int a[] = {0, 1, 0, 3, 12};
    move_zeros(a, 5);
    int expect[] = {1, 3, 12, 0, 0};
    for (int i = 0; i < 5; i++) if (a[i] != expect[i]) return 1;
    int b[] = {0, 0, 0};
    move_zeros(b, 3);
    for (int i = 0; i < 3; i++) if (b[i] != 0) return 1;
    return 0;
}"""},

    # ---------------- strings ----------------
    {"cat": "string", "fn": "my_strcpy", "sig": "char *my_strcpy(char *dst, const char *src)",
     "desc": "copies the null-terminated string src into dst and returns dst",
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
     "test": """int main(void) {
    char dst[32];
    my_strcpy(dst, "hello");
    if (strcmp(dst, "hello") != 0) return 1;
    char d2[32];
    my_strcpy(d2, "");
    if (d2[0] != '\\0') return 1;
    char d3[32];
    my_strcpy(d3, "a b c");
    if (strcmp(d3, "a b c") != 0) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "str_concat", "sig": "char *str_concat(const char *a, const char *b)",
     "desc": "allocates a new string containing a followed by b and returns it (NULL on allocation failure)",
     "code": """char *str_concat(const char *a, const char *b) {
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
     "test": """int main(void) {
    char *r = str_concat("foo", "bar");
    if (strcmp(r, "foobar") != 0) return 1;
    free(r);
    r = str_concat("", "x");
    if (strcmp(r, "x") != 0) return 1;
    free(r);
    r = str_concat("a", "");
    if (strcmp(r, "a") != 0) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "trim_spaces", "sig": "char *trim_spaces(const char *s)",
     "desc": "returns a newly allocated copy of the string with leading and trailing spaces and tabs removed",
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
     "test": """int main(void) {
    char *r = trim_spaces("  hi  ");
    if (strcmp(r, "hi") != 0) return 1;
    free(r);
    r = trim_spaces("a");
    if (strcmp(r, "a") != 0) return 1;
    free(r);
    r = trim_spaces("   ");
    if (strcmp(r, "") != 0) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "capitalize_first", "sig": "void capitalize_first(char *s)",
     "desc": "uppercases only the very first character of the string in place, if it is a lowercase letter, leaving every other character untouched",
     "code": """void capitalize_first(char *s) {
    if (s == NULL || s[0] == '\\0') {
        return;
    }
    if (s[0] >= 'a' && s[0] <= 'z') {
        s[0] = s[0] - ('a' - 'A');
    }
}""",
     "test": """int main(void) {
    char a[] = "hello";
    capitalize_first(a);
    if (strcmp(a, "Hello") != 0) return 1;
    char b[] = "Hello";
    capitalize_first(b);
    if (strcmp(b, "Hello") != 0) return 1;
    char c[] = "1abc";
    capitalize_first(c);
    if (strcmp(c, "1abc") != 0) return 1;
    char d[] = "";
    capitalize_first(d);
    if (d[0] != '\\0') return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "to_upper", "sig": "void to_upper(char *s)",
     "desc": "converts every lowercase letter in the string to uppercase in place",
     "code": """void to_upper(char *s) {
    for (char *p = s; *p != '\\0'; p++) {
        if (*p >= 'a' && *p <= 'z') {
            *p = *p - ('a' - 'A');
        }
    }
}""",
     "test": """int main(void) {
    char a[] = "hello world";
    to_upper(a);
    if (strcmp(a, "HELLO WORLD") != 0) return 1;
    char b[] = "a1b2";
    to_upper(b);
    if (strcmp(b, "A1B2") != 0) return 1;
    char c[] = "ABC";
    to_upper(c);
    if (strcmp(c, "ABC") != 0) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "to_lower", "sig": "void to_lower(char *s)",
     "desc": "converts every uppercase letter in the string to lowercase in place",
     "code": """void to_lower(char *s) {
    for (char *p = s; *p != '\\0'; p++) {
        if (*p >= 'A' && *p <= 'Z') {
            *p = *p + ('a' - 'A');
        }
    }
}""",
     "test": """int main(void) {
    char a[] = "Hello WORLD";
    to_lower(a);
    if (strcmp(a, "hello world") != 0) return 1;
    char b[] = "ABC123";
    to_lower(b);
    if (strcmp(b, "abc123") != 0) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "is_anagram", "sig": "bool is_anagram(const char *a, const char *b)",
     "desc": "returns true if the two strings are anagrams of each other (same characters, possibly different order)",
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
     "test": """int main(void) {
    if (!is_anagram("listen", "silent")) return 1;
    if (is_anagram("hello", "world")) return 1;
    if (!is_anagram("", "")) return 1;
    if (is_anagram("abc", "ab")) return 1;
    if (!is_anagram("aabb", "abba")) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "count_words", "sig": "int count_words(const char *s)",
     "desc": "returns the number of whitespace-separated words in the string",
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
     "test": """int main(void) {
    if (count_words("hello world") != 2) return 1;
    if (count_words("one") != 1) return 1;
    if (count_words("") != 0) return 1;
    if (count_words("  a  b  ") != 2) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "str_find", "sig": "char *str_find(const char *hay, const char *needle)",
     "desc": "returns a pointer to the first occurrence of needle in hay, or NULL if needle is not present",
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
     "test": """int main(void) {
    char *r = str_find("hello world", "world");
    if (r == NULL || strcmp(r, "world") != 0) return 1;
    if (str_find("abc", "cd") != NULL) return 1;
    if (str_find("abc", "") == NULL) return 1;
    return 0;
}"""},

    # ---------------- math ----------------
    {"cat": "math", "fn": "int_pow", "sig": "int int_pow(int base, int exp)",
     "desc": "raises an integer base to a non-negative integer exponent using fast exponentiation",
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
     "test": """int main(void) {
    if (int_pow(2, 10) != 1024) return 1;
    if (int_pow(3, 3) != 27) return 1;
    if (int_pow(5, 0) != 1) return 1;
    if (int_pow(2, 0) != 1) return 1;
    if (int_pow(7, 1) != 7) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "sqrt_int", "sig": "int sqrt_int(int n)",
     "desc": "returns the integer square root (floor) of a non-negative integer n, or -1 if n is negative",
     "code": """int sqrt_int(int n) {
    if (n < 0) {
        return -1;
    }
    int r = 0;
    while ((long)(r + 1) * (r + 1) <= n) {
        r++;
    }
    return r;
}""",
     "test": """int main(void) {
    if (sqrt_int(0) != 0) return 1;
    if (sqrt_int(1) != 1) return 1;
    if (sqrt_int(4) != 2) return 1;
    if (sqrt_int(8) != 2) return 1;
    if (sqrt_int(16) != 4) return 1;
    if (sqrt_int(-1) != -1) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "reverse_number", "sig": "int reverse_number(int n)",
     "desc": "returns the integer with its decimal digits reversed, preserving the sign",
     "code": """int reverse_number(int n) {
    int sign = 1;
    if (n < 0) {
        sign = -1;
        n = -n;
    }
    int r = 0;
    while (n > 0) {
        r = r * 10 + n % 10;
        n /= 10;
    }
    return sign * r;
}""",
     "test": """int main(void) {
    if (reverse_number(123) != 321) return 1;
    if (reverse_number(-45) != -54) return 1;
    if (reverse_number(100) != 1) return 1;
    if (reverse_number(0) != 0) return 1;
    if (reverse_number(7) != 7) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "is_palindrome_number", "sig": "bool is_palindrome_number(int n)",
     "desc": "returns true if the decimal digits of n read the same forwards and backwards (negative numbers are not palindromes)",
     "code": """bool is_palindrome_number(int n) {
    if (n < 0) {
        return false;
    }
    int orig = n;
    int r = 0;
    while (n > 0) {
        r = r * 10 + n % 10;
        n /= 10;
    }
    return r == orig;
}""",
     "test": """int main(void) {
    if (!is_palindrome_number(121)) return 1;
    if (!is_palindrome_number(1221)) return 1;
    if (!is_palindrome_number(0)) return 1;
    if (is_palindrome_number(123)) return 1;
    if (is_palindrome_number(-5)) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "abs_val", "sig": "int abs_val(int n)",
     "desc": "returns the absolute value of n",
     "code": """int abs_val(int n) {
    return n < 0 ? -n : n;
}""",
     "test": """int main(void) {
    if (abs_val(-5) != 5) return 1;
    if (abs_val(3) != 3) return 1;
    if (abs_val(0) != 0) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "lcm", "sig": "int lcm(int a, int b)",
     "desc": "returns the least common multiple of a and b (0 if either is 0)",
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
     "test": """int main(void) {
    if (lcm(4, 6) != 12) return 1;
    if (lcm(7, 5) != 35) return 1;
    if (lcm(3, 9) != 9) return 1;
    if (lcm(0, 5) != 0) return 1;
    return 0;
}"""},

    # ---------------- bits ----------------
    {"cat": "bit", "fn": "reverse_bits", "sig": "unsigned int reverse_bits(unsigned int x)",
     "desc": "reverses the order of the 32 bits of x",
     "code": """unsigned int reverse_bits(unsigned int x) {
    unsigned int r = 0;
    for (int i = 0; i < 32; i++) {
        r = (r << 1) | ((x >> i) & 1u);
    }
    return r;
}""",
     "test": """int main(void) {
    if (reverse_bits(0) != 0u) return 1;
    if (reverse_bits(1) != 0x80000000u) return 1;
    if (reverse_bits(0x80000000u) != 1u) return 1;
    if (reverse_bits(0xFFFFFFFFu) != 0xFFFFFFFFu) return 1;
    return 0;
}"""},
    {"cat": "bit", "fn": "ctz", "sig": "int ctz(unsigned int x)",
     "desc": "returns the number of trailing zero bits of x, or -1 if x is zero",
     "code": """int ctz(unsigned int x) {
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
     "test": """int main(void) {
    if (ctz(1) != 0) return 1;
    if (ctz(2) != 1) return 1;
    if (ctz(8) != 3) return 1;
    if (ctz(0xF0u) != 4) return 1;
    if (ctz(0) != -1) return 1;
    return 0;
}"""},

    # ---------------- linked list ----------------
    {"cat": "linked_list", "fn": "list_from_array", "sig": "struct Node *list_from_array(const int *a, int n)",
     "desc": "builds a singly linked list from the int array a of length n and returns the head",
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
     "test": """int main(void) {
    int a[] = {1, 2, 3};
    struct Node *h = list_from_array(a, 3);
    if (h == NULL || h->val != 1) return 1;
    if (h->next == NULL || h->next->val != 2) return 1;
    if (h->next->next == NULL || h->next->next->val != 3) return 1;
    if (h->next->next->next != NULL) return 1;
    struct Node *e = list_from_array(a, 0);
    if (e != NULL) return 1;
    return 0;
}"""},

    # ---------------- tree ----------------
    {"cat": "tree", "fn": "inorder_to_array", "sig": "int inorder_to_array(const struct TNode *root, int *out)",
     "desc": "fills out with the inorder traversal of the binary tree and returns how many values were written",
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
     "test": """static struct TNode *mk(int v) { struct TNode *n = malloc(sizeof(struct TNode)); n->val = v; n->left = n->right = NULL; return n; }
int main(void) {
    struct TNode *r = mk(2); r->left = mk(1); r->right = mk(3);
    int out[8];
    int n = inorder_to_array(r, out);
    if (n != 3) return 1;
    if (out[0] != 1 || out[1] != 2 || out[2] != 3) return 1;
    int empty[1];
    if (inorder_to_array(NULL, empty) != 0) return 1;
    return 0;
}"""},
    {"cat": "tree", "fn": "tree_max", "sig": "int tree_max(const struct TNode *root)",
     "desc": "returns the largest value stored in the binary tree",
     "code": """struct TNode { int val; struct TNode *left; struct TNode *right; };

int tree_max(const struct TNode *root) {
    if (root == NULL) {
        return 0;
    }
    int m = root->val;
    if (root->left != NULL) {
        int l = tree_max(root->left);
        if (l > m) {
            m = l;
        }
    }
    if (root->right != NULL) {
        int r = tree_max(root->right);
        if (r > m) {
            m = r;
        }
    }
    return m;
}""",
     "test": """static struct TNode *mk(int v) { struct TNode *n = malloc(sizeof(struct TNode)); n->val = v; n->left = n->right = NULL; return n; }
int main(void) {
    struct TNode *r = mk(5); r->left = mk(2); r->right = mk(8); r->left->right = mk(11);
    if (tree_max(r) != 11) return 1;
    struct TNode *s = mk(-3); s->left = mk(-7);
    if (tree_max(s) != -3) return 1;
    return 0;
}"""},

    # ---------------- queue ----------------
    {"cat": "queue", "fn": "int_queue", "sig": "struct Queue *queue_new(int cap); bool queue_enqueue(struct Queue *q, int v); int queue_dequeue(struct Queue *q)",
     "desc": "implements a fixed-capacity circular int queue: queue_new allocates one, queue_enqueue adds to the back (false if full), queue_dequeue removes and returns the front (0 if empty)",
     "code": """struct Queue { int *data; int head; int count; int cap; };

struct Queue *queue_new(int cap) {
    struct Queue *q = malloc(sizeof *q);
    if (q == NULL) {
        return NULL;
    }
    q->data = malloc(sizeof(int) * (size_t)cap);
    if (q->data == NULL) {
        free(q);
        return NULL;
    }
    q->head = 0;
    q->count = 0;
    q->cap = cap;
    return q;
}

bool queue_enqueue(struct Queue *q, int v) {
    if (q->count >= q->cap) {
        return false;
    }
    int tail = (q->head + q->count) % q->cap;
    q->data[tail] = v;
    q->count++;
    return true;
}

int queue_dequeue(struct Queue *q) {
    if (q->count <= 0) {
        return 0;
    }
    int v = q->data[q->head];
    q->head = (q->head + 1) % q->cap;
    q->count--;
    return v;
}""",
     "test": """int main(void) {
    struct Queue *q = queue_new(3);
    if (!queue_enqueue(q, 1) || !queue_enqueue(q, 2) || !queue_enqueue(q, 3)) return 1;
    if (queue_enqueue(q, 4)) return 1;
    if (queue_dequeue(q) != 1) return 1;
    if (queue_dequeue(q) != 2) return 1;
    if (!queue_enqueue(q, 4)) return 1;
    if (queue_dequeue(q) != 3) return 1;
    if (queue_dequeue(q) != 4) return 1;
    if (queue_dequeue(q) != 0) return 1;
    return 0;
}"""},
]