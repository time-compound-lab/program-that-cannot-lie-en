# produce a value before referring to itself (guarded)
import sys
from itertools import islice
sys.setrecursionlimit(100)


def nats(n=0):
    yield n                 # first produce one value,
    yield from nats(n + 1)  # then "itself, later"


def bad():
    yield from bad()         # itself, with no value


print(list(islice(nats(), 8)))
try:
    next(bad())
except RecursionError:
    print("RecursionError: bad produces nothing")

# ---- Output ----
# [0, 1, 2, 3, 4, 5, 6, 7]
# RecursionError: bad produces nothing
