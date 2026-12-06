# what is left of half when equality proofs are erased
def half(n):
    q, odd = 0, False            # 0 = 2*0 (inl)
    for k in range(n):           # natrec: k to k+1
        if not odd:              # k = 2q: 2q+1
            q, odd = q, True
        else:                    # k = 2q+1: 2(q+1)
            q, odd = q + 1, False
    return q, odd


print([half(n) for n in [7, 10]])

# ---- Output ----
# [(3, True), (5, False)]
