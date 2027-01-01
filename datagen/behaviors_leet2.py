# Behavior pool extension, LeetCode batch 2: more array/string/math/dp/greedy/search.
# Same gated format as behaviors_leet.py. Null chars written as 0 (char 0 == '\0')
# to stay escaping-clean; strlen always cast to int to avoid sign-compare warnings;
# char indexing cast to unsigned char. All fn names distinct from batch 1 + the pool.

BEHAVIORS = [
    # ---------------- array ----------------
    {"cat": "array", "fn": "merge_sorted_array", "sig": "void merge(int* nums1, int m, int* nums2, int n)",
     "desc": "merges nums2 (n sorted elements) into nums1 (m sorted elements) in place; nums1 has m+n total slots with the last n unused, and the result occupies the first m+n positions of nums1 in sorted order",
     "code": """void merge(int* nums1, int m, int* nums2, int n) {
    int i = m - 1;
    int j = n - 1;
    int k = m + n - 1;
    while (i >= 0 && j >= 0) {
        if (nums1[i] > nums2[j]) {
            nums1[k] = nums1[i];
            i--;
        } else {
            nums1[k] = nums2[j];
            j--;
        }
        k--;
    }
    while (j >= 0) {
        nums1[k] = nums2[j];
        j--;
        k--;
    }
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 3, 0, 0, 0};
    int b[] = {2, 5, 6};
    merge(a, 3, b, 3);
    int exp[] = {1, 2, 2, 3, 5, 6};
    for (int i = 0; i < 6; i++) if (a[i] != exp[i]) return 1;
    int c[] = {1};
    merge(c, 1, c, 0);
    if (c[0] != 1) return 1;
    int d[] = {0};
    int e[] = {1};
    merge(d, 0, e, 1);
    if (d[0] != 1) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "sort_colors", "sig": "void sortColors(int* nums, int numsSize)",
     "desc": "sorts an array containing only the values 0, 1 and 2 in place (Dutch national flag, one pass, no counting sort)",
     "code": """void sortColors(int* nums, int numsSize) {
    int lo = 0;
    int mid = 0;
    int hi = numsSize - 1;
    while (mid <= hi) {
        if (nums[mid] == 0) {
            int t = nums[lo];
            nums[lo] = nums[mid];
            nums[mid] = t;
            lo++;
            mid++;
        } else if (nums[mid] == 1) {
            mid++;
        } else {
            int t = nums[mid];
            nums[mid] = nums[hi];
            nums[hi] = t;
            hi--;
        }
    }
}""",
     "test": """int main(void) {
    int a[] = {2, 0, 2, 1, 1, 0};
    sortColors(a, 6);
    int exp[] = {0, 0, 1, 1, 2, 2};
    for (int i = 0; i < 6; i++) if (a[i] != exp[i]) return 1;
    int b[] = {2, 0, 1};
    sortColors(b, 3);
    int exp2[] = {0, 1, 2};
    for (int i = 0; i < 3; i++) if (b[i] != exp2[i]) return 1;
    int c[] = {0};
    sortColors(c, 1);
    if (c[0] != 0) return 1;
    int d[] = {1, 2, 0};
    sortColors(d, 3);
    if (d[0] != 0 || d[1] != 1 || d[2] != 2) return 1;
    return 0;
}"""},
    {"cat": "array", "fn": "product_except_self", "sig": "int* productExceptSelf(int* nums, int numsSize)",
     "desc": "returns a newly malloc'd array where each element is the product of all elements of nums except itself (division is not allowed); the caller frees the returned array",
     "code": """int* productExceptSelf(int* nums, int numsSize) {
    int* res = (int*)malloc((size_t)numsSize * sizeof(int));
    int prefix = 1;
    for (int i = 0; i < numsSize; i++) {
        res[i] = prefix;
        prefix *= nums[i];
    }
    int suffix = 1;
    for (int i = numsSize - 1; i >= 0; i--) {
        res[i] *= suffix;
        suffix *= nums[i];
    }
    return res;
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 3, 4};
    int* r = productExceptSelf(a, 4);
    int exp[] = {24, 12, 8, 6};
    for (int i = 0; i < 4; i++) if (r[i] != exp[i]) return 1;
    free(r);
    int b[] = {-1, 1, 0, -3, 3};
    int* r2 = productExceptSelf(b, 5);
    int exp2[] = {0, 0, 9, 0, 0};
    for (int i = 0; i < 5; i++) if (r2[i] != exp2[i]) return 1;
    free(r2);
    return 0;
}"""},
    {"cat": "array", "fn": "plus_one", "sig": "int* plusOne(int* digits, int digitsSize, int* returnSize)",
     "desc": "adds one to a non-negative integer represented by an array of digits (most significant first); returns the resulting digit array and sets *returnSize to its length; when every digit is 9 the result gains a leading 1 and a new array is malloc'd, otherwise the input array is reused and returned",
     "code": """int* plusOne(int* digits, int digitsSize, int* returnSize) {
    for (int i = digitsSize - 1; i >= 0; i--) {
        if (digits[i] != 9) {
            digits[i]++;
            *returnSize = digitsSize;
            return digits;
        }
        digits[i] = 0;
    }
    int* res = (int*)malloc((size_t)(digitsSize + 1) * sizeof(int));
    res[0] = 1;
    for (int i = 1; i <= digitsSize; i++) {
        res[i] = 0;
    }
    *returnSize = digitsSize + 1;
    return res;
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 3};
    int rs = 0;
    int* r = plusOne(a, 3, &rs);
    if (rs != 3) return 1;
    int exp[] = {1, 2, 4};
    for (int i = 0; i < 3; i++) if (r[i] != exp[i]) return 1;
    int b[] = {4, 3, 2, 1};
    int* r2 = plusOne(b, 4, &rs);
    if (rs != 4) return 1;
    int exp2[] = {4, 3, 2, 2};
    for (int i = 0; i < 4; i++) if (r2[i] != exp2[i]) return 1;
    int c[] = {1, 2, 9};
    int* r3 = plusOne(c, 3, &rs);
    if (rs != 3) return 1;
    int exp3[] = {1, 3, 0};
    for (int i = 0; i < 3; i++) if (r3[i] != exp3[i]) return 1;
    int d[] = {9, 9, 9};
    int* r4 = plusOne(d, 3, &rs);
    if (rs != 4) return 1;
    int exp4[] = {1, 0, 0, 0};
    for (int i = 0; i < 4; i++) if (r4[i] != exp4[i]) return 1;
    free(r4);
    return 0;
}"""},
    # ---------------- string / hash ----------------
    {"cat": "string", "fn": "valid_anagram", "sig": "bool isAnagram(char* s, char* t)",
     "desc": "returns true when t is an anagram of s (same characters with the same counts, order irrelevant); strings of different lengths are never anagrams",
     "code": """bool isAnagram(char* s, char* t) {
    int ls = (int)strlen(s);
    int lt = (int)strlen(t);
    if (ls != lt) {
        return false;
    }
    int counts[256] = {0};
    for (int i = 0; i < ls; i++) {
        counts[(unsigned char)s[i]]++;
    }
    for (int i = 0; i < lt; i++) {
        counts[(unsigned char)t[i]]--;
    }
    for (int i = 0; i < 256; i++) {
        if (counts[i] != 0) {
            return false;
        }
    }
    return true;
}""",
     "test": """int main(void) {
    if (!isAnagram("anagram", "nagaram")) return 1;
    if (isAnagram("rat", "car")) return 1;
    if (!isAnagram("", "")) return 1;
    if (isAnagram("a", "ab")) return 1;
    if (!isAnagram("ab", "ba")) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "isomorphic_strings", "sig": "bool isIsomorphic(char* s, char* t)",
     "desc": "returns true when the characters of s and t can be placed in a consistent one-to-one mapping (each character of s always maps to the same character of t and vice versa); the mapping need not be order-preserving",
     "code": """bool isIsomorphic(char* s, char* t) {
    int ls = (int)strlen(s);
    int lt = (int)strlen(t);
    if (ls != lt) {
        return false;
    }
    int s2t[256] = {0};
    int t2s[256] = {0};
    for (int i = 0; i < ls; i++) {
        unsigned char a = (unsigned char)s[i];
        unsigned char b = (unsigned char)t[i];
        if (s2t[a] == 0 && t2s[b] == 0) {
            s2t[a] = b + 1;
            t2s[b] = a + 1;
        } else if (s2t[a] != b + 1 || t2s[b] != a + 1) {
            return false;
        }
    }
    return true;
}""",
     "test": """int main(void) {
    if (!isIsomorphic("egg", "add")) return 1;
    if (isIsomorphic("foo", "bar")) return 1;
    if (!isIsomorphic("paper", "title")) return 1;
    if (!isIsomorphic("ab", "ba")) return 1;
    if (isIsomorphic("aa", "ab")) return 1;
    if (!isIsomorphic("", "")) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "first_unique_char", "sig": "int firstUniqChar(char* s)",
     "desc": "returns the index of the first non-repeating character in s, or -1 if every character repeats",
     "code": """int firstUniqChar(char* s) {
    int counts[256] = {0};
    int len = (int)strlen(s);
    for (int i = 0; i < len; i++) {
        counts[(unsigned char)s[i]]++;
    }
    for (int i = 0; i < len; i++) {
        if (counts[(unsigned char)s[i]] == 1) {
            return i;
        }
    }
    return -1;
}""",
     "test": """int main(void) {
    if (firstUniqChar("leetcode") != 0) return 1;
    if (firstUniqChar("loveleetcode") != 2) return 1;
    if (firstUniqChar("aabb") != -1) return 1;
    if (firstUniqChar("z") != 0) return 1;
    return 0;
}"""},
    {"cat": "string", "fn": "longest_common_prefix", "sig": "char* longestCommonPrefix(char** strs, int strsSize)",
     "desc": "returns the longest common prefix string among an array of strs as a newly malloc'd string (the caller frees it); returns an empty string when there is no common prefix or the array is empty",
     "code": """char* longestCommonPrefix(char** strs, int strsSize) {
    if (strsSize == 0) {
        char* e = (char*)malloc(1);
        e[0] = 0;
        return e;
    }
    int minlen = (int)strlen(strs[0]);
    for (int i = 1; i < strsSize; i++) {
        int l = (int)strlen(strs[i]);
        if (l < minlen) {
            minlen = l;
        }
    }
    int p = 0;
    while (p < minlen) {
        char c = strs[0][p];
        int allmatch = 1;
        for (int i = 1; i < strsSize; i++) {
            if (strs[i][p] != c) {
                allmatch = 0;
                break;
            }
        }
        if (!allmatch) {
            break;
        }
        p++;
    }
    char* res = (char*)malloc((size_t)p + 1);
    for (int i = 0; i < p; i++) {
        res[i] = strs[0][i];
    }
    res[p] = 0;
    return res;
}""",
     "test": """int main(void) {
    char* s1[] = {"flower", "flow", "flight"};
    char* r1 = longestCommonPrefix(s1, 3);
    if (strcmp(r1, "fl") != 0) return 1;
    free(r1);
    char* s2[] = {"dog", "racecar", "car"};
    char* r2 = longestCommonPrefix(s2, 3);
    if (strcmp(r2, "") != 0) return 1;
    free(r2);
    char* s3[] = {"interspecies", "interstellar", "interstate"};
    char* r3 = longestCommonPrefix(s3, 3);
    if (strcmp(r3, "inters") != 0) return 1;
    free(r3);
    char* s4[] = {"a"};
    char* r4 = longestCommonPrefix(s4, 1);
    if (strcmp(r4, "a") != 0) return 1;
    free(r4);
    return 0;
}"""},
    # ---------------- math ----------------
    {"cat": "math", "fn": "roman_to_integer", "sig": "int romanToInt(char* s)",
     "desc": "converts a roman numeral to an integer; when a smaller-value symbol appears before a larger one it is subtracted (IV=4, IX=9, XL=40, CD=400, etc.), otherwise values are added",
     "code": """int romanToInt(char* s) {
    int val[256] = {0};
    val['I'] = 1;
    val['V'] = 5;
    val['X'] = 10;
    val['L'] = 50;
    val['C'] = 100;
    val['D'] = 500;
    val['M'] = 1000;
    int len = (int)strlen(s);
    int total = 0;
    for (int i = 0; i < len; i++) {
        int v = val[(unsigned char)s[i]];
        int next = (i + 1 < len) ? val[(unsigned char)s[i + 1]] : 0;
        if (v < next) {
            total -= v;
        } else {
            total += v;
        }
    }
    return total;
}""",
     "test": """int main(void) {
    if (romanToInt("III") != 3) return 1;
    if (romanToInt("IV") != 4) return 1;
    if (romanToInt("IX") != 9) return 1;
    if (romanToInt("LVIII") != 58) return 1;
    if (romanToInt("MCMXCIV") != 1994) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "integer_to_roman", "sig": "char* intToRoman(int num)",
     "desc": "converts an integer in the range 1 to 3999 to a roman numeral as a newly malloc'd string (the caller frees it), using greedy subtraction with the six-step subtractive forms (CM, CD, XC, XL, IX, IV)",
     "code": """char* intToRoman(int num) {
    const int vals[] = {1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1};
    const char* syms[] = {"M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"};
    char* res = (char*)malloc(20);
    int p = 0;
    for (int i = 0; i < 13; i++) {
        while (num >= vals[i]) {
            const char* s = syms[i];
            while (*s != 0) {
                res[p] = *s;
                p++;
                s++;
            }
            num -= vals[i];
        }
    }
    res[p] = 0;
    return res;
}""",
     "test": """int main(void) {
    char* r1 = intToRoman(3749);
    if (strcmp(r1, "MMMDCCXLIX") != 0) return 1;
    free(r1);
    char* r2 = intToRoman(58);
    if (strcmp(r2, "LVIII") != 0) return 1;
    free(r2);
    char* r3 = intToRoman(1994);
    if (strcmp(r3, "MCMXCIV") != 0) return 1;
    free(r3);
    char* r4 = intToRoman(3999);
    if (strcmp(r4, "MMMCMXCIX") != 0) return 1;
    free(r4);
    return 0;
}"""},
    {"cat": "math", "fn": "happy_number", "sig": "bool isHappy(int n)",
     "desc": "returns true when n is a happy number: repeatedly replacing it by the sum of the squares of its digits eventually reaches 1 (otherwise it loops in a cycle that includes 4 and the function returns false)",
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
    if (isHappy(4)) return 1;
    return 0;
}"""},
    {"cat": "math", "fn": "add_binary", "sig": "char* addBinary(char* a, char* b)",
     "desc": "adds two binary strings (each a sequence of '0' and '1', most significant first) and returns the sum as a newly malloc'd binary string (the caller frees it)",
     "code": """char* addBinary(char* a, char* b) {
    int i = (int)strlen(a) - 1;
    int j = (int)strlen(b) - 1;
    int carry = 0;
    int n = (i > j ? i : j) + 2;
    char* res = (char*)malloc((size_t)n + 1);
    int p = 0;
    while (i >= 0 || j >= 0 || carry) {
        int sum = carry;
        if (i >= 0) {
            sum += a[i] - '0';
            i--;
        }
        if (j >= 0) {
            sum += b[j] - '0';
            j--;
        }
        res[p] = (char)(sum % 2) + '0';
        p++;
        carry = sum / 2;
    }
    for (int l = 0, r = p - 1; l < r; l++, r--) {
        char t = res[l];
        res[l] = res[r];
        res[r] = t;
    }
    res[p] = 0;
    return res;
}""",
     "test": """int main(void) {
    char* r1 = addBinary("11", "1");
    if (strcmp(r1, "100") != 0) return 1;
    free(r1);
    char* r2 = addBinary("1010", "1011");
    if (strcmp(r2, "10101") != 0) return 1;
    free(r2);
    char* r3 = addBinary("0", "0");
    if (strcmp(r3, "0") != 0) return 1;
    free(r3);
    char* r4 = addBinary("1", "1");
    if (strcmp(r4, "10") != 0) return 1;
    free(r4);
    return 0;
}"""},
    {"cat": "math", "fn": "my_sqrt", "sig": "int mySqrt(int x)",
     "desc": "returns the integer part of the square root of x (for non-negative x), computed without a floating-point square root; the result r satisfies r*r <= x < (r+1)*(r+1)",
     "code": """int mySqrt(int x) {
    if (x < 2) {
        return x;
    }
    int lo = 1;
    int hi = x / 2;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        long long sq = (long long)mid * mid;
        if (sq == x) {
            return mid;
        }
        if (sq < x) {
            lo = mid + 1;
        } else {
            hi = mid - 1;
        }
    }
    return hi;
}""",
     "test": """int main(void) {
    if (mySqrt(4) != 2) return 1;
    if (mySqrt(8) != 2) return 1;
    if (mySqrt(0) != 0) return 1;
    if (mySqrt(1) != 1) return 1;
    if (mySqrt(2147483647) != 46340) return 1;
    if (mySqrt(2147395600) != 46340) return 1;
    return 0;
}"""},
    # ---------------- binary search ----------------
    {"cat": "search", "fn": "search_insert", "sig": "int searchInsert(int* nums, int numsSize, int target)",
     "desc": "returns the index of target in the sorted array nums, or the index where it would be inserted to keep the array sorted (so the result is in the range 0..numsSize)",
     "code": """int searchInsert(int* nums, int numsSize, int target) {
    int lo = 0;
    int hi = numsSize;
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (nums[mid] < target) {
            lo = mid + 1;
        } else {
            hi = mid;
        }
    }
    return lo;
}""",
     "test": """int main(void) {
    int a[] = {1, 3, 5, 6};
    if (searchInsert(a, 4, 5) != 2) return 1;
    if (searchInsert(a, 4, 2) != 1) return 1;
    if (searchInsert(a, 4, 7) != 4) return 1;
    if (searchInsert(a, 4, 0) != 0) return 1;
    int b[] = {1};
    if (searchInsert(b, 1, 5) != 1) return 1;
    if (searchInsert(b, 1, 0) != 0) return 1;
    return 0;
}"""},
    # ---------------- dp / greedy ----------------
    {"cat": "dp", "fn": "house_robber", "sig": "int rob(int* nums, int numsSize)",
     "desc": "returns the maximum amount that can be robbed from houses arranged in a line (nums[i] is the cash in house i) without robbing two adjacent houses",
     "code": """int rob(int* nums, int numsSize) {
    int prev2 = 0;
    int prev1 = 0;
    for (int i = 0; i < numsSize; i++) {
        int take = prev2 + nums[i];
        int cur = prev1 > take ? prev1 : take;
        prev2 = prev1;
        prev1 = cur;
    }
    return prev1;
}""",
     "test": """int main(void) {
    int a[] = {1, 2, 3, 1};
    if (rob(a, 4) != 4) return 1;
    int b[] = {2, 7, 9, 3, 1};
    if (rob(b, 5) != 12) return 1;
    int c[] = {5};
    if (rob(c, 1) != 5) return 1;
    int d[] = {2, 1};
    if (rob(d, 2) != 2) return 1;
    return 0;
}"""},
    {"cat": "greedy", "fn": "jump_game", "sig": "bool canJump(int* nums, int numsSize)",
     "desc": "returns true when you can reach the last index of nums starting from index 0, where nums[i] is the maximum jump length from index i (greedy farthest-reach)",
     "code": """bool canJump(int* nums, int numsSize) {
    int reach = 0;
    for (int i = 0; i < numsSize; i++) {
        if (i > reach) {
            return false;
        }
        int r = i + nums[i];
        if (r > reach) {
            reach = r;
        }
    }
    return true;
}""",
     "test": """int main(void) {
    int a[] = {2, 3, 1, 1, 4};
    if (!canJump(a, 5)) return 1;
    int b[] = {3, 2, 1, 0, 4};
    if (canJump(b, 5)) return 1;
    int c[] = {0};
    if (!canJump(c, 1)) return 1;
    return 0;
}"""},
]