# Do all the typable random terms halt?
import random
from itertools import count
import infer
from lam import Var, Lam, App, normalize, NoNormalForm

random.seed(1)


def gen(depth, scope):
    # generate a random term with no free variables
    r = random.random()
    if scope and (depth == 0 or r < 0.3):
        return Var(random.choice(scope))
    if not scope or r < 0.6:
        x = f"x{len(scope)}"
        return Lam(x, gen(depth - 1, scope + [x]))
    return App(gen(depth - 1, scope), gen(depth - 1, scope))


stats = {"typed": [0, 0], "untyped": [0, 0]}
for _ in range(3000):
    t = gen(7, [])
    try:
        infer.ids = count()
        infer.infer(t, {}, {})
        kind = "typed"
    except TypeError:
        kind = "untyped"
    try:
        normalize(t, limit=2000)
        stats[kind][0] += 1      # halted
    except (NoNormalForm, RecursionError):
        stats[kind][1] += 1      # 2000 steps, no halt

for kind, (ok, ng) in stats.items():
    print(f"{kind:8} halted {ok:5}  no halt {ng:3}")

# ---- Output ----
# typed    halted  1683  no halt   0
# untyped  halted  1315  no halt   2
