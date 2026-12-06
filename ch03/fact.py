from lam import normalize
from church import d, to_int

d.define("true", r"\a b. a")
d.define("false", r"\a b. b")
d.define("iszero", r"\n. n (\k. false) true")
d.define("pair", r"\a b k. k a b")
d.define("shift",
         r"\p. p (\a b. pair b (succ b))")
d.define("pred",
         r"\n. n shift (pair zero zero) (\a b. a)")
d.define("Y", r"\f. (\x. f (x x)) (\x. f (x x))")
d.define("fact", r"""Y (\r n. (iszero n) one
                        (mul n (r (pred n))))""")

for k in range(5):
    src = "fact " + "(succ " * k + "zero" + ")" * k
    print(f"fact {k} = {to_int(d.term(src), 10**6)}")

# ---- Output ----
# fact 0 = 1
# fact 1 = 1
# fact 2 = 2
# fact 3 = 6
# fact 4 = 24
