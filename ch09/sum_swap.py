from derive import derive
from stlc import parse

derive(parse(r"""\s:A + B.
    case s of inl a => inr[B] a
            | inr b => inl[A] b"""), {})

# ---- Output ----
# (A + B) -> B + A  (->I, discharge s)
#   B + A  (+E, discharge a, b)
#     A + B  [assumption s]
#     B + A  (+I)
#       A  [assumption a]
#     B + A  (+I)
#       B  [assumption b]
