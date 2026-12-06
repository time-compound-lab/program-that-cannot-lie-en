# a spreadsheet: each cell reads the finished sheet
import sys
sys.setrecursionlimit(100)


def loeb(cells):
    memo = {}

    class Sheet:
        def __getitem__(self, i):
            if i not in memo:
                memo[i] = cells[i](self)
            return memo[i]
    sheet = Sheet()
    return [sheet[i] for i in range(len(cells))]


print(loeb([lambda s: 10,
            lambda s: s[0] * 2,
            lambda s: s[0] + s[1],
            lambda s: sum(s[i] for i in range(3))]))
try:
    loeb([lambda s: s[0] + 1])      # refers to itself
except RecursionError:
    print("RecursionError: circular reference")

# ---- Output ----
# [10, 20, 30, 60]
# RecursionError: circular reference
