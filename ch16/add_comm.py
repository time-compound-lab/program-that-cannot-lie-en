from arith import b

b.define("add_zero", "Pi n:Nat. Eq Nat (add n 0) n",
         r"""
  \n:Nat. natrec (\k:Nat. Eq Nat (add k 0) k)
    (refl 0)
    (\k:Nat. \ih:Eq Nat (add k 0) k.
       cong (\x:Nat. succ x) (add k 0) k ih)
    n""")
# m + (n+1) = (m + n) + 1
b.define("add_succ", r"""Pi m:Nat. Pi n:Nat.
          Eq Nat (add m (succ n))
                 (succ (add m n))""", r"""
  \m:Nat. \n:Nat.
    natrec (\k:Nat. Eq Nat (add k (succ n))
                           (succ (add k n)))
      (refl (succ n))
      (\k:Nat. \ih:Eq Nat (add k (succ n))
                          (succ (add k n)).
         cong (\x:Nat. succ x) (add k (succ n))
              (succ (add k n)) ih)
      m""")
# commutativity of addition: m + n = n + m
b.define("add_comm", r"""Pi m:Nat. Pi n:Nat.
          Eq Nat (add m n) (add n m)""", r"""
  \m:Nat. \n:Nat.
    natrec (\k:Nat. Eq Nat (add k n) (add n k))
      (sym (add n 0) n (add_zero n))
      (\k:Nat. \ih:Eq Nat (add k n) (add n k).
         trans (succ (add k n)) (succ (add n k))
               (add n (succ k))
               (cong (\x:Nat. succ x) (add k n)
                     (add n k) ih)
               (sym (add n (succ k)) (succ (add n k))
                    (add_succ n k)))
      m""")
print(b.eval("add_comm 2 3"))

# ---- Output ----
# add_zero : Pi n:Nat. Eq Nat (add n 0) n  OK
# add_succ : Pi m:Nat. Pi n:Nat.
#     Eq Nat (add m (succ n)) (succ (add m n))  OK
# add_comm : Pi m:Nat. Pi n:Nat.
#     Eq Nat (add m n) (add n m)  OK
# refl 5
