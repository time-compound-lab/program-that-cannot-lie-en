from lam import parse, show, normalize

# pass y to the identity function
normalize(parse(r"(\x. x) y"), trace=True)
print()
# a function that uses its argument twice
normalize(parse(r"(\x. f x x) (g a)"), trace=True)
print()
# returns a function: give only the first argument
normalize(parse(r"(\x y. x) a b"), trace=True)

# ---- Output ----
#   0: (\x. x) y
#   1: y
#
#   0: (\x. f x x) (g a)
#   1: f (g a) (g a)
#
#   0: (\x y. x) a b
#   1: (\y. a) b
#   2: a
