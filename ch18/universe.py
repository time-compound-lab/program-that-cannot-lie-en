from dep import Book

b = Book()
for src in ["Nat", "Type0", "Type1", "Nat -> Type0",
            "Pi A:Type0. A -> A"]:
    print(f"{src:20} : {b.type_of(src)}")

# ---- Output ----
# Nat                  : Type0
# Type0                : Type1
# Type1                : Type2
# Nat -> Type0         : Type1
# Pi A:Type0. A -> A   : Type1
