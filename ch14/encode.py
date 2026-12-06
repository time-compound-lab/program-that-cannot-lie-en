from sysf import check

# read "A and B" as "given A and B, I can make any C"
AND = "forall C. (A -> B -> C) -> C"
check(rf"""\p:({AND}).
  /\C. \k:B -> A -> C. p [C] (\a:A. \b:B. k b a)""")
# read "A or B" as "C, if C follows from A and from B"
OR = "forall C. (A -> C) -> (B -> C) -> C"
check(rf"""\s:({OR}).
  /\C. \l:B -> C. \r:A -> C. s [C] r l""")
# falsity = something that can be a value of any type
check(r"\v:(forall C. C). v [A]")

# ---- Output ----
# \p:(forall C. (A -> B -> C) -> C). /\C.
#   \k:(B -> A -> C). p [C] (\a:A. \b:B. k b a)
#   : (forall C. (A -> B -> C) -> C) -> forall C.
#       (B -> A -> C) -> C
# \s:(forall C. (A -> C) -> (B -> C) -> C). /\C.
#   \l:(B -> C). \r:(A -> C). s [C] r l
#   : (forall C. (A -> C) -> (B -> C) -> C) -> forall C.
#       (B -> C) -> (A -> C) -> C
# \v:(forall C. C). v [A]
#   : (forall C. C) -> A
