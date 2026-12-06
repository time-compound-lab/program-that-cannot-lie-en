from lam import Defs, normalize, show

d = Defs()
d.define("K", r"\x y. x")
d.define("S", r"\x y z. x z (y z)")
for src in ["S K K a",
            "S (K (S (S (K S) K))) K f g a"]:
    nf = normalize(d.term(src))
    print(f"{src:30} => {show(nf)}")

# ---- Output ----
# S K K a                        => a
# S (K (S (S (K S) K))) K f g a  => g (f a)
