from dep import Book

b = Book()
b.assume("P", "Nat -> Type0")
b.assume("R", "Nat -> Nat -> Type0")
# for all x, (P x implies some y satisfies P)
b.define("witness",
         "Pi x:Nat. P x -> Sigma y:Nat. P y",
         r"\x:Nat. \px:P x. (x, px)")
# if some x is R to all y, every y has an R-related x
b.define("swap", r"""(Sigma x:Nat. Pi y:Nat. R x y)
                   -> Pi y:Nat. Sigma x:Nat. R x y""",
         r"""\h:(Sigma x:Nat. Pi y:Nat. R x y).
             \y:Nat. (fst h, snd h y)""")

# ---- Output ----
# witness : Pi x:Nat. P x -> Sigma y:Nat. P y  OK
# swap : (Sigma x:Nat. Pi y:Nat. R x y) -> Pi y:Nat.
#     Sigma x:Nat. R x y  OK
