from itertools import count
import infer
from lam import parse

for src in [r"\x. x", r"\f x. f (f x)",
            r"\f g x. g (f x)", r"\x. x x",
            r"\f. (\x. f (x x)) (\x. f (x x))"]:
    infer.ids, sub = count(), {}
    print(src)
    try:
        ty = infer.infer(parse(src), {}, sub)
        ty = infer.resolve(ty, sub)
        print("  :", infer.show(ty))
    except TypeError as e:
        print("  untyped:", e)

# ---- Output ----
# \x. x
#   : t0 -> t0
# \f x. f (f x)
#   : (t3 -> t3) -> t3 -> t3
# \f g x. g (f x)
#   : (t2 -> t3) -> (t3 -> t4) -> t2 -> t4
# \x. x x
#   untyped: t0 = t0 -> t1: unsolvable
# \f. (\x. f (x x)) (\x. f (x x))
#   untyped: t1 = t1 -> t2: unsolvable
