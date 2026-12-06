from church import d, to_int

d.define("pair", r"\a b k. k a b")
d.define("fst", r"\p. p (\a b. a)")
d.define("snd", r"\p. p (\a b. b)")
# shift (previous value, current value) by one
d.define("shift", r"\p. pair (snd p) (succ (snd p))")
d.define("pred",
         r"\n. fst (n shift (pair zero zero))")

for k in range(5):
    src = "pred " + "(succ " * k + "zero" + ")" * k
    print(k, "->", to_int(d.term(src)))

# ---- Output ----
# 0 -> 0
# 1 -> 0
# 2 -> 1
# 3 -> 2
# 4 -> 3
