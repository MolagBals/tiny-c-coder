# Behavior pool extension, LeetCode batch 4: more string parsing, dp variants,
# greedy, binary-search-on-answer, stack, matrix, hash. Same gated format.
# Null chars as 0, strlen cast to int, char indexing via unsigned char.
# Fn names distinct from batches 1-3 + the pool + the held-out eval set.

BEHAVIORS = [
    # ---------------- string ----------------
    {"cat": "string", "fn": "detect_capital", "sig": "bool detectCapitalUse(char* word)",
     "desc": "returns true when the word uses capital letters correctly: either all uppercase, all lowercase, or only the first letter uppercase with the rest lowercase",
     "code": """bool detectCapitalUse(char* word) {
    int n = (int)strlen(word);
    if (n == 0) {
        return true;
    }
    int firstUp = (word[0] >= 'A' && word[0] <= 'Z');
    int restLower = 1;
    for (int i = 1; i < n; i++) {
        if (!(word[i] >= 'a' && word[i] <= 'z')) {
            restLower = 0;
            break;
        }
    }
    if (firstUp && restLower) {
        return true;
    }
    if (!firstUp && restLower) {
        return true;
    }
    if (firstUp) {
        for (int i = 1; i < n; i++) {
            if (!(word[i] >= 'A' && word[i] <= 'Z')) {
                return false;
            }
        }
        return true;
    }
    return false;
}""",
     "test": """int main(void) {
    if (!detectCapitalUse("USA")) return 1;
    if (!detectCapitalUse("leetcode")) return 1;
    if (!detectCapitalUse("Google")) return 1;
    if (detectCapitalUse("FlaG")) return 1;
    if (!detectCapitalUse("l")) return 1;
    if (!detectCapitalUse("LEETCODE")) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "reverse_words", "sig": "char* reverseWords(char* s)",
     "desc": "returns a newly malloc'd string with the words in reverse order, leading/trailing spaces removed and internal multiple spaces collapsed to one; the caller frees the result",
     "code": """char* reverseWords(char* s) {
    int n = (int)strlen(s);
    char* res = (char*)malloc((size_t)n + 1);
    int idx = 0;
    int i = n - 1;
    int first = 1;
    while (i >= 0) {
        while (i >= 0 && s[i] == ' ') {
            i--;
        }
        if (i < 0) {
            break;
        }
        int end = i;
        while (i >= 0 && s[i] != ' ') {
            i--;
        }
        int start = i + 1;
        if (!first) {
            res[idx++] = ' ';
        }
        for (int k = start; k <= end; k++) {
            res[idx++] = s[k];
        }
        first = 0;
    }
    res[idx] = 0;
    return res;
}""",
     "test": """int main(void) {
    char* r1 = reverseWords("the sky is blue");
    if (strcmp(r1, "blue is sky the") != 0) return 1;
    free(r1);
    char* r2 = reverseWords("  hello world  ");
    if (strcmp(r2, "world hello") != 0) return 1;
    free(r2);
    char* r3 = reverseWords("a good   example");
    if (strcmp(r3, "example good a") != 0) return 1;
    free(r3);
    return 0;
}"""},
    {"cat": "string", "fn": "implement_strstr", "sig": "int myStrstr(char* haystack, char* needle)",
     "desc": "returns the index of the first occurrence of needle in haystack (or -1 if needle is not present; an empty needle matches at index 0)",
     "code": """int myStrstr(char* haystack, char* needle) {
    int n = (int)strlen(haystack);
    int m = (int)strlen(needle);
    if (m == 0) {
        return 0;
    }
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
    if (myStrstr("hello", "ll") != 2) return 1;
    if (myStrstr("aaaaa", "ba") != -1) return 1;
    if (myStrstr("", "") != 0) return 1;
    if (myStrstr("abc", "c") != 2) return 1;
    if (myStrstr("hello world", "world") != 6) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "is_subsequence", "sig": "bool isSubsequence(char* s, char* t)",
     "desc": "returns true when s is a subsequence of t (the characters of s appear in t in the same order, not necessarily contiguously)",
     "code": """bool isSubsequence(char* s, char* t) {
    int i = 0;
    int ls = (int)strlen(s);
    int lt = (int)strlen(t);
    for (int j = 0; j < lt && i < ls; j++) {
        if (t[j] == s[i]) {
            i++;
        }
    }
    return i == ls;
}""",
     "test": """int main(void) {
    if (!isSubsequence("abc", "ahbgdc")) return 1;
    if (isSubsequence("axc", "ahbgdc")) return 1;
    if (!isSubsequence("", "abc")) return 1;
    if (isSubsequence("abc", "")) return 1;
    return 0;
}"""},
    # ---------------- dp ----------------
    {"cat": "dp", "fn": "length_of_lis", "sig": "int lengthOfLIS(int* nums, int numsSize)",
     "desc": "returns the length of the longest strictly increasing subsequence of nums (O(n^2) DP)",
     "code": """int lengthOfLIS(int* nums, int numsSize) {
    if (numsSize == 0) {
        return 0;
    }
    int* dp = (int*)malloc((size_t)numsSize * sizeof(int));
    int best = 1;
    for (int i = 0; i < numsSize; i++) {
        dp[i] = 1;
        for (int j = 0; j < i; j++) {
            if (nums[j] < nums[i] && dp[j] + 1 > dp[i]) {
                dp[i] = dp[j] + 1;
            }
        }
        if (dp[i] > best) {
            best = dp[i];
        }
    }
    free(dp);
    return best;
}""",
     "test": """int main(void) {
    int a[] = {10, 9, 2, 5, 3, 7, 101, 18};
    if (lengthOfLIS(a, 8) != 4) return 1;
    int b[] = {0, 1, 0, 3, 2, 3};
    if (lengthOfLIS(b, 6) != 4) return 1;
    int c[] = {7, 7, 7};
    if (lengthOfLIS(c, 3) != 1) return 1;
    return 0;
}"""},
    {"cat": "dp", "fn": "decode_ways", "sig": "int numDecodings(char* s)",
     "desc": "returns the number of ways to decode a string of digits into letters where '1'-'9' map to A-I and '10'-'26' map to J-Z (a string starting with '0' or containing an invalid pair decodes in 0 ways)",
     "code": """int numDecodings(char* s) {
    int n = (int)strlen(s);
    if (n == 0 || s[0] == '0') {
        return 0;
    }
    int* dp = (int*)malloc((size_t)(n + 1) * sizeof(int));
    dp[0] = 1;
    dp[1] = 1;
    for (int i = 2; i <= n; i++) {
        dp[i] = 0;
        int one = s[i-1] - '0';
        if (one >= 1) {
            dp[i] += dp[i-1];
        }
        int two = (s[i-2] - '0') * 10 + (s[i-1] - '0');
        if (two >= 10 && two <= 26) {
            dp[i] += dp[i-2];
        }
    }
    int result = dp[n];
    free(dp);
    return result;
}""",
     "test": """int main(void) {
    if (numDecodings("12") != 2) return 1;
    if (numDecodings("226") != 3) return 1;
    if (numDecodings("06") != 0) return 1;
    if (numDecodings("10") != 1) return 1;
    if (numDecodings("100") != 0) return 1;
    if (numDecodings("11106") != 2) return 1;
    return 0;
}"""},
    {"cat": "dp", "fn": "unique_paths_ii", "sig": "int uniquePathsWithObstacles(int** obstacleGrid, int obstacleGridSize, int* colSize)",
     "desc": "returns the number of unique paths from the top-left to the bottom-right of a grid moving only right or down, where cells equal to 1 are obstacles (blocked) and the start or end being blocked yields 0",
     "code": """int uniquePathsWithObstacles(int** obstacleGrid, int obstacleGridSize, int* colSize) {
    int m = obstacleGridSize;
    int n = *colSize;
    if (obstacleGrid[0][0] == 1 || obstacleGrid[m-1][n-1] == 1) {
        return 0;
    }
    int* dp = (int*)malloc((size_t)n * sizeof(int));
    for (int j = 0; j < n; j++) {
        dp[j] = 0;
    }
    dp[0] = 1;
    for (int i = 0; i < m; i++) {
        for (int j = 0; j < n; j++) {
            if (obstacleGrid[i][j] == 1) {
                dp[j] = 0;
            } else if (j > 0) {
                dp[j] += dp[j-1];
            }
        }
    }
    int result = dp[n-1];
    free(dp);
    return result;
}""",
     "test": """int main(void) {
    int r0[] = {0, 0, 0};
    int r1[] = {0, 1, 0};
    int r2[] = {0, 0, 0};
    int* g[3] = {r0, r1, r2};
    int cs = 3;
    if (uniquePathsWithObstacles(g, 3, &cs) != 2) return 1;
    int s0[] = {0, 1};
    int s1[] = {0, 0};
    int* g2[2] = {s0, s1};
    int cs2 = 2;
    if (uniquePathsWithObstacles(g2, 2, &cs2) != 1) return 1;
    int t0[] = {1};
    int* g3[1] = {t0};
    int cs3 = 1;
    if (uniquePathsWithObstacles(g3, 1, &cs3) != 0) return 1;
    return 0;
}"""},
    # ---------------- greedy ----------------
    {"cat": "greedy", "fn": "assign_cookies", "sig": "int findContentChildren(int* g, int gSize, int* s, int sSize)",
     "desc": "returns the maximum number of children that can be made content, where each child i has greed factor g[i] and each cookie j has size s[j]; a child is content when it gets a cookie of size >= its factor (each child gets at most one cookie)",
     "code": """int findContentChildren(int* g, int gSize, int* s, int sSize) {
    for (int i = 1; i < gSize; i++) {
        int key = g[i];
        int j = i - 1;
        while (j >= 0 && g[j] > key) {
            g[j+1] = g[j];
            j--;
        }
        g[j+1] = key;
    }
    for (int i = 1; i < sSize; i++) {
        int key = s[i];
        int j = i - 1;
        while (j >= 0 && s[j] > key) {
            s[j+1] = s[j];
            j--;
        }
        s[j+1] = key;
    }
    int count = 0;
    int i = 0;
    int j = 0;
    while (i < gSize && j < sSize) {
        if (s[j] >= g[i]) {
            count++;
            i++;
        }
        j++;
    }
    return count;
}""",
     "test": """int main(void) {
    int g1[] = {1, 2};
    int s1[] = {1, 2, 3};
    if (findContentChildren(g1, 2, s1, 3) != 2) return 1;
    int g2[] = {1, 2, 3};
    int s2[] = {1, 1};
    if (findContentChildren(g2, 3, s2, 2) != 1) return 1;
    int g3[] = {10, 9, 8, 7};
    int s3[] = {5, 6, 7, 8};
    if (findContentChildren(g3, 4, s3, 4) != 2) return 1;
    return 0;
}"""},
    {"cat": "greedy", "fn": "lemonade_change", "sig": "bool lemonadeChange(int* bills, int billsSize)",
     "desc": "returns true when every customer paying with a 5, 10 or 20 bill can be given correct change for a 5-dollar lemonade, starting with no change (prefer giving a 10+5 over three 5s for a 20)",
     "code": """bool lemonadeChange(int* bills, int billsSize) {
    int five = 0;
    int ten = 0;
    for (int i = 0; i < billsSize; i++) {
        if (bills[i] == 5) {
            five++;
        } else if (bills[i] == 10) {
            if (five < 1) {
                return false;
            }
            five--;
            ten++;
        } else {
            if (ten >= 1 && five >= 1) {
                ten--;
                five--;
            } else if (five >= 3) {
                five -= 3;
            } else {
                return false;
            }
        }
    }
    return true;
}""",
     "test": """int main(void) {
    int a[] = {5, 5, 10, 10, 20};
    if (lemonadeChange(a, 5)) return 1;
    int b[] = {5, 5, 10};
    if (!lemonadeChange(b, 3)) return 1;
    int c[] = {10, 10};
    if (lemonadeChange(c, 2)) return 1;
    int d[] = {5, 5, 5, 10, 20};
    if (!lemonadeChange(d, 5)) return 1;
    return 0;
}"""},
    # ---------------- search ----------------
    {"cat": "search", "fn": "find_peak_element", "sig": "int findPeakElement(int* nums, int numsSize)",
     "desc": "returns an index of a peak element in nums (an element strictly greater than its neighbors, treating out-of-bounds as negative infinity) in O(log n)",
     "code": """int findPeakElement(int* nums, int numsSize) {
    int lo = 0;
    int hi = numsSize - 1;
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] < nums[mid+1]) {
            lo = mid + 1;
        } else {
            hi = mid;
        }
    }
    return lo;
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 3, 1};
    if (findPeakElement(a, 4) != 2) return 1;
    int b[] = {1, 2};
    if (findPeakElement(b, 2) != 1) return 1;
    int c[] = {3, 1};
    if (findPeakElement(c, 2) != 0) return 1;
    return 0;
}"""},
    {"cat": "search", "fn": "capacity_to_ship", "sig": "int shipWithinDays(int* weights, int weightsSize, int days)",
     "desc": "returns the minimum ship capacity (an integer at least the maximum single weight) needed to deliver all packages in order within the given number of days (binary search on the capacity)",
     "code": """int shipWithinDays(int* weights, int weightsSize, int days) {
    int lo = 0;
    int hi = 0;
    for (int i = 0; i < weightsSize; i++) {
        if (weights[i] > lo) {
            lo = weights[i];
        }
        hi += weights[i];
    }
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        int need = 1;
        int cur = 0;
        for (int i = 0; i < weightsSize; i++) {
            if (cur + weights[i] > mid) {
                need++;
                cur = weights[i];
            } else {
                cur += weights[i];
            }
        }
        if (need <= days) {
            hi = mid;
        } else {
            lo = mid + 1;
        }
    }
    return lo;
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10};
    if (shipWithinDays(a, 10, 5) != 15) return 1;
    int b[] = {3, 2, 2, 4, 1, 4};
    if (shipWithinDays(b, 6, 3) != 6) return 1;
    return 0;
}"""},
    # ---------------- stack ----------------
    {"cat": "stack", "fn": "baseball_game", "sig": "int calPoints(char** ops, int opsSize)",
     "desc": "computes the total score of a baseball game from an operations array where an integer records a new score, 'C' removes the previous score, 'D' doubles it and '+' adds the previous two scores",
     "code": """int calPoints(char** ops, int opsSize) {
    int* stack = (int*)malloc((size_t)opsSize * sizeof(int));
    int top = -1;
    for (int i = 0; i < opsSize; i++) {
        char* o = ops[i];
        if (o[0] == '+' && o[1] == 0) {
            top++;
            stack[top] = stack[top-1] + stack[top-2];
        } else if (o[0] == 'D' && o[1] == 0) {
            top++;
            stack[top] = stack[top-1] * 2;
        } else if (o[0] == 'C' && o[1] == 0) {
            top--;
        } else {
            int val = 0;
            int sign = 1;
            int k = 0;
            if (o[0] == '-') {
                sign = -1;
                k = 1;
            }
            for (; o[k] != 0; k++) {
                val = val * 10 + (o[k] - '0');
            }
            top++;
            stack[top] = sign * val;
        }
    }
    int sum = 0;
    for (int i = 0; i <= top; i++) {
        sum += stack[i];
    }
    free(stack);
    return sum;
}""",
     "test": """int main(void) {
    char* a[] = {"5", "2", "C", "D", "+"};
    if (calPoints(a, 5) != 30) return 1;
    char* c[] = {"1", "C"};
    if (calPoints(c, 2) != 0) return 1;
    char* d[] = {"5", "-2", "4", "C", "D", "9", "+", "+"};
    if (calPoints(d, 8) != 27) return 1;
    return 0;
}"""},
    {"cat": "stack", "fn": "backspace_string_compare", "sig": "bool backspaceCompare(char* s, char* t)",
     "desc": "returns true when two strings are equal after applying backspaces ('#' deletes the previous character, if any) to each",
     "code": """bool backspaceCompare(char* s, char* t) {
    int ls = (int)strlen(s);
    int lt = (int)strlen(t);
    char* ps = (char*)malloc((size_t)ls + 1);
    char* pt = (char*)malloc((size_t)lt + 1);
    int ns = 0;
    int nt = 0;
    for (int i = 0; i < ls; i++) {
        if (s[i] == '#') {
            if (ns > 0) {
                ns--;
            }
        } else {
            ps[ns++] = s[i];
        }
    }
    for (int j = 0; j < lt; j++) {
        if (t[j] == '#') {
            if (nt > 0) {
                nt--;
            }
        } else {
            pt[nt++] = t[j];
        }
    }
    bool eq = (ns == nt);
    for (int k = 0; eq && k < ns; k++) {
        if (ps[k] != pt[k]) {
            eq = false;
        }
    }
    free(ps);
    free(pt);
    return eq;
}""",
     "test": """int main(void) {
    if (!backspaceCompare("ab#c", "ad#c")) return 1;
    if (!backspaceCompare("ab##", "c#d#")) return 1;
    if (backspaceCompare("a#c", "b")) return 1;
    if (!backspaceCompare("y#fo##f", "y#f#o##f")) return 1;
    return 0;
}"""},
    # ---------------- matrix ----------------
    {"cat": "matrix", "fn": "set_matrix_zeroes", "sig": "void setZeroes(int** matrix, int matrixSize, int* colSize)",
     "desc": "if an element of the m x n matrix is 0, sets its entire row and column to 0, in place",
     "code": """void setZeroes(int** matrix, int matrixSize, int* colSize) {
    int m = matrixSize;
    int n = *colSize;
    int* rowZero = (int*)malloc((size_t)m * sizeof(int));
    int* colZero = (int*)malloc((size_t)n * sizeof(int));
    for (int i = 0; i < m; i++) {
        rowZero[i] = 0;
    }
    for (int j = 0; j < n; j++) {
        colZero[j] = 0;
    }
    for (int i = 0; i < m; i++) {
        for (int j = 0; j < n; j++) {
            if (matrix[i][j] == 0) {
                rowZero[i] = 1;
                colZero[j] = 1;
            }
        }
    }
    for (int i = 0; i < m; i++) {
        for (int j = 0; j < n; j++) {
            if (rowZero[i] || colZero[j]) {
                matrix[i][j] = 0;
            }
        }
    }
    free(rowZero);
    free(colZero);
}""",
     "test": """int main(void) {
    int r0[] = {0, 1, 2, 0};
    int r1[] = {3, 4, 5, 2};
    int r2[] = {1, 3, 1, 5};
    int* m[3] = {r0, r1, r2};
    int cs = 4;
    setZeroes(m, 3, &cs);
    int e0[] = {0, 0, 0, 0};
    int e1[] = {0, 4, 5, 0};
    int e2[] = {0, 3, 1, 0};
    int* exp[3] = {e0, e1, e2};
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 4; j++)
            if (m[i][j] != exp[i][j]) return 1;
    int s0[] = {1, 1, 1};
    int s1[] = {1, 0, 1};
    int s2[] = {1, 1, 1};
    int* m2[3] = {s0, s1, s2};
    int cs2 = 3;
    setZeroes(m2, 3, &cs2);
    int f0[] = {1, 0, 1};
    int f1[] = {0, 0, 0};
    int f2[] = {1, 0, 1};
    int* exp2[3] = {f0, f1, f2};
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            if (m2[i][j] != exp2[i][j]) return 1;
    return 0;
}"""},
    # ---------------- hash / math ----------------
    {"cat": "hash", "fn": "happy_number", "sig": "bool isHappy(int n)",
     "desc": "returns true when repeatedly replacing n by the sum of the squares of its digits eventually reaches 1 (numbers stuck in a cycle that never reaches 1 are not happy)",
     "code": """bool isHappy(int n) {
    while (n != 1 && n != 4) {
        int sum = 0;
        while (n > 0) {
            int d = n % 10;
            sum += d * d;
            n /= 10;
        }
        n = sum;
    }
    return n == 1;
}""",
     "test": """int main(void) {
    if (!isHappy(19)) return 1;
    if (isHappy(2)) return 1;
    if (!isHappy(1)) return 1;
    if (!isHappy(7)) return 1;
    return 0;
}"""},
    {"cat": "hash", "fn": "contains_nearby_duplicate", "sig": "bool containsNearbyDuplicate(int* nums, int numsSize, int k)",
     "desc": "returns true when the array contains two equal values whose indices differ by at most k",
     "code": """bool containsNearbyDuplicate(int* nums, int numsSize, int k) {
    for (int i = 0; i < numsSize; i++) {
        for (int j = i + 1; j < numsSize && j <= i + k; j++) {
            if (nums[i] == nums[j]) {
                return true;
            }
        }
    }
    return false;
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 3, 1};
    if (!containsNearbyDuplicate(a, 4, 3)) return 1;
    int b[] = {1, 2, 3, 1, 2, 3};
    if (containsNearbyDuplicate(b, 6, 2)) return 1;
    if (!containsNearbyDuplicate(b, 6, 3)) return 1;
    return 0;
}"""},
]