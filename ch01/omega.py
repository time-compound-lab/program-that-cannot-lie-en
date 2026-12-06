from lam import parse, normalize, NoNormalForm

omega = parse(r"(\x. x x) (\x. x x)")
try:
    normalize(omega, limit=5, trace=True)
except NoNormalForm as e:
    print("does not halt:", e)

# ---- Output ----
#   0: (\x. x x) (\x. x x)
#   1: (\x. x x) (\x. x x)
#   2: (\x. x x) (\x. x x)
#   3: (\x. x x) (\x. x x)
#   4: (\x. x x) (\x. x x)
# does not halt: does not halt in 5 steps
