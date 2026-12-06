from dep import Book

b = Book()
b.define("add", "Nat -> Nat -> Nat", r"""
  \m:Nat. \n:Nat.
    natrec (\_:Nat. Nat) n
           (\k:Nat. \r:Nat. succ r) m""")
# a proof of "some n has n + n = 4": 2, and a check
b.define("two_exists",
         "Sigma n:Nat. Eq Nat (add n n) 4",
         "(2, refl 4)")
print(b.eval("fst two_exists"))
b.try_define("bad", "Sigma n:Nat. Eq Nat (add n n) 4",
             "(3, refl 4)")

# ---- Output ----
# add : Nat -> Nat -> Nat  OK
# two_exists : Sigma n:Nat. Eq Nat (add n n) 4  OK
# 2
# bad : type error
#   the type of refl 4 is
#       Eq Nat 4 4
#     but the expected type is
#       Eq Nat 6 4
