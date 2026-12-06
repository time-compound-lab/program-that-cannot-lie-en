from ski import compile_, hilbert, show_c
from stlc import parse, show_type

t = compile_(parse(r"\x:A. x"))
print(show_c(t))
for n, (ty, why) in enumerate(hilbert(t), 1):
    print(f"{n}  {show_type(ty)}")
    print(f"     ({why})")

# ---- Output ----
# S K K
# 1  (A -> (A -> A) -> A) -> (A -> A -> A) -> A -> A
#      (A2)
# 2  A -> (A -> A) -> A
#      (A1)
# 3  (A -> A -> A) -> A -> A
#      (MP from 2 and 1)
# 4  A -> A -> A
#      (A1)
# 5  A -> A
#      (MP from 4 and 3)
