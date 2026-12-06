from stlc import check

# assume fix : (A -> A) -> A; then Void is inhabited
check(r"fix (\v:Void. v)",
      {"fix": "(Void -> Void) -> Void"})
check(r"absurd[A * ~A] (fix (\v:Void. v))",
      {"fix": "(Void -> Void) -> Void"})

# ---- Output ----
# fix (\v:Void. v)
#   : Void
# absurd[A * ~A] (fix (\v:Void. v))
#   : A * ~A
