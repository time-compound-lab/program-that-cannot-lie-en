from dep import Book

# with universes in levels, the first definition fails
b = Book()
b.try_define("Bot", "Type0", r"Pi A:Type0. A")
b.try_define("P", "Type0 -> Type0",
             r"\A:Type0. A -> Type0")

# ---- Output ----
# Bot : type error
#   the type of Pi A:Type0. A is
#       Type1
#     but the expected type is
#       Type0
# P : type error
#   the type of A -> Type0 is
#       Type1
#     but the expected type is
#       Type0
