from stlc import check

check(r"\a:A. inl[B] a")
check(r"""\s:A + B.
    case s of inl a => inr[B] a
            | inr b => inl[A] b""")
check(r"""\f:A -> C. \g:B -> C. \s:A + B.
    case s of inl a => f a | inr b => g b""")
check(r"""\s:A + B.
    case s of inl a => a | inr b => b""")

# ---- Output ----
# \a:A. inl[B] a
#   : A -> A + B
# \s:A + B. case s of inl a => inr[B] a
#   | inr b => inl[A] b
#   : (A + B) -> B + A
# \f:(A -> C). \g:(B -> C). \s:A + B. case s of
#   inl a => f a | inr b => g b
#   : (A -> C) -> (B -> C) -> (A + B) -> C
# \s:A + B. case s of inl a => a | inr b => b
#   type error: the branches differ: A and B
