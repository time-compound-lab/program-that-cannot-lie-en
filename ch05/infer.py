# Can a term without type annotations be given a type?
from itertools import count
from lam import parse, Var, Lam, App

ids = count()


def new():
    return f"t{next(ids)}"


def resolve(ty, sub):
    # follow substitution sub to make ty concrete
    if isinstance(ty, str):
        return resolve(sub[ty], sub) if ty in sub else ty
    a, b = ty
    return (resolve(a, sub), resolve(b, sub))


def occurs(v, ty, sub):
    ty = resolve(ty, sub)
    if isinstance(ty, str):
        return ty == v
    return (occurs(v, ty[0], sub)
            or occurs(v, ty[1], sub))


def unify(s, t, sub):
    s, t = resolve(s, sub), resolve(t, sub)
    if s == t:
        return
    if isinstance(s, str):
        if occurs(s, t, sub):
            raise TypeError(
                f"{s} = {show(t)}: unsolvable")
        sub[s] = t
    elif isinstance(t, str):
        unify(t, s, sub)
    else:
        unify(s[0], t[0], sub)
        unify(s[1], t[1], sub)


def infer(t, ctx, sub):
    # a type: a string (variable) or (domain, range)
    match t:
        case Var(x):
            return ctx[x]
        case Lam(x, body):
            a = new()
            b = infer(body, {**ctx, x: a}, sub)
            return (a, b)
        case App(f, arg):
            tf = infer(f, ctx, sub)
            ta = infer(arg, ctx, sub)
            r = new()
            unify(tf, (ta, r), sub)
            return r


def show(ty):
    if isinstance(ty, str):
        return ty
    a, b = ty
    sa = show(a) if isinstance(a, str) else f"({show(a)})"
    return f"{sa} -> {show(b)}"

# ---- Output ----

