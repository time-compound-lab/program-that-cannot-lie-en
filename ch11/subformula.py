from stlc import (parse, normalize, type_of, show, show_type,
                  Var, Lam, App, Pair, Fst, Snd)


def types_in(t, ctx=None):
    # every formula in the proof (types of subterms)
    ctx = ctx or {}
    out = {show_type(type_of(t, ctx))}
    match t:
        case Lam(x, a, body):
            out |= types_in(body, {**ctx, x: a})
        case App(f, u) | Pair(f, u):
            out |= types_in(f, ctx) | types_in(u, ctx)
        case Fst(p) | Snd(p):
            out |= types_in(p, ctx)
    return out


proof = parse(r"""(\lem:A -> A * A. \a:A. snd (lem a))
                  (\x:A. (x, x))""")
for label, t in [("before", proof),
                 ("after", normalize(proof))]:
    print(label)
    for ty in sorted(types_in(t)):
        print("  ", ty)

# ---- Output ----
# before
#    (A -> A * A) -> A -> A
#    A
#    A * A
#    A -> A
#    A -> A * A
# after
#    A
#    A -> A
