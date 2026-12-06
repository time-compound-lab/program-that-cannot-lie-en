from lam import normalize, show
from church import d, to_int


def run(src):
    print(f"{src:18} => {to_int(d.term(src))}")


run("succ two")
run("add two two")
run("mul two (succ two)")
print(show(normalize(d.term("add two one"))))

# ---- Output ----
# succ two           => 3
# add two two        => 4
# mul two (succ two) => 6
# \f x. f (f (f x))
