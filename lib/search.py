# Finding terms from types (proof search) and truth tables
# (Ch. 6, 12)
from itertools import product
from stlc import (TVar, Arrow, Prod, Sum, Void, UnitT, Var, Lam,
                  App, parse_type)

NAMES = "xyzuvwpqrs"


def prove(goal, ctx=(), depth=6):
    # generate terms of type goal (depth-limited)
    if depth == 0:
        return
    if isinstance(goal, Arrow):
        x = NAMES[len(ctx)] if len(ctx) < len(NAMES) \
            else f"h{len(ctx)}"
        ctx2 = ctx + ((x, goal.dom),)
        for body in prove(goal.cod, ctx2, depth):
            yield Lam(x, goal.dom, body)
        return
    # goal: type variable; find h : A1 -> ... -> goal
    for h, ty in reversed(ctx):
        args = []
        while ty != goal and isinstance(ty, Arrow):
            args.append(ty.dom)
            ty = ty.cod
        if ty == goal:
            yield from apply_all(Var(h), args, ctx,
                                 depth)


def apply_all(head, args, ctx, depth):
    # pass terms of the argument types to head
    if not args:
        yield head
        return
    for a in prove(args[0], ctx, depth - 1):
        yield from apply_all(App(head, a), args[1:],
                             ctx, depth)


def find(src, depth=6):
    ty = parse_type(src)
    for t in prove(ty, (), depth):
        return t
    return None


# ---- truth tables ----

def atoms(ty):
    # the set of type variables in a type
    match ty:
        case TVar(x):
            return {x}
        case Arrow(a, b) | Prod(a, b) | Sum(a, b):
            return atoms(a) | atoms(b)
    return set()


def truth(ty, env):
    match ty:
        case TVar(x):
            return env[x]
        case Arrow(a, b):
            return (not truth(a, env)
                    or truth(b, env))
        case Prod(a, b):                 # Ch. 7
            return truth(a, env) and truth(b, env)
        case Sum(a, b):
            return truth(a, env) or truth(b, env)
        case Void():                     # Ch. 8
            return False
        case UnitT():
            return True


def countermodel(ty):
    # a truth assignment that makes it false, or None
    xs = sorted(atoms(ty))
    for vals in product([True, False],
                        repeat=len(xs)):
        env = dict(zip(xs, vals))
        if not truth(ty, env):
            return env
    return None
