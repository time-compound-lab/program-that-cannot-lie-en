from stlc import check

N = "(A -> A) -> A -> A"      # typed Church numerals
check(rf"""\m:{N}. \n:{N}.
          \f:A -> A. \x:A. m f (n f x)""")
check(rf"\m:{N}. \n:{N}. \f:A -> A. m (n f)")

# ---- Output ----
# \m:((A -> A) -> A -> A). \n:((A -> A) -> A -> A).
#   \f:(A -> A). \x:A. m f (n f x)
#   : ((A -> A) -> A -> A) -> ((A -> A) -> A -> A) ->
#       (A -> A) -> A -> A
# \m:((A -> A) -> A -> A). \n:((A -> A) -> A -> A).
#   \f:(A -> A). m (n f)
#   : ((A -> A) -> A -> A) -> ((A -> A) -> A -> A) ->
#       (A -> A) -> A -> A
