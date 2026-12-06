from derive import derive
from stlc import parse

derive(parse(r"""\p:A * B.
             (snd p, fst p)"""), {})
print()
derive(parse(r"""\f:A -> B. \g:B -> C. \x:A.
             g (f x)"""), {})

# ---- Output ----
# (A * B) -> B * A  (->I, discharge p)
#   B * A  (*I)
#     B  (*E)
#       A * B  [assumption p]
#     A  (*E)
#       A * B  [assumption p]
#
# (A -> B) -> (B -> C) -> A -> C  (->I, discharge f)
#   (B -> C) -> A -> C  (->I, discharge g)
#     A -> C  (->I, discharge x)
#       C  (->E)
#         B -> C  [assumption g]
#         B  (->E)
#           A -> B  [assumption f]
#           A  [assumption x]
