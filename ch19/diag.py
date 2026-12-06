# a language that always halts: x, numbers, +, *
from itertools import count, product

ATOMS = ["x", "1", "2"]


def programs():
    # list every expression, shortest first
    for size in count(1):
        yield from build(size)


def build(size):
    if size == 1:
        yield from ATOMS
        return
    for left in range(1, size - 1):
        for a, b in product(build(left),
                            build(size - 1 - left)):
            for op in "+*":
                yield f"({a} {op} {b})"


def run(prog, x):
    # an interpreter for the language (in Python)
    return eval(prog, {"x": x})


progs = []
for p in programs():
    progs.append(p)
    if len(progs) == 2000:
        break


def diag(n):
    # run program number n on input n, and add 1
    return run(progs[n], n) + 1


# diag differs from every program k on input k
for k in [0, 1, 5, 100, 1999]:
    print(k, progs[k], run(progs[k], k), diag(k))
print(all(diag(k) != run(progs[k], k)
          for k in range(len(progs))))

# ---- Output ----
# 0 x 0 1
# 1 1 1 2
# 5 (x + 1) 6 7
# 100 (2 * (x * 1)) 200 201
# 1999 ((2 + x) + (2 * 2)) 2005 2006
# True
