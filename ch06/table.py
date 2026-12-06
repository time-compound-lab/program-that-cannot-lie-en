from search import countermodel
from stlc import parse_type

for src in ["A -> B", "(A -> B) -> B -> A",
            "((A -> B) -> A) -> A",
            "(A -> B) -> (B -> C) -> A -> C"]:
    cm = countermodel(parse_type(src))
    print(f"{src:30}", cm if cm else "tautology")

# ---- Output ----
# A -> B                         {'A': True, 'B': False}
# (A -> B) -> B -> A             {'A': False, 'B': True}
# ((A -> B) -> A) -> A           tautology
# (A -> B) -> (B -> C) -> A -> C tautology
