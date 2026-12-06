import sys
sys.setrecursionlimit(200)

# The textbook Y, written in Python
Y = lambda f: (lambda x: f(x(x)))(lambda x: f(x(x)))
fact_step = lambda r: lambda n: (
    1 if n == 0 else n * r(n - 1))
try:
    Y(fact_step)
except RecursionError:
    print("RecursionError: "
          "Y(fact_step) never returns")

# wrap x(x) as lambda v: x(x)(v) so it waits
Z = lambda f: (lambda x: f(lambda v: x(x)(v)))(
              lambda x: f(lambda v: x(x)(v)))
fact = Z(fact_step)
print([fact(n) for n in range(8)])

# ---- Output ----
# RecursionError: Y(fact_step) never returns
# [1, 1, 2, 6, 24, 120, 720, 5040]
