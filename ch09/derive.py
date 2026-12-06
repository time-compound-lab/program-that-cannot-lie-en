# Write out type checking as a natural deduction proof
from stlc import (Var, Lam, App, Pair, Fst, Snd, Inl, Inr,
                  Case, Absurd, Unit, parse, type_of,
                  show_type)

RULE = {Lam: "->I", App: "->E",
        Pair: "*I", Fst: "*E",
        Snd: "*E", Inl: "+I",
        Inr: "+I", Case: "+E",
        Absurd: "Void E", Unit: "Unit I"}


def derive(t, ctx, depth=0):
    # conclusion first, premises indented beneath it
    ty = show_type(type_of(t, ctx))
    pad = "  " * depth
    match t:
        case Var(x):
            print(f"{pad}{ty}  [assumption {x}]")
            return
        case Lam(x, _, _):
            note = f"{RULE[Lam]}, discharge {x}"
        case Case(_, x, _, y, _):
            note = f"{RULE[Case]}, discharge {x}, {y}"
        case _:
            note = RULE[type(t)]
    print(f"{pad}{ty}  ({note})")
    match t:
        case Lam(x, a, body):
            derive(body, {**ctx, x: a}, depth + 1)
        case App(f, a) | Pair(f, a):
            derive(f, ctx, depth + 1)
            derive(a, ctx, depth + 1)
        case Fst(p) | Snd(p) | Inl(_, p) | Inr(_, p) \
                | Absurd(_, p):
            derive(p, ctx, depth + 1)
        case Case(s, x, l, y, r):
            ts = type_of(s, ctx)
            derive(s, ctx, depth + 1)
            derive(l, {**ctx, x: ts.left}, depth + 1)
            derive(r, {**ctx, y: ts.right}, depth + 1)

# ---- Output ----

