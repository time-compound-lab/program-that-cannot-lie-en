from ski import compile_, hilbert, show_c
from stlc import parse, show_type

src = r"\f:A -> B. \g:B -> C. \x:A. g (f x)"
t = compile_(parse(src))
print(show_c(t))
lines = hilbert(t)
print(len(lines),
      "lines in the proof. The last line:")
print(show_type(lines[-1][0]))

# ---- Output ----
# S (K (S (S (K S) K))) K
# 15 lines in the proof. The last line:
# (A -> B) -> (B -> C) -> A -> C
