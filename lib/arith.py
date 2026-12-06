# addition of naturals and equality tools (Ch. 16)
from dep import Book

b = Book(quiet=True)
b.define("add", "Nat -> Nat -> Nat", r"""
  \m:Nat. \n:Nat.
    natrec (\_:Nat. Nat) n
           (\k:Nat. \r:Nat. succ r) m""")
# equal things stay equal under f
b.define("cong", r"""Pi f:Nat -> Nat.
                    Pi a:Nat. Pi c:Nat.
                    Eq Nat a c ->
                    Eq Nat (f a) (f c)""",
         r"""\f:Nat -> Nat. \a:Nat. \c:Nat.
             \e:Eq Nat a c.
             subst (\x:Nat. Eq Nat (f a) (f x))
                   e (refl (f a))""")
# equality is symmetric
b.define("sym", r"""Pi a:Nat. Pi c:Nat.
                   Eq Nat a c -> Eq Nat c a""",
         r"""\a:Nat. \c:Nat. \e:Eq Nat a c.
             subst (\x:Nat. Eq Nat x a) e (refl a)""")
# if a = c and c = d, then a = d
b.define("trans", r"""Pi a:Nat. Pi c:Nat. Pi d:Nat.
          Eq Nat a c -> Eq Nat c d -> Eq Nat a d""",
         r"""\a:Nat. \c:Nat. \d:Nat. \e1:Eq Nat a c.
             \e2:Eq Nat c d.
             subst (\x:Nat. Eq Nat a x) e2 e1""")
b.quiet = False
