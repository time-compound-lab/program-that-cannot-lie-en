from stlc import check

check(r"\v:Void. absurd[A] v")
check(r"\p:A * ~A. snd p (fst p)")
check(r"\p:A * ~A. absurd[B] (snd p (fst p))")
check(r"unit")
check(r"\a:A. unit")

# ---- Output ----
# \v:Void. absurd[A] v
#   : Void -> A
# \p:A * ~A. snd p (fst p)
#   : ~(A * ~A)
# \p:A * ~A. absurd[B] (snd p (fst p))
#   : (A * ~A) -> B
# unit
#   : Unit
# \a:A. unit
#   : A -> Unit
