# Behavior pool extension: LeetCode-style algorithmic problem-solving (the v5 focus).
# Each behavior is a classic algorithmic problem with the exact LeetCode C signature,
# a clean fully-specified contract (desc), a gated reference impl (code), and a hidden
# test harness (test). The compile+run gate rejects any code/test disagreement.
# Struct-free problems first (arrays/strings/math/search/dp/bit); tree/list problems
# come in a later batch with their struct layout spelled out in the desc.
# All fn names are distinct from the held-out benchmark and every prior pool.

BEHAVIORS = [
    # ---------------- array / two-pointer ----------------
    {"cat": "array", "fn": "two_sum", "sig": "int* twoSum(int* nums, int numsSize, int target, int* returnSize)",
     "desc": "returns a newly malloc'd array of two ints holding the indices of the two numbers in nums that add up to target; exactly one valid answer exists and the same element cannot be used twice; sets *returnSize to 2 and the caller frees the returned array",
     "code": """int* twoSum(int* nums, int numsSize, int target, int* returnSize) {
    for (int i = 0; i < numsSize; i++) {
        for (int j = i + 1; j < numsSize; j++) {
            if (nums[i] + nums[j] == target) {
                int* res = (int*)malloc(2 * sizeof(int));
                res[0] = i;
                res[1] = j;
                *returnSize = 2;
                return res;
            }
        }
    }
    *returnSize = 0;
    return NULL;
}""",
     "test": """int main(void) {
    int a[] = {2, 7, 11, 15};
    int rs = 0;
    int* r = twoSum(a, 4, 9, &rs);
    if (rs != 2 || r[0] != 0 || r[1] != 1) return 1;
    free(r);
    int b[] = {3, 2, 4};
    int* r2 = twoSum(b, 3, 6, &rs);
    if (rs != 2 || r2[0] != 1 || r2[1] != 2) return 1;
    free(r2);
    int c[] = {3, 3};
    int* r3 = twoSum(c, 2, 6, &rs);
    if (rs != 2 || r3[0] != 0 || r3[1] != 1) return 1;
    free(r3);
    return 0;
}"""},
    {"cat": "array", "fn": "max_subarray", "sig": "int maxSubArray(int* nums, int numsSize)",
     "desc": "returns the largest sum of any contiguous non-empty subarray of nums (Kadane's algorithm); handles all-negative arrays correctly",
     "code": """int maxSubArray(int* nums, int numsSize) {
    int best = nums[0];
    int cur = 0;
    for (int i = 0; i < numsSize; i++) {
        cur += nums[i];
        if (cur > best) {
            best = cur;
        }
        if (cur < 0) {
            cur = 0;
        }
    }
    return best;
}""",
     "test": """int main(void) {
    int a[] = {-2, 1, -3, 4, -1, 2, 1, -5, 4};
    if (maxSubArray(a, 9) != 6) return 1;
    int b[] = {1};
    if (maxSubArray(b, 1) != 1) return 1;
    int c[] = {5, 4, -1, 7, 8};
    if (maxSubArray(c, 5) != 23) return 1;
    int d[] = {-3, -1, -5};
    if (maxSubArray(d, 3) != -1) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "move_zeroes", "sig": "void moveZeroes(int* nums, int numsSize)",
     "desc": "moves all zeros of nums to the end of the array while keeping the relative order of the non-zero elements, in place",
     "code": """void moveZeroes(int* nums, int numsSize) {
    int pos = 0;
    for (int i = 0; i < numsSize; i++) {
        if (nums[i] != 0) {
            nums[pos] = nums[i];
            pos++;
        }
    }
    while (pos < numsSize) {
        nums[pos] = 0;
        pos++;
    }
}""",
     "test": """int main(void) {
    int a[] = {0, 1, 0, 3, 12};
    moveZeroes(a, 5);
    int exp1[] = {1, 3, 12, 0, 0};
    for (int i = 0; i < 5; i++) if (a[i] != exp1[i]) return 1;
    int b[] = {0};
    moveZeroes(b, 1);
    if (b[0] != 0) return 1;
    int c[] = {0, 0, 1};
    moveZeroes(c, 3);
    if (c[0] != 1 || c[1] != 0 || c[2] != 0) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "best_stock", "sig": "int maxProfit(int* prices, int pricesSize)",
     "desc": "returns the maximum profit from buying one share on an earlier day and selling it on a later day (prices[i] is the price on day i); returns 0 when no profit is possible",
     "code": """int maxProfit(int* prices, int pricesSize) {
    int minp = prices[0];
    int best = 0;
    for (int i = 1; i < pricesSize; i++) {
        if (prices[i] - minp > best) {
            best = prices[i] - minp;
        }
        if (prices[i] < minp) {
            minp = prices[i];
        }
    }
    return best;
}""",
     "test": """int main(void) {
    int a[] = {7, 1, 5, 3, 6, 4};
    if (maxProfit(a, 6) != 5) return 1;
    int b[] = {7, 6, 4, 3, 1};
    if (maxProfit(b, 5) != 0) return 1;
    int c[] = {2, 4, 1};
    if (maxProfit(c, 3) != 2) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "remove_element", "sig": "int removeElement(int* nums, int numsSize, int val)",
     "desc": "removes all occurrences of val from nums in place and returns the new length k; the first k elements hold the remaining values in their original relative order (the order of elements beyond k is unspecified)",
     "code": """int removeElement(int* nums, int numsSize, int val) {
    int k = 0;
    for (int i = 0; i < numsSize; i++) {
        if (nums[i] != val) {
            nums[k] = nums[i];
            k++;
        }
    }
    return k;
}""",
     "test": """int main(void) {
    int a[] = {3, 2, 2, 3};
    int k = removeElement(a, 4, 3);
    if (k != 2) return 1;
    for (int i = 0; i < k; i++) if (a[i] != 2) return 1;
    int b[] = {0, 1, 2, 2, 3, 0, 4, 2};
    int k2 = removeElement(b, 8, 2);
    if (k2 != 5) return 1;
    int exp[] = {2};
    int c[] = {1};
    if (removeElement(c, 1, 1) != 0) return 1;
    (void)exp;
    return 0;
}"""},
    # ---------------- string ----------------
    {"cat": "string", "fn": "my_atoi", "sig": "int myAtoi(char* s)",
     "desc": "implements string-to-integer conversion: skips leading spaces, reads an optional '+' or '-' sign, then reads digits until a non-digit; clamps the result to INT_MIN or INT_MAX on overflow and returns 0 when there are no usable digits",
     "code": """int myAtoi(char* s) {
    int len = (int)strlen(s);
    int i = 0;
    while (i < len && s[i] == ' ') {
        i++;
    }
    int sign = 1;
    if (i < len && (s[i] == '+' || s[i] == '-')) {
        if (s[i] == '-') {
            sign = -1;
        }
        i++;
    }
    long long val = 0;
    while (i < len && s[i] >= '0' && s[i] <= '9') {
        val = val * 10 + (s[i] - '0');
        if (val > 2147483648LL) {
            break;
        }
        i++;
    }
    val *= sign;
    if (val > INT_MAX) {
        return INT_MAX;
    }
    if (val < INT_MIN) {
        return INT_MIN;
    }
    return (int)val;
}""",
     "test": """int main(void) {
    if (myAtoi("42") != 42) return 1;
    if (myAtoi("   -42") != -42) return 1;
    if (myAtoi("4193 with words") != 4193) return 1;
    if (myAtoi("-91283472332") != INT_MIN) return 1;
    if (myAtoi("91283472332") != INT_MAX) return 1;
    if (myAtoi("words and 987") != 0) return 1;
    if (myAtoi("+1") != 1) return 1;
    if (myAtoi("00000-42a1234") != 0) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "str_substr", "sig": "int strStr(char* haystack, char* needle)",
     "desc": "returns the index of the first occurrence of needle in haystack, or -1 if needle is not present; an empty needle matches at index 0",
     "code": """int strStr(char* haystack, char* needle) {
    int m = (int)strlen(needle);
    if (m == 0) {
        return 0;
    }
    int n = (int)strlen(haystack);
    for (int i = 0; i + m <= n; i++) {
        int j = 0;
        while (j < m && haystack[i + j] == needle[j]) {
            j++;
        }
        if (j == m) {
            return i;
        }
    }
    return -1;
}""",
     "test": """int main(void) {
    if (strStr("hello", "ll") != 2) return 1;
    if (strStr("aaaaa", "bbba") != -1) return 1;
    if (strStr("hello", "ecc") != -1) return 1;
    if (strStr("abc", "c") != 2) return 1;
    if (strStr("", "") != 0) return 1;
    if (strStr("abc", "") != 0) return 1;
    if (strStr("a", "a") != 0) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "length_of_last_word", "sig": "int lengthOfLastWord(char* s)",
     "desc": "returns the length of the last word in s, where a word is a maximal sequence of non-space characters; trailing spaces are ignored",
     "code": """int lengthOfLastWord(char* s) {
    int len = (int)strlen(s);
    int i = len - 1;
    while (i >= 0 && s[i] == ' ') {
        i--;
    }
    int count = 0;
    while (i >= 0 && s[i] != ' ') {
        count++;
        i--;
    }
    return count;
}""",
     "test": """int main(void) {
    if (lengthOfLastWord("Hello World") != 5) return 1;
    if (lengthOfLastWord("   fly me   to   the moon  ") != 4) return 1;
    if (lengthOfLastWord("luffy is still joyboy") != 6) return 1;
    if (lengthOfLastWord("a ") != 1) return 1;
    if (lengthOfLastWord("hello world") != 5) return 1;
    return 0;
}"""},
    # ---------------- math ----------------
    {"cat": "math", "fn": "reverse_integer", "sig": "int reverse(int x)",
     "desc": "returns the integer formed by reversing the digits of x (which may be negative); returns 0 if the reversed value would overflow a signed 32-bit int",
     "code": """int reverse(int x) {
    int rev = 0;
    while (x != 0) {
        int digit = x % 10;
        x /= 10;
        if (rev > INT_MAX / 10 || (rev == INT_MAX / 10 && digit > 7)) {
            return 0;
        }
        if (rev < INT_MIN / 10 || (rev == INT_MIN / 10 && digit < -8)) {
            return 0;
        }
        rev = rev * 10 + digit;
    }
    return rev;
}""",
     "test": """int main(void) {
    if (reverse(123) != 321) return 1;
    if (reverse(-123) != -321) return 1;
    if (reverse(120) != 21) return 1;
    if (reverse(0) != 0) return 1;
    if (reverse(1534236469) != 0) return 1;
    if (reverse(-2147483647 - 1) != 0) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "palindrome_number", "sig": "bool isPalindrome(int x)",
     "desc": "returns true when the integer x reads the same forwards and backwards; negative integers and any negative reversal are not palindromes (only non-negative x are considered)",
     "code": """bool isPalindrome(int x) {
    if (x < 0 || (x % 10 == 0 && x != 0)) {
        return false;
    }
    int rev = 0;
    while (x > rev) {
        rev = rev * 10 + x % 10;
        x /= 10;
    }
    return x == rev || x == rev / 10;
}""",
     "test": """int main(void) {
    if (!isPalindrome(121)) return 1;
    if (isPalindrome(-121)) return 1;
    if (isPalindrome(10)) return 1;
    if (!isPalindrome(0)) return 1;
    if (!isPalindrome(1221)) return 1;
    if (!isPalindrome(12321)) return 1;
    if (isPalindrome(12345)) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "count_primes", "sig": "int countPrimes(int n)",
     "desc": "returns the number of prime numbers strictly less than n, using the sieve of Eratosthenes",
     "code": """int countPrimes(int n) {
    if (n < 3) {
        return 0;
    }
    bool* comp = (bool*)calloc((size_t)n, sizeof(bool));
    int count = 0;
    for (long i = 2; i * i < n; i++) {
        if (!comp[i]) {
            for (long j = i * i; j < n; j += i) {
                comp[j] = true;
            }
        }
    }
    for (int i = 2; i < n; i++) {
        if (!comp[i]) {
            count++;
        }
    }
    free(comp);
    return count;
}""",
     "test": """int main(void) {
    if (countPrimes(10) != 4) return 1;
    if (countPrimes(0) != 0) return 1;
    if (countPrimes(1) != 0) return 1;
    if (countPrimes(2) != 0) return 1;
    if (countPrimes(3) != 1) return 1;
    if (countPrimes(100) != 25) return 1;
    return 0;
}"""},
    # ---------------- dp ----------------
    {"cat": "dp", "fn": "climb_stairs", "sig": "int climbStairs(int n)",
     "desc": "returns the number of distinct ways to climb a staircase of n steps taking either 1 or 2 steps at a time (this is the Fibonacci-style count; climbStairs(1)=1, climbStairs(2)=2)",
     "code": """int climbStairs(int n) {
    if (n <= 2) {
        return n;
    }
    int a = 1;
    int b = 2;
    for (int i = 3; i <= n; i++) {
        int t = a + b;
        a = b;
        b = t;
    }
    return b;
}""",
     "test": """int main(void) {
    if (climbStairs(1) != 1) return 1;
    if (climbStairs(2) != 2) return 1;
    if (climbStairs(3) != 3) return 1;
    if (climbStairs(4) != 5) return 1;
    if (climbStairs(10) != 89) return 1;
    if (climbStairs(45) != 1836311903) return 1;
    return 0;
}"""},
    # ---------------- bit ----------------
    {"cat": "bit", "fn": "single_number", "sig": "int singleNumber(int* nums, int numsSize)",
     "desc": "returns the element that appears exactly once in nums, where every other element appears exactly twice; uses XOR so it runs in O(n) time and O(1) space",
     "code": """int singleNumber(int* nums, int numsSize) {
    int r = 0;
    for (int i = 0; i < numsSize; i++) {
        r ^= nums[i];
    }
    return r;
}""",
     "test": """int main(void) {
    int a[] = {2, 2, 1};
    if (singleNumber(a, 3) != 1) return 1;
    int b[] = {4, 1, 2, 1, 2};
    if (singleNumber(b, 5) != 4) return 1;
    int c[] = {1};
    if (singleNumber(c, 1) != 1) return 1;
    return 0;
}"""},
    {"cat": "bit", "fn": "binary_search", "sig": "int search(int* nums, int numsSize, int target)",
     "desc": "returns the index of target in the sorted (ascending, may contain duplicates) array nums, or -1 if it is absent; runs in O(log n)",
     "code": """int search(int* nums, int numsSize, int target) {
    int lo = 0;
    int hi = numsSize - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] == target) {
            return mid;
        }
        if (nums[mid] < target) {
            lo = mid + 1;
        } else {
            hi = mid - 1;
        }
    }
    return -1;
}""",
     "test": """int main(void) {
    int a[] = {-1, 0, 3, 5, 9, 12};
    if (search(a, 6, 9) != 4) return 1;
    if (search(a, 6, 2) != -1) return 1;
    int b[] = {5};
    if (search(b, 1, 5) != 0) return 1;
    if (search(b, 1, -5) != -1) return 1;
    int c[] = {-1, 0, 3, 5, 9, 12};
    if (search(c, 6, -1) != 0) return 1;
    return 0;
}"""},
]