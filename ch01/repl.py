from lam import parse, show

print(repr(parse(r"\x. y")))
print(repr(show(parse(r"(\x y. x) a b"))))

# ---- Output ----
# Lam(param='x', body=Var(name='y'))
# '(\\x y. x) a b'
