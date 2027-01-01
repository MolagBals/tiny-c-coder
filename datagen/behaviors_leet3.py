# Behavior pool extension, LeetCode batch 3: string/parsing focus (the v5 weak spots)
# plus dp/greedy/search/stack/matrix/hash. Same gated format. Null chars as 0,
# strlen cast to int, char indexing via unsigned char. Fn names distinct from
# batches 1-2 + the pool + the held-out eval set.

BEHAVIORS = [
    # ---------------- string / parsing ----------------
    {"cat": "string", "fn": "reverse_vowels", "sig": "char* reverseVowels(char* s)",
     "desc": "returns a newly malloc'd copy of s with its vowels (a,e,i,o,u in either case) reversed in place, all other characters unchanged; the caller frees the returned string",
     "code": """char* reverseVowels(char* s) {
    int n = (int)strlen(s);
    char* res = (char*)malloc((size_t)n + 1);
    for (int i = 0; i <= n; i++) {
        res[i] = s[i];
    }
    int i = 0;
    int j = n - 1;
    while (i < j) {
        char a = res[i];
        char b = res[j];
        int av = (a=='a'||a=='e'||a=='i'||a=='o'||a=='u'||a=='A'||a=='E'||a=='I'||a=='O'||a=='U');
        int bv = (b=='a'||b=='e'||b=='i'||b=='o'||b=='u'||b=='A'||b=='E'||b=='I'||b=='O'||b=='U');
        if (!av) {
            i++;
        } else if (!bv) {
            j--;
        } else {
            res[i] = b;
            res[j] = a;
            i++;
            j--;
        }
    }
    return res;
}""",
     "test": """int main(void) {
    char* r1 = reverseVowels("hello");
    if (strcmp(r1, "holle") != 0) return 1;
    free(r1);
    char* r2 = reverseVowels("leetcode");
    if (strcmp(r2, "leotcede") != 0) return 1;
    free(r2);
    char* r3 = reverseVowels("aA");
    if (strcmp(r3, "Aa") != 0) return 1;
    free(r3);
    return 0;
}"""},
    {"cat": "string", "fn": "length_of_longest_substring", "sig": "int lengthOfLongestSubstring(char* s)",
     "desc": "returns the length of the longest substring without repeating characters (sliding window)",
     "code": """int lengthOfLongestSubstring(char* s) {
    int last[256];
    for (int i = 0; i < 256; i++) {
        last[i] = -1;
    }
    int best = 0;
    int start = 0;
    int n = (int)strlen(s);
    for (int i = 0; i < n; i++) {
        unsigned char c = (unsigned char)s[i];
        if (last[c] >= start) {
            start = last[c] + 1;
        }
        last[c] = i;
        int len = i - start + 1;
        if (len > best) {
            best = len;
        }
    }
    return best;
}""",
     "test": """int main(void) {
    if (lengthOfLongestSubstring("abcabcbb") != 3) return 1;
    if (lengthOfLongestSubstring("bbbbb") != 1) return 1;
    if (lengthOfLongestSubstring("pwwkew") != 3) return 1;
    if (lengthOfLongestSubstring("") != 0) return 1;
    if (lengthOfLongestSubstring("dvdf") != 3) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "valid_palindrome_alnum", "sig": "bool isPalindrome(char* s)",
     "desc": "returns true after converting only alphanumeric characters to lowercase and comparing from both ends, ignoring all non-alphanumeric characters; an empty or punctuation-only string is a palindrome",
     "code": """bool isPalindrome(char* s) {
    int i = 0;
    int j = (int)strlen(s) - 1;
    while (i < j) {
        char a = s[i];
        char b = s[j];
        int aa = (a>='0'&&a<='9')||(a>='a'&&a<='z')||(a>='A'&&a<='Z');
        int bb = (b>='0'&&b<='9')||(b>='a'&&b<='z')||(b>='A'&&b<='Z');
        if (!aa) {
            i++;
            continue;
        }
        if (!bb) {
            j--;
            continue;
        }
        if (a>='A'&&a<='Z') {
            a = (char)(a + 32);
        }
        if (b>='A'&&b<='Z') {
            b = (char)(b + 32);
        }
        if (a != b) {
            return false;
        }
        i++;
        j--;
    }
    return true;
}""",
     "test": """int main(void) {
    if (!isPalindrome("A man, a plan, a canal: Panama")) return 1;
    if (isPalindrome("race a car")) return 1;
    if (!isPalindrome(" ")) return 1;
    if (isPalindrome("0P")) return 1;
    if (!isPalindrome("Was it a car or a cat I saw?")) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "compare_version_numbers", "sig": "int compareVersion(char* version1, char* version2)",
     "desc": "compares two dot-separated version strings numerically revision by revision (trailing zero revisions are equivalent, e.g. 1.0 == 1.0.0); returns -1, 0 or 1",
     "code": """int compareVersion(char* version1, char* version2) {
    int i = 0;
    int j = 0;
    int n1 = (int)strlen(version1);
    int n2 = (int)strlen(version2);
    while (i < n1 || j < n2) {
        long v1 = 0;
        long v2 = 0;
        while (i < n1 && version1[i] != '.') {
            v1 = v1 * 10 + (version1[i] - '0');
            i++;
        }
        if (i < n1 && version1[i] == '.') {
            i++;
        }
        while (j < n2 && version2[j] != '.') {
            v2 = v2 * 10 + (version2[j] - '0');
            j++;
        }
        if (j < n2 && version2[j] == '.') {
            j++;
        }
        if (v1 != v2) {
            return v1 > v2 ? 1 : -1;
        }
    }
    return 0;
}""",
     "test": """int main(void) {
    if (compareVersion("1.01", "1.001") != 0) return 1;
    if (compareVersion("1.0", "1.0.0") != 0) return 1;
    if (compareVersion("0.1", "1.1") != -1) return 1;
    if (compareVersion("1.0.1", "1") != 1) return 1;
    if (compareVersion("1.2.3", "1.2.3") != 0) return 1;
    return 0;
}"""},
    # ---------------- dp ----------------
    {"cat": "dp", "fn": "unique_paths", "sig": "int uniquePaths(int m, int n)",
     "desc": "returns the number of unique paths from the top-left to the bottom-right of an m x n grid, moving only right or down",
     "code": """int uniquePaths(int m, int n) {
    int dp[100][100];
    for (int i = 0; i < m; i++) {
        for (int j = 0; j < n; j++) {
            if (i == 0 || j == 0) {
                dp[i][j] = 1;
            } else {
                dp[i][j] = dp[i-1][j] + dp[i][j-1];
            }
        }
    }
    return dp[m-1][n-1];
}""",
     "test": """int main(void) {
    if (uniquePaths(3, 7) != 28) return 1;
    if (uniquePaths(3, 2) != 3) return 1;
    if (uniquePaths(1, 1) != 1) return 1;
    if (uniquePaths(7, 3) != 28) return 1;
    if (uniquePaths(3, 3) != 6) return 1;
    return 0;
}"""},
    {"cat": "dp", "fn": "max_product_subarray", "sig": "int maxProduct(int* nums, int numsSize)",
     "desc": "returns the largest product of any contiguous non-empty subarray (tracking both the running maximum and minimum, since a negative can flip the extremes)",
     "code": """int maxProduct(int* nums, int numsSize) {
    int best = nums[0];
    int curMax = nums[0];
    int curMin = nums[0];
    for (int i = 1; i < numsSize; i++) {
        int x = nums[i];
        if (x < 0) {
            int t = curMax;
            curMax = curMin;
            curMin = t;
        }
        curMax = x > curMax * x ? x : curMax * x;
        curMin = x < curMin * x ? x : curMin * x;
        if (curMax > best) {
            best = curMax;
        }
    }
    return best;
}""",
     "test": """int main(void) {
    int a[] = {2, 3, -2, 4};
    if (maxProduct(a, 4) != 6) return 1;
    int b[] = {-2, 0, -1};
    if (maxProduct(b, 3) != 0) return 1;
    int c[] = {-2, 3, -4};
    if (maxProduct(c, 3) != 24) return 1;
    return 0;
}"""},
    {"cat": "dp", "fn": "coin_change", "sig": "int coinChange(int* coins, int coinsSize, int amount)",
     "desc": "returns the fewest number of coins from coins that sum to amount, or -1 if it is impossible (bottom-up DP; an unlimited supply of each coin)",
     "code": """int coinChange(int* coins, int coinsSize, int amount) {
    int* dp = (int*)malloc((size_t)(amount + 1) * sizeof(int));
    for (int i = 0; i <= amount; i++) {
        dp[i] = 0x7fffffff;
    }
    dp[0] = 0;
    for (int i = 1; i <= amount; i++) {
        for (int j = 0; j < coinsSize; j++) {
            if (coins[j] <= i && dp[i - coins[j]] != 0x7fffffff) {
                if (dp[i - coins[j]] + 1 < dp[i]) {
                    dp[i] = dp[i - coins[j]] + 1;
                }
            }
        }
    }
    int result = dp[amount] == 0x7fffffff ? -1 : dp[amount];
    free(dp);
    return result;
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 5};
    if (coinChange(a, 3, 11) != 3) return 1;
    int b[] = {2};
    if (coinChange(b, 1, 3) != -1) return 1;
    int c[] = {1};
    if (coinChange(c, 1, 0) != 0) return 1;
    int d[] = {186, 419, 83, 408};
    if (coinChange(d, 4, 6249) != 20) return 1;
    return 0;
}"""},
    # ---------------- greedy ----------------
    {"cat": "greedy", "fn": "jump_game_ii", "sig": "int jump(int* nums, int numsSize)",
     "desc": "returns the minimum number of jumps to reach the last index of nums, where nums[i] is the maximum jump length from index i (greedy level-boundary expansion); the last index is always reachable",
     "code": """int jump(int* nums, int numsSize) {
    int jumps = 0;
    int curEnd = 0;
    int farthest = 0;
    for (int i = 0; i < numsSize - 1; i++) {
        if (i + nums[i] > farthest) {
            farthest = i + nums[i];
        }
        if (i == curEnd) {
            jumps++;
            curEnd = farthest;
        }
    }
    return jumps;
}""",
     "test": """int main(void) {
    int a[] = {2, 3, 1, 1, 4};
    if (jump(a, 5) != 2) return 1;
    int b[] = {3, 2, 1, 0, 4};
    if (jump(b, 5) != 2) return 1;
    int c[] = {0};
    if (jump(c, 1) != 0) return 1;
    return 0;
}"""},
    {"cat": "greedy", "fn": "gas_station", "sig": "int canCompleteCircuit(int* gas, int gasSize, int* cost, int costSize)",
     "desc": "returns the starting station index from which a tour of the circular route gas[]/cost[] is possible (gas[i] is fuel gained, cost[i] is fuel spent at station i), or -1 if no such start exists",
     "code": """int canCompleteCircuit(int* gas, int gasSize, int* cost, int costSize) {
    int total = 0;
    int tank = 0;
    int start = 0;
    for (int i = 0; i < gasSize; i++) {
        int diff = gas[i] - cost[i];
        total += diff;
        tank += diff;
        if (tank < 0) {
            start = i + 1;
            tank = 0;
        }
    }
    return total < 0 ? -1 : start;
}""",
     "test": """int main(void) {
    int g1[] = {1, 2, 3, 4, 5};
    int c1[] = {3, 4, 5, 1, 2};
    if (canCompleteCircuit(g1, 5, c1, 5) != 3) return 1;
    int g2[] = {2, 3, 4};
    int c2[] = {3, 4, 3};
    if (canCompleteCircuit(g2, 3, c2, 3) != -1) return 1;
    int g3[] = {4};
    int c3[] = {3};
    if (canCompleteCircuit(g3, 1, c3, 1) != 0) return 1;
    return 0;
}"""},
    # ---------------- search ----------------
    {"cat": "search", "fn": "find_first_last", "sig": "int* searchRange(int* nums, int numsSize, int target, int* returnSize)",
     "desc": "returns a newly malloc'd array of two ints holding the first and last index of target in the sorted array nums, or [-1, -1] if target is absent; sets *returnSize to 2 and the caller frees the array",
     "code": """int* searchRange(int* nums, int numsSize, int target, int* returnSize) {
    int* res = (int*)malloc(2 * sizeof(int));
    res[0] = -1;
    res[1] = -1;
    int lo = 0;
    int hi = numsSize - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] < target) {
            lo = mid + 1;
        } else {
            hi = mid - 1;
        }
    }
    int first = lo;
    if (first >= numsSize || nums[first] != target) {
        *returnSize = 2;
        return res;
    }
    res[0] = first;
    lo = first;
    hi = numsSize - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] <= target) {
            lo = mid + 1;
        } else {
            hi = mid - 1;
        }
    }
    res[1] = lo - 1;
    *returnSize = 2;
    return res;
}""",
     "test": """int main(void) {
    int a[] = {5, 7, 7, 8, 8, 10};
    int rs = 0;
    int* r = searchRange(a, 6, 8, &rs);
    if (rs != 2 || r[0] != 3 || r[1] != 4) return 1;
    free(r);
    int* r2 = searchRange(a, 6, 6, &rs);
    if (r2[0] != -1 || r2[1] != -1) return 1;
    free(r2);
    int b[] = {1};
    int* r3 = searchRange(b, 1, 1, &rs);
    if (r3[0] != 0 || r3[1] != 0) return 1;
    free(r3);
    int* r4 = searchRange(a, 6, 10, &rs);
    if (r4[0] != 5 || r4[1] != 5) return 1;
    free(r4);
    return 0;
}"""},
    {"cat": "search", "fn": "search_rotated", "sig": "int search(int* nums, int numsSize, int target)",
     "desc": "returns the index of target in a sorted array that has been rotated at an unknown pivot (all elements distinct), or -1 if absent; runs in O(log n) by detecting which half is sorted",
     "code": """int search(int* nums, int numsSize, int target) {
    int lo = 0;
    int hi = numsSize - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] == target) {
            return mid;
        }
        if (nums[lo] <= nums[mid]) {
            if (nums[lo] <= target && target < nums[mid]) {
                hi = mid - 1;
            } else {
                lo = mid + 1;
            }
        } else {
            if (nums[mid] < target && target <= nums[hi]) {
                lo = mid + 1;
            } else {
                hi = mid - 1;
            }
        }
    }
    return -1;
}""",
     "test": """int main(void) {
    int a[] = {4, 5, 6, 7, 0, 1, 2};
    if (search(a, 7, 0) != 4) return 1;
    if (search(a, 7, 3) != -1) return 1;
    if (search(a, 7, 6) != 2) return 1;
    int b[] = {1};
    if (search(b, 1, 0) != -1) return 1;
    int c[] = {3, 1};
    if (search(c, 2, 1) != 1) return 1;
    return 0;
}"""},
    # ---------------- stack ----------------
    {"cat": "stack", "fn": "daily_temperatures", "sig": "int* dailyTemperatures(int* temperatures, int tSize, int* returnSize)",
     "desc": "returns a newly malloc'd array where res[i] is the number of days one must wait after day i for a warmer temperature (0 if none follows); uses a monotonic stack; sets *returnSize to tSize and the caller frees the array",
     "code": """int* dailyTemperatures(int* temperatures, int tSize, int* returnSize) {
    int* res = (int*)malloc((size_t)tSize * sizeof(int));
    int* stack = (int*)malloc((size_t)tSize * sizeof(int));
    int top = -1;
    for (int i = 0; i < tSize; i++) {
        res[i] = 0;
    }
    for (int i = 0; i < tSize; i++) {
        while (top >= 0 && temperatures[i] > temperatures[stack[top]]) {
            int idx = stack[top];
            top--;
            res[idx] = i - idx;
        }
        top++;
        stack[top] = i;
    }
    free(stack);
    *returnSize = tSize;
    return res;
}""",
     "test": """int main(void) {
    int a[] = {73, 74, 75, 71, 69, 72, 76, 73};
    int rs = 0;
    int* r = dailyTemperatures(a, 8, &rs);
    int exp[] = {1, 1, 4, 2, 1, 1, 0, 0};
    if (rs != 8) return 1;
    for (int i = 0; i < 8; i++) if (r[i] != exp[i]) return 1;
    free(r);
    int b[] = {30, 40, 50, 60};
    int* r2 = dailyTemperatures(b, 4, &rs);
    int exp2[] = {1, 1, 1, 0};
    for (int i = 0; i < 4; i++) if (r2[i] != exp2[i]) return 1;
    free(r2);
    return 0;
}"""},
    {"cat": "stack", "fn": "eval_rpn", "sig": "int evalRPN(char** tokens, int tokensSize)",
     "desc": "evaluates a postfix (reverse Polish notation) expression given as an array of token strings (integers and the operators + - * /), using integer division that truncates toward zero, and returns the resulting integer value",
     "code": """int evalRPN(char** tokens, int tokensSize) {
    int* stack = (int*)malloc((size_t)tokensSize * sizeof(int));
    int top = -1;
    for (int i = 0; i < tokensSize; i++) {
        char* t = tokens[i];
        if ((t[0]=='+'||t[0]=='-'||t[0]=='*'||t[0]=='/') && t[1] == 0) {
            int b = stack[top];
            top--;
            int a = stack[top];
            top--;
            int r = 0;
            if (t[0] == '+') {
                r = a + b;
            } else if (t[0] == '-') {
                r = a - b;
            } else if (t[0] == '*') {
                r = a * b;
            } else {
                r = a / b;
            }
            top++;
            stack[top] = r;
        } else {
            int val = 0;
            int sign = 1;
            int k = 0;
            if (t[0] == '-') {
                sign = -1;
                k = 1;
            }
            for (; t[k] != 0; k++) {
                val = val * 10 + (t[k] - '0');
            }
            top++;
            stack[top] = sign * val;
        }
    }
    int result = stack[top];
    free(stack);
    return result;
}""",
     "test": """int main(void) {
    char* t1[] = {"2", "1", "+", "3", "*"};
    if (evalRPN(t1, 5) != 9) return 1;
    char* t2[] = {"4", "13", "5", "/", "+"};
    if (evalRPN(t2, 5) != 6) return 1;
    char* t3[] = {"10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"};
    if (evalRPN(t3, 13) != 22) return 1;
    return 0;
}"""},
    # ---------------- matrix ----------------
    {"cat": "matrix", "fn": "rotate_image", "sig": "void rotate(int** matrix, int matrixSize, int* colSize)",
     "desc": "rotates an n x n matrix 90 degrees clockwise in place (transpose then reverse each row)",
     "code": """void rotate(int** matrix, int matrixSize, int* colSize) {
    int n = matrixSize;
    for (int i = 0; i < n; i++) {
        for (int j = i + 1; j < n; j++) {
            int t = matrix[i][j];
            matrix[i][j] = matrix[j][i];
            matrix[j][i] = t;
        }
    }
    for (int i = 0; i < n; i++) {
        for (int l = 0, r = n - 1; l < r; l++, r--) {
            int t = matrix[i][l];
            matrix[i][l] = matrix[i][r];
            matrix[i][r] = t;
        }
    }
}""",
     "test": """int main(void) {
    int r1a[] = {1, 2, 3};
    int r1b[] = {4, 5, 6};
    int r1c[] = {7, 8, 9};
    int* m1[3] = {r1a, r1b, r1c};
    int cs = 3;
    rotate(m1, 3, &cs);
    int ea[] = {7, 4, 1};
    int eb[] = {8, 5, 2};
    int ec[] = {9, 6, 3};
    int* exp[3] = {ea, eb, ec};
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            if (m1[i][j] != exp[i][j]) return 1;
    int r2a[] = {1, 2};
    int r2b[] = {3, 4};
    int* m2[2] = {r2a, r2b};
    int cs2 = 2;
    rotate(m2, 2, &cs2);
    if (m2[0][0] != 3 || m2[0][1] != 1 || m2[1][0] != 4 || m2[1][1] != 2) return 1;
    return 0;
}"""},
    # ---------------- hash ----------------
    {"cat": "hash", "fn": "contains_duplicate", "sig": "bool containsDuplicate(int* nums, int numsSize)",
     "desc": "returns true when any value appears at least twice in nums",
     "code": """bool containsDuplicate(int* nums, int numsSize) {
    for (int i = 0; i < numsSize; i++) {
        for (int j = i + 1; j < numsSize; j++) {
            if (nums[i] == nums[j]) {
                return true;
            }
        }
    }
    return false;
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 3, 1};
    if (!containsDuplicate(a, 4)) return 1;
    int b[] = {1, 2, 3, 4};
    if (containsDuplicate(b, 4)) return 1;
    int c[] = {1, 1, 1, 3, 3, 2, 2, 3};
    if (!containsDuplicate(c, 8)) return 1;
    return 0;
}"""},
    {"cat": "hash", "fn": "ransom_note", "sig": "bool canConstruct(char* ransomNote, char* magazine)",
     "desc": "returns true when ransomNote can be built from a subset of the characters in magazine (each character usable at most as many times as it appears in magazine)",
     "code": """bool canConstruct(char* ransomNote, char* magazine) {
    int counts[256] = {0};
    int lm = (int)strlen(magazine);
    for (int i = 0; i < lm; i++) {
        counts[(unsigned char)magazine[i]]++;
    }
    int lr = (int)strlen(ransomNote);
    for (int i = 0; i < lr; i++) {
        unsigned char c = (unsigned char)ransomNote[i];
        if (counts[c] == 0) {
            return false;
        }
        counts[c]--;
    }
    return true;
}""",
     "test": """int main(void) {
    if (!canConstruct("aa", "aab")) return 1;
    if (canConstruct("aa", "ab")) return 1;
    if (canConstruct("a", "")) return 1;
    if (!canConstruct("", "a")) return 1;
    return 0;
}"""},
]