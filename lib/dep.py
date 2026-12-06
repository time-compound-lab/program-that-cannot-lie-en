# A type checker for dependent types (Chapters 15-18)
# Pi and Sigma types, universes Type0 : Type1 : ..., natural
# numbers and the recursor natrec, the equality type Eq with
# refl and subst, and sum, empty, and unit types
import re
import sys
from dataclasses import dataclass, fields, is_dataclass

# type checking and evaluation recurse deeply, so raise Python's
# recursion limit (so that the Ch. 18 loop experiment keeps running
# instead of hitting the limit)
sys.setrecursionlimit(1_000_000)

# for the Ch. 18 experiment: True allows Type0 : Type0
# (which is inconsistent)
TYPE_IN_TYPE = False

# the longest line when folding output to the page width
WIDTH = 54


# ---- terms (types are terms too) ----

@dataclass(frozen=True)
class Var:
    name: str


@dataclass(frozen=True)
class Univ:            # Type0, Type1, ...
    level: int


@dataclass(frozen=True)
class Pi:              # Pi x:A. B (A -> B if x is unused)
    x: str
    a: object
    b: object


@dataclass(frozen=True)
class Sigma:           # Sigma x:A. B (A * B if x is unused)
    x: str
    a: object
    b: object


@dataclass(frozen=True)
class Lam:             # \x:A. body
    x: str
    a: object
    body: object


@dataclass(frozen=True)
class App:
    fn: object
    arg: object


@dataclass(frozen=True)
class Pair:            # (a, b)
    left: object
    right: object


@dataclass(frozen=True)
class Fst:
    pair: object


@dataclass(frozen=True)
class Snd:
    pair: object


@dataclass(frozen=True)
class Nat:
    pass


@dataclass(frozen=True)
class Zero:
    pass


@dataclass(frozen=True)
class Succ:
    n: object


@dataclass(frozen=True)
class NatRec:          # natrec P z s n
    m: object
    z: object
    s: object
    n: object


@dataclass(frozen=True)
class Eq:              # Eq A a b
    ty: object
    left: object
    right: object


@dataclass(frozen=True)
class Refl:            # refl a : Eq A a a
    val: object


@dataclass(frozen=True)
class Subst:           # subst P e pa : P b
                       # (e : Eq A a b, pa : P a)
    m: object
    e: object
    v: object


@dataclass(frozen=True)
class Sum:             # A + B
    left: object
    right: object


@dataclass(frozen=True)
class Inl:
    val: object


@dataclass(frozen=True)
class Inr:
    val: object


@dataclass(frozen=True)
class Case:            # case s of inl x => l | inr y => r
    scrut: object
    x: str
    left: object
    y: str
    right: object


@dataclass(frozen=True)
class Void:
    pass


@dataclass(frozen=True)
class Absurd:          # absurd[A] v
    ty: object
    val: object


@dataclass(frozen=True)
class UnitT:
    pass


@dataclass(frozen=True)
class TT:              # tt : Unit
    pass


@dataclass(frozen=True)
class Ann:             # (v : A)
    val: object
    ty: object


BINDER = (Lam, Pi, Sigma)


class TypeError_(Exception):
    pass


# ---- free variables, substitution, alpha-equivalence ----

def _is_term(v):
    return is_dataclass(v) and not isinstance(v, type)


def rebuild(t, f):
    # apply f to every immediate subterm of t (t binds nothing)
    return type(t)(*(f(v) if _is_term(v) else v
                     for v in (getattr(t, fl.name)
                               for fl in fields(t))))


def children(t):
    return [v for v in (getattr(t, fl.name) for fl in fields(t))
            if _is_term(v)]


def free_vars(t):
    match t:
        case Var(x):
            return {x}
        case Lam(x, a, body) | Pi(x, a, body) | Sigma(x, a, body):
            return free_vars(a) | (free_vars(body) - {x})
        case Case(s, x, l, y, r):
            return (free_vars(s) | (free_vars(l) - {x})
                    | (free_vars(r) - {y}))
    out = set()
    for c in children(t):
        out |= free_vars(c)
    return out


def fresh(x, avoid):
    while x in avoid:
        x = x + "'"
    return x


def _under(y, body, x, s):
    # replace x with s in body, under the binder y
    # (renaming y if needed)
    if y == x:
        return y, body
    if y in free_vars(s) and x in free_vars(body):
        y2 = fresh(y, free_vars(s) | free_vars(body))
        body, y = subst(body, y, Var(y2)), y2
    return y, subst(body, x, s)


def subst(t, x, s):
    # replace the free x in t with s
    match t:
        case Var(y):
            return s if y == x else t
        case Lam(y, a, body) | Pi(y, a, body) | Sigma(y, a, body):
            y2, body2 = _under(y, body, x, s)
            return type(t)(y2, subst(a, x, s), body2)
        case Case(sc, y, l, z, r):
            y2, l2 = _under(y, l, x, s)
            z2, r2 = _under(z, r, x, s)
            return Case(subst(sc, x, s), y2, l2, z2, r2)
    return rebuild(t, lambda v: subst(v, x, s))


def alpha_eq(a, b, env=()):
    # compare, ignoring the names of bound variables
    if type(a) is not type(b):
        return False
    match a:
        case Var(x):
            for p, q in reversed(env):
                if p == x or q == b.name:
                    return p == x and q == b.name
            return x == b.name
        case Lam() | Pi() | Sigma():
            ba = a.body if isinstance(a, Lam) else a.b
            bb = b.body if isinstance(b, Lam) else b.b
            return (alpha_eq(a.a, b.a, env)
                    and alpha_eq(ba, bb, env + ((a.x, b.x),)))
        case Case():
            return (alpha_eq(a.scrut, b.scrut, env)
                    and alpha_eq(a.left, b.left,
                                 env + ((a.x, b.x),))
                    and alpha_eq(a.right, b.right,
                                 env + ((a.y, b.y),)))
    for fl in fields(a):
        u, v = getattr(a, fl.name), getattr(b, fl.name)
        if _is_term(u):
            if not alpha_eq(u, v, env):
                return False
        elif u != v:
            return False
    return True


# ---- computation ----

def whnf(t, defs):
    # compute until the head cannot compute further
    while True:
        match t:
            case Var(x) if x in defs:
                t = defs[x]              # unfold it
            case Ann(v, _):
                t = v
            case App(f, a):
                f = whnf(f, defs)
                if not isinstance(f, Lam):
                    return App(f, a)
                t = subst(f.body, f.x, a)
            case Fst(p) | Snd(p):
                p = whnf(p, defs)
                if not isinstance(p, Pair):
                    return type(t)(p)
                t = p.left if isinstance(t, Fst) \
                    else p.right
            case NatRec(m, z, s, n):
                n = whnf(n, defs)
                if isinstance(n, Zero):
                    t = z
                elif isinstance(n, Succ):
                    # compute the prior result first
                    prev = nf(NatRec(m, z, s, n.n),
                              defs)
                    t = App(App(s, n.n), prev)
                else:
                    return NatRec(m, z, s, n)
            case Subst(m, e, v):
                e = whnf(e, defs)
                if not isinstance(e, Refl):
                    return Subst(m, e, v)
                t = v
            case Case(sc, x, l, y, r):
                sc = whnf(sc, defs)
                if isinstance(sc, Inl):
                    t = subst(l, x, sc.val)
                elif isinstance(sc, Inr):
                    t = subst(r, y, sc.val)
                else:
                    return Case(sc, x, l, y, r)
            case _:
                return t


def nf(t, defs):
    # compute fully (to normal form)
    t = whnf(t, defs)

    def inner(x):
        return {k: v for k, v in defs.items()
                if k != x}

    if isinstance(t, BINDER):
        body = t.body if isinstance(t, Lam) else t.b
        return type(t)(t.x, nf(t.a, defs),
                       nf(body, inner(t.x)))
    if isinstance(t, Case):
        return Case(nf(t.scrut, defs),
                    t.x, nf(t.left, inner(t.x)),
                    t.y, nf(t.right, inner(t.y)))
    return rebuild(t, lambda v: nf(v, defs))


# ---- the context ----

class Env:
    # the context: types of variables, and definitions
    def __init__(self, types=None, defs=None):
        self.types = types or {}
        self.defs = defs or {}

    def extend(self, x, ty):
        defs = {k: v for k, v in self.defs.items()
                if k != x}
        return Env({**self.types, x: ty}, defs)

    def nf(self, t):
        return nf(t, self.defs)

    def conv(self, a, b):
        # do they become the same by computation?
        return alpha_eq(self.nf(a), self.nf(b))

    def expect(self, t, cls, what):
        # compute t and check that it has the form cls
        t = self.nf(t)
        if not isinstance(t, cls):
            raise TypeError_(
                f"expected {what}: {show(t)}")
        return t


# ---- type checking ----

def infer(t, env):
    # find the type of a term
    match t:
        case Var(x):
            if x not in env.types:
                raise TypeError_(
                    f"{x} is not defined")
            return env.types[x]
        case Univ(i):
            if TYPE_IN_TYPE:  # Ch. 18 experiment
                return Univ(i)
            return Univ(i + 1)
        case Pi(x, a, b) | Sigma(x, a, b):
            i = universe(a, env)
            j = universe(b, env.extend(x, a))
            return Univ(max(i, j))
        case Lam(x, a, body):
            universe(a, env)
            b = infer(body, env.extend(x, a))
            return Pi(x, a, b)
        case App(f, arg):
            pi = env.expect(infer(f, env), Pi,
                            "a function")
            check(arg, pi.a, env)
            return subst(pi.b, pi.x, arg)
        case Fst(p):
            sg = env.expect(infer(p, env), Sigma,
                            "a pair")
            return sg.a
        case Snd(p):
            sg = env.expect(infer(p, env), Sigma,
                            "a pair")
            return subst(sg.b, sg.x, Fst(p))
        case Nat() | Void() | UnitT():
            return Univ(0)
        case Zero():
            return Nat()
        case Succ(n):
            check(n, Nat(), env)
            return Nat()
        case NatRec(p, z, s, n):
            motive(p, Nat(), env)
            check(n, Nat(), env)
            check(z, App(p, Zero()), env)
            k = fresh("k", free_vars(p))
            pk = App(p, Var(k))
            pk1 = App(p, Succ(Var(k)))
            step = Pi(k, Nat(), Pi("_", pk, pk1))
            check(s, step, env)
            return App(p, n)
        case Eq(a, l, r):
            i = universe(a, env)
            check(l, a, env)
            check(r, a, env)
            return Univ(i)
        case Refl(v):
            return Eq(infer(v, env), v, v)
        case Subst(p, e, v):
            eq = env.expect(infer(e, env), Eq,
                            "an equation")
            motive(p, eq.ty, env)
            check(v, App(p, eq.left), env)
            return App(p, eq.right)
        case Sum(a, b):
            i, j = universe(a, env), universe(b, env)
            return Univ(max(i, j))
        case Absurd(ty, v):
            universe(ty, env)
            check(v, Void(), env)
            return ty
        case TT():
            return UnitT()
        case Ann(v, ty):
            universe(ty, env)
            check(v, ty, env)
            return ty
    raise TypeError_(
        f"type annotation needed: {show(t)}")


def check(t, ty, env):
    # check that term t has type ty
    match t:
        case Lam(x, a, body):
            pi = env.expect(ty, Pi, "a function type")
            if not env.conv(a, pi.a):
                raise TypeError_(
                    f"the type of {x} should be "
                    f"{show(pi.a)}")
            if x != pi.x and x in free_vars(pi.b):
                fv = free_vars(pi.b) | free_vars(body)
                x2 = fresh(x, fv)
                body, x = subst(body, x, Var(x2)), x2
            check(body, subst(pi.b, pi.x, Var(x)),
                  env.extend(x, a))
        case Pair(a, b):
            sg = env.expect(ty, Sigma, "a Sigma type")
            check(a, sg.a, env)
            check(b, subst(sg.b, sg.x, a), env)
        case Inl(v) | Inr(v):
            sm = env.expect(ty, Sum, "a sum type")
            side = sm.left if isinstance(t, Inl) \
                else sm.right
            check(v, side, env)
        case Case(s, x, l, y, r):
            sm = env.expect(infer(s, env), Sum,
                            "a sum type")
            check(l, ty, env.extend(x, sm.left))
            check(r, ty, env.extend(y, sm.right))
        case _:
            got = infer(t, env)
            if not env.conv(got, ty):
                raise TypeError_(
                    f"the type of {show(t)} is\n"
                    f"    {show(env.nf(got))}\n"
                    f"  but the expected type is\n"
                    f"    {show(env.nf(ty))}")


def universe(ty, env):
    # check that ty is a type; return its universe
    u = env.expect(infer(ty, env), Univ, "a type")
    return u.level


def motive(p, dom, env):
    # check that p is a function dom -> Type_i
    pt = env.expect(infer(p, env), Pi, "a function")
    if not env.conv(pt.a, dom):
        raise TypeError_(
            f"P should be a function on {show(dom)}")
    env.expect(pt.b, Univ,
               "a function returning a type")


# ---- printing ----

def _numeral(t):
    # if t is succ (succ ... zero), return that number
    n = 0
    while isinstance(t, Succ):
        t, n = t.n, n + 1
    return n if isinstance(t, Zero) else None


def _atomic(t):
    return (isinstance(t, (Var, Univ, Nat, Zero, Void, UnitT, TT,
                           Pair, Ann))
            or _numeral(t) is not None)


def _arg(t):
    return show(t) if _atomic(t) else f"({show(t)})"


def _loose(t):
    # terms that need parentheses next to an operator
    # or as an annotation
    return (isinstance(t, (Pi, Lam, Sum, Case))
            or (isinstance(t, Sigma) and t.x != "_"))


def _side(t, prod=False):
    s = show(t)
    if _loose(t) or (prod and isinstance(t, Sigma)):
        return f"({s})"
    return s


def show(t):
    match t:
        case Var(x):
            return x
        case Univ(i):
            return f"Type{i}"
        case Nat():
            return "Nat"
        case Void():
            return "Void"
        case UnitT():
            return "Unit"
        case TT():
            return "tt"
        case Zero():
            return "0"
        case Succ(n):
            k = _numeral(t)
            return str(k) if k is not None else f"succ {_arg(n)}"
        case Pi("_", a, b):
            return f"{_side(a, prod=True)} -> {show(b)}"
        case Pi(x, a, b):
            return f"Pi {x}:{_side(a)}. {show(b)}"
        case Sigma("_", a, b):
            return f"{_side(a, True)} * {_side(b, True)}"
        case Sigma(x, a, b):
            return f"Sigma {x}:{_side(a)}. {show(b)}"
        case Lam(x, a, body):
            return f"\\{x}:{_side(a)}. {show(body)}"
        case App(f, a):
            sf = f"({show(f)})" if _loose(f) else show(f)
            return f"{sf} {_arg(a)}"
        case Pair(a, b):
            return f"({show(a)}, {show(b)})"
        case Fst(p):
            return f"fst {_arg(p)}"
        case Snd(p):
            return f"snd {_arg(p)}"
        case NatRec(m, z, s, n):
            return "natrec " + " ".join(map(_arg, (m, z, s, n)))
        case Eq(a, l, r):
            return "Eq " + " ".join(map(_arg, (a, l, r)))
        case Refl(v):
            return f"refl {_arg(v)}"
        case Subst(m, e, v):
            return "subst " + " ".join(map(_arg, (m, e, v)))
        case Sum(a, b):
            return f"{_side(a)} + {_side(b)}"
        case Inl(v):
            return f"inl {_arg(v)}"
        case Inr(v):
            return f"inr {_arg(v)}"
        case Case(s, x, l, y, r):
            return (f"case {show(s)} of inl {x} => {show(l)}"
                    f" | inr {y} => {show(r)}")
        case Absurd(ty, v):
            return f"absurd[{show(ty)}] {_arg(v)}"
        case Ann(v, ty):
            return f"({show(v)} : {show(ty)})"


def fold(line, width=WIDTH):
    # fold only after the "." of a binder and after "->";
    # continuation lines keep the indent (4 if there is none)
    indent = line[:len(line) - len(line.lstrip(" "))]
    cont = indent or "    "
    parts = re.split(r"(?<=\.) |(?<=->) ", line[len(indent):])
    lines, cur = [], indent + parts[0]
    for p in parts[1:]:
        if len(cur) + 1 + len(p) <= width:
            cur += " " + p
        else:
            lines.append(cur)
            cur = cont + p
    lines.append(cur)
    return "\n".join(lines)


# ---- parser ----
# \x:A. M   Pi x:A. B   Sigma x:A. B   A -> B   A * B   A + B
# (a, b)  fst p  snd p  Nat  0 1 2 ...  succ n  natrec P z s n
# Eq A a b  refl a  subst P e pa  inl a  inr b
# case s of inl x => L | inr y => R  Void  absurd[A] v  Unit  tt
# Type0 Type1 ...  (M : A)   -- starts a comment

SYMBOLS = ["->", "=>", "\\", ".", ":", "(", ")", ",", "*", "+",
           "|", "[", "]"]
ARITY = {"succ": 1, "fst": 1, "snd": 1, "refl": 1, "inl": 1,
         "inr": 1, "natrec": 4, "Eq": 3, "subst": 3}
STOP = (None, ")", ",", "|", "of", ".", ":", "=>", "]",
        "->", "*", "+")


def tokenize(src):
    src = re.sub(r"--[^\n]*", "", src)
    toks, i = [], 0
    while i < len(src):
        c = src[i]
        if c.isspace():
            i += 1
            continue
        for sym in SYMBOLS:
            if src.startswith(sym, i):
                toks.append(sym)
                i += len(sym)
                break
        else:
            if not (c.isalnum() or c == "_"):
                raise SyntaxError(f"unreadable character: {c!r}")
            j = i
            while j < len(src) and (src[j].isalnum()
                                    or src[j] in "_'"):
                j += 1
            toks.append(src[i:j])
            i = j
    return toks


class Parser:
    def __init__(self, src):
        self.toks = tokenize(src)
        self.i = 0

    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) \
            else None

    def take(self, want=None):
        tok = self.peek()
        if tok is None or (want is not None and tok != want):
            raise SyntaxError(f"expected {want!r}: {tok!r}")
        self.i += 1
        return tok

    def term(self):
        tok = self.peek()
        if tok == "\\":
            self.take()
            x, a = self.binder()
            return Lam(x, a, self.term())
        if tok in ("Pi", "Sigma"):
            self.take()
            x, a = self.binder()
            return (Pi if tok == "Pi" else Sigma)(x, a,
                                                  self.term())
        if tok == "case":
            return self.case()
        a = self.sum_()
        if self.peek() == "->":
            self.take("->")
            return Pi("_", a, self.term())
        return a

    def binder(self):
        x = self.take()
        self.take(":")
        a = self.term()
        self.take(".")
        return x, a

    def case(self):
        self.take("case")
        s = self.term()
        self.take("of")
        self.take("inl")
        x = self.take()
        self.take("=>")
        left = self.term()
        self.take("|")
        self.take("inr")
        y = self.take()
        self.take("=>")
        return Case(s, x, left, y, self.term())

    def sum_(self):
        a = self.prod_()
        while self.peek() == "+":
            self.take("+")
            a = Sum(a, self.prod_())
        return a

    def prod_(self):
        a = self.app()
        if self.peek() == "*":
            self.take("*")
            return Sigma("_", a, self.prod_())
        return a

    def app(self):
        t = self.item()
        while self.peek() not in STOP:
            if self.peek() in ("\\", "Pi", "Sigma", "case"):
                return App(t, self.term())
            t = App(t, self.item())
        return t

    def item(self):
        # one item of an application; succ, natrec, ... take
        # a fixed number of arguments
        tok = self.peek()
        if tok in ARITY:
            self.take()
            args = [self.atom() for _ in range(ARITY[tok])]
            return {"succ": Succ, "fst": Fst, "snd": Snd,
                    "refl": Refl, "inl": Inl, "inr": Inr,
                    "natrec": NatRec, "Eq": Eq,
                    "subst": Subst}[tok](*args)
        if tok == "absurd":
            self.take()
            self.take("[")
            ty = self.term()
            self.take("]")
            return Absurd(ty, self.atom())
        return self.atom()

    def atom(self):
        tok = self.peek()
        if tok in ("\\", "Pi", "Sigma", "case"):
            return self.term()
        if tok in ARITY or tok == "absurd":
            return self.item()
        self.take()
        if tok == "(":
            t = self.term()
            if self.peek() == ",":
                self.take(",")
                u = self.term()
                self.take(")")
                return Pair(t, u)
            if self.peek() == ":":
                self.take(":")
                ty = self.term()
                self.take(")")
                return Ann(t, ty)
            self.take(")")
            return t
        if tok.isdigit():
            t = Zero()
            for _ in range(int(tok)):
                t = Succ(t)
            return t
        if m := re.fullmatch(r"Type(\d+)", tok):
            return Univ(int(m.group(1)))
        consts = {"Nat": Nat, "Void": Void, "Unit": UnitT,
                  "tt": TT}
        if tok in consts:
            return consts[tok]()
        if tok in SYMBOLS or tok in ("of", "case"):
            raise SyntaxError(f"expected a term: {tok!r}")
        return Var(tok)


def parse(src):
    p = Parser(src)
    t = p.term()
    if p.peek() is not None:
        raise SyntaxError(f"unexpected token: {p.peek()!r}")
    return t


# ---- a tool that type-checks and registers definitions ----

class Book:
    def __init__(self, quiet=False):
        self.env = Env()
        self.quiet = quiet

    def assume(self, name, ty_src):
        # assume, without proof, "there is a name : ty"
        ty = parse(ty_src)
        universe(ty, self.env)
        self.env.types[name] = ty

    def define(self, name, ty_src, src):
        # check src against ty; if it passes, register it as name
        ty, t = parse(ty_src), parse(src)
        universe(ty, self.env)
        check(t, ty, self.env)
        self.env.types[name] = ty
        self.env.defs[name] = t
        if not self.quiet:
            print(fold(f"{name} : {show(ty)}  OK"))

    def try_define(self, name, ty_src, src):
        # on a type error, print it instead of registering
        try:
            self.define(name, ty_src, src)
        except TypeError_ as e:
            print(f"{name} : type error")
            for line in str(e).split("\n"):
                print(fold("  " + line))

    def eval(self, src):
        # compute the term fully and return it as a string
        return show(self.env.nf(parse(src)))

    def type_of(self, src):
        return show(self.env.nf(infer(parse(src), self.env)))
