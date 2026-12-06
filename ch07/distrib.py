from stlc import check

# A and (B or C) implies (A and B) or (A and C)
check(r"""\p:A * (B + C).
    case snd p of
      inl b => inl[A * C] (fst p, b)
    | inr c => inr[A * B] (fst p, c)""")

# ---- Output ----
# \p:A * (B + C). case snd p of
#   inl b => inl[A * C] (fst p, b)
#   | inr c => inr[A * B] (fst p, c)
#   : (A * (B + C)) -> A * B + A * C
