from g4ip import provable
from search import countermodel
from stlc import parse_type, Arrow, Void

print("Formula                    Int.  Cl.   ~~")
for src in ["A + ~A", "~~A -> A", "A -> ~~A",
            "((A -> B) -> A) -> A",
            "~(A + B) -> ~A * ~B",
            "~(A * B) -> ~A + ~B",
            "~A + ~B -> ~(A * B)", "~~~A -> ~A",
            "(A -> B) + (B -> A)"]:
    ty = parse_type(src)
    nn = Arrow(Arrow(ty, Void()), Void())   # ~~(ty)
    marks = ["o" if b else "x" for b in
             (provable(ty), countermodel(ty) is None,
              provable(nn))]
    print(f"{src:26} " + "     ".join(marks))

# ---- Output ----
# Formula                    Int.  Cl.   ~~
# A + ~A                     x     o     o
# ~~A -> A                   x     o     o
# A -> ~~A                   o     o     o
# ((A -> B) -> A) -> A       x     o     o
# ~(A + B) -> ~A * ~B        o     o     o
# ~(A * B) -> ~A + ~B        x     o     o
# ~A + ~B -> ~(A * B)        o     o     o
# ~~~A -> ~A                 o     o     o
# (A -> B) + (B -> A)        x     o     o
