# reordering without looking inside commutes with map
import random


def rev(xs):
    return xs[::-1]


def first2(xs):
    return xs[:2]


def evens(xs):
    return xs[::2]


def sort_(xs):            # looks at the contents
    return sorted(xs)


def g(n):
    return -n


random.seed(0)
for f in [rev, first2, evens, sort_]:
    ok = all(f(list(map(g, xs)))
             == list(map(g, f(xs)))
             for xs in ([random.randint(0, 9)
                         for _ in range(5)]
                        for _ in range(100)))
    verdict = "holds" if ok else "fails"
    print(f"{f.__name__:7}", verdict)

# ---- Output ----
# rev     holds
# first2  holds
# evens   holds
# sort_   fails
