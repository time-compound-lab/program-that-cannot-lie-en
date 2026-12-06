from dep import Book

b = Book()
# Tuple n = n naturals (Nat * (Nat * ... * Unit))
b.define("Tuple", "Nat -> Type0", r"""
  \n:Nat. natrec (\_:Nat. Type0) Unit
                 (\k:Nat. \T:Type0. Nat * T) n""")
print(b.eval("Tuple 3"))
# a tuple of length n; the return type depends on n
b.define("zeros", "Pi n:Nat. Tuple n", r"""
  \n:Nat. natrec Tuple tt
                 (\k:Nat. \r:Tuple k. (0, r)) n""")
print(b.eval("zeros 3"))
# only a tuple of length at least 1 has a head
b.define("head", "Pi n:Nat. Tuple (succ n) -> Nat",
         r"\n:Nat. \t:Tuple (succ n). fst t")
print(b.eval("head 2 (zeros 3)"))
b.try_define("head0", "Tuple 0 -> Nat",
             r"\t:Tuple 0. fst t")

# ---- Output ----
# Tuple : Nat -> Type0  OK
# Nat * (Nat * (Nat * Unit))
# zeros : Pi n:Nat. Tuple n  OK
# (0, (0, (0, tt)))
# head : Pi n:Nat. Tuple (succ n) -> Nat  OK
# 0
# head0 : type error
#   expected a pair: Unit
