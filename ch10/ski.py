# Turn a lambda term into S and K; read it as a proof
from dataclasses import dataclass
from stlc import (Arrow, Var, Lam, App, parse, type_of,
                  show_type, free_vars)


@dataclass(frozen=True)
class K:           # K : A -> B -> A
    a: object
    b: object


@dataclass(frozen=True)
class S:           # S : (A->B->C) -> (A->B) -> A -> C
    a: object
    b: object
    c: object


def ctype(t, ctx):
    # the type of an S/K expression
    match t:
        case K(a, b):
            return Arrow(a, Arrow(b, a))
        case S(a, b, c):
            abc = Arrow(a, Arrow(b, c))
            ab_ac = Arrow(Arrow(a, b), Arrow(a, c))
            return Arrow(abc, ab_ac)
        case App(f, x):
            tf = ctype(f, ctx)
            assert tf.dom == ctype(x, ctx), \
                "MP failed"
            return tf.cod
        case Var(x):
            return ctx[x]


def abstract(x, a, t, ctx):
    # [x:a] t : an S/K term without x, a function of x
    tt = ctype(t, {**ctx, x: a})
    if t == Var(x):                      # I = S K K
        i = Arrow(a, a)
        return App(App(S(a, i, a), K(a, i)), K(a, a))
    if x not in cfree(t):
        return App(K(tt, a), t)
    f, u = t.fn, t.arg                   # t = f u
    if u == Var(x) and x not in cfree(f):
        return f                         # [x] f x = f
    tu = ctype(u, {**ctx, x: a})
    s = S(a, tu, tt)
    return App(App(s, abstract(x, a, f, ctx)),
               abstract(x, a, u, ctx))


def cfree(t):
    match t:
        case Var(x):
            return {x}
        case App(f, u):
            return cfree(f) | cfree(u)
    return set()


def compile_(t, ctx=None):
    ctx = ctx or {}
    match t:
        case Lam(x, a, body):
            return abstract(x, a, compile_(body, {**ctx, x: a}),
                            ctx)
        case App(f, u):
            return App(compile_(f, ctx), compile_(u, ctx))
    return t


def hilbert(t, ctx=None):
    # lay out an S/K term as a Hilbert proof (lines)
    ctx, lines = ctx or {}, []

    def emit(t):
        match t:
            case K():
                lines.append((ctype(t, ctx), "A1"))
            case S():
                lines.append((ctype(t, ctx), "A2"))
            case App(f, u):
                i, j = emit(f), emit(u)
                lines.append((ctype(t, ctx),
                              f"MP from {j} and {i}"))
            case Var(x):
                lines.append((ctx[x], f"assume {x}"))
        return len(lines)
    emit(t)
    return lines


def show_c(t):
    match t:
        case K():
            return "K"
        case S():
            return "S"
        case App(f, u):
            s = show_c(u)
            return show_c(f) + " " + (s if len(s) == 1
                                      else f"({s})")
    return t.name

# ---- Output ----

