from arith import b

# 0 + n = n follows by computation alone
b.define("zero_add", "Pi n:Nat. Eq Nat (add 0 n) n",
         r"\n:Nat. refl n")
# n + 0 = n does not follow by computation alone
b.try_define("add_zero",
             "Pi n:Nat. Eq Nat (add n 0) n",
             r"\n:Nat. refl n")

# ---- Output ----
# zero_add : Pi n:Nat. Eq Nat (add 0 n) n  OK
# add_zero : type error
#   the type of refl n is
#       Eq Nat n n
#     but the expected type is
#       Eq Nat (natrec (\_:Nat. Nat) 0 (\k:Nat. \r:Nat.
#       succ r) n) n
