from itertools import islice
from search import prove
from stlc import parse_type, show

# the five smallest inhabitants of (A -> A) -> A -> A
ty = parse_type("(A -> A) -> A -> A")
for t in islice(prove(ty, depth=8), 5):
    print(show(t))

# ---- Output ----
# \x:(A -> A). \y:A. y
# \x:(A -> A). \y:A. x y
# \x:(A -> A). \y:A. x (x y)
# \x:(A -> A). \y:A. x (x (x y))
# \x:(A -> A). \y:A. x (x (x (x y)))
