from stlc import check

check(r"\p:A * B. fst p")
check(r"\p:A * B. (snd p, fst p)")
check(r"\f:A -> B. \g:A -> C. \a:A. (f a, g a)")
check(r"\f:A * B -> C. \a:A. \b:B. f (a, b)")

# ---- Output ----
# \p:A * B. fst p
#   : (A * B) -> A
# \p:A * B. (snd p, fst p)
#   : (A * B) -> B * A
# \f:(A -> B). \g:(A -> C). \a:A. (f a, g a)
#   : (A -> B) -> (A -> C) -> A -> B * C
# \f:((A * B) -> C). \a:A. \b:B. f (a, b)
#   : ((A * B) -> C) -> A -> B -> C
