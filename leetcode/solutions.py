#!/usr/bin/env python3
"""LeetCode track. One function per problem, each the lazy correct solution, with an assert-based
self-check at the bottom. Run it: python3 -I leetcode/solutions.py. No framework, no network.

The point is the same as the rest of the dojo: do it yourself first, then compare. These are here so
the benchmark has something to score and so a stuck solve has a reference.
"""
from collections import Counter, OrderedDict


def two_sum(nums, target):
    # One pass, a hash of value -> index. O(n).
    seen = {}
    for i, n in enumerate(nums):
        if target - n in seen:
            return [seen[target - n], i]
        seen[n] = i
    return []


def valid_parentheses(s):
    # Push openers, pop and match on closers. A stack is the whole trick.
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for c in s:
        if c in pairs:
            if not stack or stack.pop() != pairs[c]:
                return False
        else:
            stack.append(c)
    return not stack


def merge_two_lists(a, b):
    # Lists stand in for linked lists here; merge two sorted sequences in one pass.
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i]); i += 1
        else:
            out.append(b[j]); j += 1
    return out + a[i:] + b[j:]


def max_profit(prices):
    # Track the lowest price so far and the best gain against it. One pass.
    low, best = float("inf"), 0
    for p in prices:
        low = min(low, p)
        best = max(best, p - low)
    return best


def contains_duplicate(nums):
    return len(set(nums)) != len(nums)


def group_anagrams(words):
    # Key each word by its sorted letters; anagrams collide on the same key.
    groups = {}
    for w in words:
        groups.setdefault("".join(sorted(w)), []).append(w)
    return sorted(sorted(g) for g in groups.values())


def longest_substring(s):
    # Longest substring without a repeat: a sliding window and the last index of each char.
    last, start, best = {}, 0, 0
    for i, c in enumerate(s):
        if c in last and last[c] >= start:
            start = last[c] + 1
        last[c] = i
        best = max(best, i - start + 1)
    return best


def top_k_frequent(nums, k):
    return [n for n, _ in Counter(nums).most_common(k)]


def trapping_rain_water(height):
    # Two pointers from the ends. Water over a bar is (shorter wall so far) minus its height; the
    # shorter side's running max is known to be the binding wall, so advance from there. One pass.
    l, r, lmax, rmax, water = 0, len(height) - 1, 0, 0, 0
    while l < r:
        if height[l] < height[r]:
            lmax = max(lmax, height[l]); water += lmax - height[l]; l += 1
        else:
            rmax = max(rmax, height[r]); water += rmax - height[r]; r -= 1
    return water


class LRUCache:
    # Least-recently-used cache. An OrderedDict keeps insertion/use order; a hit moves the key to
    # the end, and an overflow pops from the front. get and put are both O(1).
    def __init__(self, capacity):
        self.cap, self.d = capacity, OrderedDict()

    def get(self, key):
        if key not in self.d:
            return -1
        self.d.move_to_end(key)
        return self.d[key]

    def put(self, key, value):
        if key in self.d:
            self.d.move_to_end(key)
        self.d[key] = value
        if len(self.d) > self.cap:
            self.d.popitem(last=False)


def _lru_check():
    c = LRUCache(2)
    c.put(1, 1); c.put(2, 2)
    if c.get(1) != 1: return False      # touches 1, so 2 is now the oldest
    c.put(3, 3)                          # capacity 2: evict 2
    if c.get(2) != -1: return False
    c.put(4, 4)                          # evict 1 (3 was touched last via its put)
    return c.get(1) == -1 and c.get(3) == 3 and c.get(4) == 4


SOLVERS = [
    ("Two Sum", lambda: two_sum([2, 7, 11, 15], 9) == [0, 1] and two_sum([3, 3], 6) == [0, 1]),
    ("Valid Parentheses", lambda: valid_parentheses("()[]{}") and not valid_parentheses("(]")),
    ("Merge Two Sorted Lists", lambda: merge_two_lists([1, 2, 4], [1, 3, 4]) == [1, 1, 2, 3, 4, 4]),
    ("Best Time to Buy/Sell", lambda: max_profit([7, 1, 5, 3, 6, 4]) == 5 and max_profit([7, 6, 5]) == 0),
    ("Contains Duplicate", lambda: contains_duplicate([1, 2, 3, 1]) and not contains_duplicate([1, 2, 3])),
    ("Group Anagrams", lambda: group_anagrams(["eat", "tea", "tan", "ate", "nat", "bat"]) ==
        [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]]),
    ("Longest Substring", lambda: longest_substring("abcabcbb") == 3 and longest_substring("bbbbb") == 1),
    ("Top K Frequent", lambda: sorted(top_k_frequent([1, 1, 1, 2, 2, 3], 2)) == [1, 2]),
    ("Trapping Rain Water (hard)", lambda: trapping_rain_water([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]) == 6 and
        trapping_rain_water([4, 2, 0, 3, 2, 5]) == 9),
    ("LRU Cache (medium)", _lru_check),
]


def run():
    rows = []
    for name, check in SOLVERS:
        try:
            ok = bool(check())
        except Exception:
            ok = False
        rows.append((name, ok))
    return rows


if __name__ == "__main__":
    bad = 0
    for name, ok in run():
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
        bad += not ok
    print(f"\n{len(SOLVERS) - bad}/{len(SOLVERS)} correct")
    raise SystemExit(1 if bad else 0)
