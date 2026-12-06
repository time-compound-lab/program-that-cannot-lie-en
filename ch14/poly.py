from sysf import check

# an identity function usable at every type A
check(r"/\A. \x:A. x")
check(r"(/\A. \x:A. x) [B]")
# the typed Church numeral 2
check(r"/\A. \f:A -> A. \x:A. f (f x)")
# typed Church numeral exponentiation (not in STLC)
N = "(forall A. (A -> A) -> A -> A)"
check(rf"\m:{N}. \n:{N}. /\A. n [A -> A] (m [A])")
# wrong to say "for all A" while assuming x : A
check(r"\x:A. /\A. x")

# ---- Output ----
# /\A. \x:A. x
#   : forall A. A -> A
# (/\A. \x:A. x) [B]
#   : B -> B
# /\A. \f:(A -> A). \x:A. f (f x)
#   : forall A. (A -> A) -> A -> A
# \m:(forall A. (A -> A) -> A -> A).
#   \n:(forall A. (A -> A) -> A -> A). /\A.
#   n [A -> A] (m [A])
#   : (forall A. (A -> A) -> A -> A) ->
#       (forall A. (A -> A) -> A -> A) -> forall A.
#       (A -> A) -> A -> A
# \x:A. /\A. x
#   type error: A occurs in an assumption
