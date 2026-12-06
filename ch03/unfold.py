from lam import parse, step, show

# reduce Y g for just three steps
t = parse(r"(\f. (\x. f (x x)) (\x. f (x x))) g")
for n in range(4):
    print(n, show(t))
    t = step(t)

# ---- Output ----
# 0 (\f. (\x. f (x x)) (\x. f (x x))) g
# 1 (\x. g (x x)) (\x. g (x x))
# 2 g ((\x. g (x x)) (\x. g (x x)))
# 3 g (g ((\x. g (x x)) (\x. g (x x))))
