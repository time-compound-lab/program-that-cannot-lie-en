from stlc import check

# the proof (= program) of ~~(A + ~A)
check(r"""\k:~(A + ~A).
            k (inr[A] (\a:A. k (inl[~A] a)))""")

# ---- Output ----
# \k:~(A + ~A). k (inr[A] (\a:A. k (inl[~A] a)))
#   : ~~(A + ~A)
