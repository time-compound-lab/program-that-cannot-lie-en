from church import d, to_int

# erase the types, and exponentiation is \m n. n m
d.define("exp", r"\m n. n m")
print(to_int(d.term("exp two (succ two)")))   # 2^3
print(to_int(d.term("exp (succ two) two")))   # 3^2

# ---- Output ----
# 8
# 9
