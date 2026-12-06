from dep import Book

b = Book()
# natrec's s receives the step k, so pred is easy
b.define("pred", "Nat -> Nat",
         r"\n:Nat. natrec (\_:Nat. Nat) 0 (\k:Nat. \r:Nat. k) n")
print(b.eval("pred 5"), b.eval("pred 0"))

# ---- Output ----
# pred : Nat -> Nat  OK
# 4 0
