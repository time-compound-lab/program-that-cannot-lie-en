# prove "every n is 2q or 2q+1"; extract q
from arith import b

b.define("double", "Nat -> Nat", r"""
  \n:Nat. natrec (\_:Nat. Nat) 0
                 (\k:Nat. \r:Nat. succ (succ r)) n""")
# Half n = "there is a q with n = 2q or n = 2q+1"
b.define("Half", "Nat -> Type0", r"""
  \n:Nat. Sigma q:Nat. Eq Nat n (double q)
                     + Eq Nat n (succ (double q))""")
b.define("half", "Pi n:Nat. Half n", r"""
  \n:Nat. natrec Half
    (0, inl (refl 0))                -- 0 = 2*0
    (\k:Nat. \ih:Half k.
       case snd ih of
         inl e => (fst ih,           -- if k = 2q
                   inr (cong (\x:Nat. succ x)
                          k (double (fst ih)) e))
       | inr e => (succ (fst ih),    -- if k = 2q+1
                   inl (cong (\x:Nat. succ x)
                          k (succ (double (fst ih)))
                          e)))
    n""")
for n in [7, 10]:
    print(n, "proof:", b.eval(f"half {n}"))
    print(n, "half:", b.eval(f"fst (half {n})"))

# ---- Output ----
# double : Nat -> Nat  OK
# Half : Nat -> Type0  OK
# half : Pi n:Nat. Half n  OK
# 7 proof: (3, inr (refl 7))
# 7 half: 3
# 10 proof: (5, inl (refl 10))
# 10 half: 5
