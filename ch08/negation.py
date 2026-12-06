from stlc import check

# contraposition: (A -> B) -> ~B -> ~A
check(r"\f:A -> B. \nb:~B. \a:A. nb (f a)")
# A -> ~~A
check(r"\a:A. \na:~A. na a")
# ~~~A -> ~A
check(r"\nnna:~~~A. \a:A. nnna (\na:~A. na a)")
# De Morgan: ~(A + B) -> ~A * ~B
check(r"""\n:~(A + B).
    (\a:A. n (inl[B] a), \b:B. n (inr[A] b))""")
# De Morgan: ~A + ~B -> ~(A * B)
check(r"""\s:~A + ~B. \p:A * B.
    case s of inl na => na (fst p)
            | inr nb => nb (snd p)""")

# ---- Output ----
# \f:(A -> B). \nb:~B. \a:A. nb (f a)
#   : (A -> B) -> ~B -> ~A
# \a:A. \na:~A. na a
#   : A -> ~~A
# \nnna:~~~A. \a:A. nnna (\na:~A. na a)
#   : ~~~A -> ~A
# \n:~(A + B). (\a:A. n (inl[B] a), \b:B. n (inr[A] b))
#   : ~(A + B) -> ~A * ~B
# \s:~A + ~B. \p:A * B. case s of inl na => na (fst p)
#   | inr nb => nb (snd p)
#   : (~A + ~B) -> ~(A * B)
