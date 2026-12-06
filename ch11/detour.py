from stlc import parse, normalize

# prove the lemma "A implies A and A", then use it
proof = parse(r"""(\lem:A -> A * A. \a:A. snd (lem a))
                  (\x:A. (x, x))""")
normalize(proof, trace=True)

# ---- Output ----
# 0: (\lem:(A -> A * A). \a:A. snd (lem a)) (\x:A.
#    (x, x))
#    : A -> A
# 1: \a:A. snd ((\x:A. (x, x)) a)
#    : A -> A
# 2: \a:A. snd (a, a)
#    : A -> A
# 3: \a:A. a
#    : A -> A
