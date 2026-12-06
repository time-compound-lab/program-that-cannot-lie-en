from lam import parse, show, normalize

# substituting naively would capture y
t = parse(r"(\x y. x) y")
print(show(normalize(t)))

# ---- Output ----
# \y'. y
