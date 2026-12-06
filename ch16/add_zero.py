from arith import b

# prove n + 0 = n by induction
b.define("add_zero", "Pi n:Nat. Eq Nat (add n 0) n",
         r"""
  \n:Nat. natrec (\k:Nat. Eq Nat (add k 0) k)
    (refl 0)                         -- case k = 0
    (\k:Nat. \ih:Eq Nat (add k 0) k. -- from k to k+1
       cong (\x:Nat. succ x) (add k 0) k ih)
    n""")

# ---- Output ----
# add_zero : Pi n:Nat. Eq Nat (add n 0) n  OK
