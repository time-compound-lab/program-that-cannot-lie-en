from lam import Defs, normalize, show

d = Defs()
d.define("true", r"\a b. a")
d.define("false", r"\a b. b")
d.define("if", r"\c t e. c t e")
d.define("not", r"\c. c false true")
d.define("and", r"\p q. p q false")
d.define("pair", r"\a b k. k a b")
d.define("fst", r"\p. p true")
d.define("snd", r"\p. p false")

for src in ["if true yes no", "if (not true) yes no",
            "and true false", "fst (pair A B)",
            "snd (pair A B)"]:
    nf = normalize(d.term(src))
    print(f"{src:22} => {show(nf)}")

# ---- Output ----
# if true yes no         => yes
# if (not true) yes no   => no
# and true false         => \a b. b
# fst (pair A B)         => A
# snd (pair A B)         => B
