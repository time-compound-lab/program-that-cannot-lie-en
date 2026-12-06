# allow Type0 : Type0, and Void gets an inhabitant
# (Hurkens' paradox, 1995,
#  a simplified Girard's paradox)
import dep
from dep import Book

dep.TYPE_IN_TYPE = True
b = Book()
b.define("Bot", "Type0", r"Pi A:Type0. A")
b.define("P", "Type0 -> Type0",
         r"\A:Type0. A -> Type0")
b.define("U", "Type0", r"""
  Pi X:Type0. (P (P X) -> X) -> P (P X)""")
b.define("tau", "P (P U) -> U", r"""
  \t:P (P U). \X:Type0. \f:P (P X) -> X. \p:P X.
    t (\x:U. p (f (x X f)))""")
b.define("sigma", "U -> P (P U)",
         r"\s:U. s U (\t:P (P U). tau t)")
b.define("Delta", "P U", r"""
  \y:U. (Pi p:P U. sigma y p -> p (tau (sigma y)))
        -> Bot""")
b.define("Omega", "U",
         r"tau (\p:P U. Pi x:U. sigma x p -> p x)")
b.define("D", "Type0", r"""
  Pi p:P U. sigma Omega p -> p (tau (sigma Omega))""")
b.define("lem1", r"""Pi p:P U.
          (Pi x:U. sigma x p -> p x) -> p Omega""",
         r"""
  \p:P U. \h:(Pi x:U. sigma x p -> p x).
    h Omega (\x:U. h (tau (sigma x)))""")
b.define("lem2", "D -> Bot", r"""
  lem1 Delta (\x:U.
    \h2:sigma x Delta.
    \h3:(Pi p:P U. sigma x p -> p (tau (sigma x))).
      h3 Delta h2
         (\p:P U. h3 (\y:U. p (tau (sigma y)))))""")
b.define("lem3", "D", r"""
  \p:P U. lem1 (\y:U. p (tau (sigma y)))""")
b.define("loop", "Bot", "lem2 lem3")

# ---- Output ----
# Bot : Type0  OK
# P : Type0 -> Type0  OK
# U : Type0  OK
# tau : P (P U) -> U  OK
# sigma : U -> P (P U)  OK
# Delta : P U  OK
# Omega : U  OK
# D : Type0  OK
# lem1 : Pi p:P U. (Pi x:U. sigma x p -> p x) ->
#     p Omega  OK
# lem2 : D -> Bot  OK
# lem3 : D  OK
# loop : Bot  OK
