from search import find
from stlc import show

for src in ["A -> A",
            "A -> B -> A",
            "(A -> B) -> (B -> C) -> A -> C",
            "(A -> B -> C) -> B -> A -> C",
            "(A -> A) -> A -> A",
            "A -> B",
            "((A -> B) -> A) -> A"]:
    t = find(src)
    print(src)
    print("  =>", show(t) if t else "not found")

# ---- Output ----
# A -> A
#   => \x:A. x
# A -> B -> A
#   => \x:A. \y:B. x
# (A -> B) -> (B -> C) -> A -> C
#   => \x:(A -> B). \y:(B -> C). \z:A. y (x z)
# (A -> B -> C) -> B -> A -> C
#   => \x:(A -> B -> C). \y:B. \z:A. x z y
# (A -> A) -> A -> A
#   => \x:(A -> A). \y:A. y
# A -> B
#   => not found
# ((A -> B) -> A) -> A
#   => not found
