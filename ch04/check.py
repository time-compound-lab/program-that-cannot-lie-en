from stlc import check

check(r"\x:A. x")
check(r"\x:A. \y:B. x")
check(r"\f:A -> B. \x:A. f x")
check(r"\x:A. x x")
check(r"\f:A -> B. \y:B. f y")
check("f (g x)",
      {"f": "B -> C", "g": "A -> B", "x": "A"})

# ---- Output ----
# \x:A. x
#   : A -> A
# \x:A. \y:B. x
#   : A -> B -> A
# \f:(A -> B). \x:A. f x
#   : (A -> B) -> A -> B
# \x:A. x x
#   type error: x is not a function
# \f:(A -> B). \y:B. f y
#   type error: f expects A, but y has B
# f (g x)
#   : C
