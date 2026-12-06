from sysf import check

# self-application gets a type (pick the arg type)
check(r"""\x:(forall A. A -> A).
          x [forall A. A -> A] x""")

# ---- Output ----
# \x:(forall A. A -> A). x [forall A. A -> A] x
#   : (forall A. A -> A) -> forall A. A -> A
