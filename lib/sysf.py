# A type checker for System F (Ch. 14)
# Types: type variables, arrows, forall A. B
# Terms: var, lambda, app, type abstraction /\A. M,
#        type application M [B]
from dataclasses import dataclass
from stlc import fold, fresh, BRK


# ---- types ----

@dataclass(frozen=True)
class TVar:
    name: str


@dataclass(frozen=True)
class Arrow:           # A -> B
    dom: object
    cod: object


@dataclass(frozen=True)
class Forall:          # forall A. B
    var: str
    body: object


# ---- terms ----

@dataclass(frozen=True)
class Var:
    name: str


@dataclass(frozen=True)
class Lam:             # \x:A. body
    param: str
    ty: object
    body: object


@dataclass(frozen=True)
class App:
    fn: object
    arg: object


@dataclass(frozen=True)
class TLam:            # /\A. body
    var: str
    body: object


@dataclass(frozen=True)
class TApp:            # f [B]
    fn: object
    ty: object


# ---- free type variables, substitution, equality ----

def ftv(ty):
    # the set of free type variables in a type
    match ty:
        case TVar(a):
            return {a}
        case Arrow(a, b):
            return ftv(a) | ftv(b)
        case Forall(a, body):
            return ftv(body) - {a}


def tsubst(ty, a, s):
    # replace the free type variable a in ty with the type s
    match ty:
        case TVar(b):
            return s if b == a else ty
        case Arrow(d, c):
            return Arrow(tsubst(d, a, s), tsubst(c, a, s))
        case Forall(b, body):
            if b == a:
                return ty
            if b in ftv(s):
                # rename the bound variable so it is not captured
                b2 = fresh(b, ftv(s) | ftv(body) | {a})
                body = tsubst(body, b, TVar(b2))
                b = b2
            return Forall(b, tsubst(body, a, s))


def teq(s, t, env=()):
    # compare, ignoring the names of bound type variables
    match s, t:
        case TVar(a), TVar(b):
            for x, y in reversed(env):
                if x == a or y == b:
                    return x == a and y == b
            return a == b
        case Arrow(a, b), Arrow(c, d):
            return teq(a, c, env) and teq(b, d, env)
        case Forall(a, b), Forall(c, d):
            return teq(b, d, env + ((a, c),))
    return False


# ---- the type checker ----

class TypeError_(Exception):
    pass


def type_of(t, ctx=None):
    # ctx: a dict, variable name -> type (the context)
    ctx = ctx or {}
    match t:
        case Var(x):
            if x not in ctx:
                raise TypeError_(
                    f"{x} is not defined")
            return ctx[x]
        case Lam(x, a, body):
            b = type_of(body, {**ctx, x: a})
            return Arrow(a, b)
        case App(f, arg):
            tf = type_of(f, ctx)
            ta = type_of(arg, ctx)
            if not isinstance(tf, Arrow):
                raise TypeError_(
                    f"{show(f)} is not a function")
            if not teq(tf.dom, ta):
                want = show_type(tf.dom)
                got = show_type(ta)
                raise TypeError_(
                    f"{show(f)} expects {want}, "
                    f"but {show(arg)} has {got}")
            return tf.cod
        case TLam(a, body):
            # A in an assumption? then not "for all A"
            if any(a in ftv(ty)
                   for ty in ctx.values()):
                raise TypeError_(
                    f"{a} occurs in an assumption")
            return Forall(a, type_of(body, ctx))
        case TApp(f, ty):
            tf = type_of(f, ctx)
            if not isinstance(tf, Forall):
                raise TypeError_(
                    f"{show(f)} does not take a type")
            return tsubst(tf.body, tf.var, ty)


# ---- printing ----

def show_type_b(ty, top=True):
    sep = BRK if top else " "
    match ty:
        case TVar(a):
            return a
        case Arrow(a, b):
            sa = show_type_b(a, False)
            if not isinstance(a, TVar):
                sa = f"({sa})"
            return f"{sa} ->{sep}{show_type_b(b, top)}"
        case Forall(a, body):
            return f"forall {a}.{sep}{show_type_b(body, top)}"


def show_type(ty):
    return show_type_b(ty).replace(BRK, " ")


def _annot(ty):
    s = show_type(ty)
    return s if isinstance(ty, TVar) else f"({s})"


def _arg(t):
    s = show_b(t)
    return s if isinstance(t, Var) else f"({s})"


def show_b(t):
    match t:
        case Var(x):
            return x
        case Lam(x, a, body):
            return f"\\{x}:{_annot(a)}.{BRK}{show_b(body)}"
        case TLam(a, body):
            return f"/\\{a}.{BRK}{show_b(body)}"
        case App(f, a):
            sf = f"({show_b(f)})" if isinstance(f, (Lam, TLam)) \
                else show_b(f)
            return f"{sf} {_arg(a)}"
        case TApp(f, ty):
            sf = f"({show_b(f)})" if isinstance(f, (Lam, TLam)) \
                else show_b(f)
            return f"{sf} [{show_type(ty)}]"


def show(t):
    return show_b(t).replace(BRK, " ")


# ---- parser ----
# Types: A, A -> B, forall A. B
# Terms: \x:A. M, /\A. M, M N, M [B], (M)

SYMBOLS = ["/\\", "->", "\\", ".", ":", "(", ")", "[", "]"]


def tokenize(src):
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

    def type_(self):
        if self.peek() == "forall":
            self.take("forall")
            a = self.take()
            self.take(".")
            return Forall(a, self.type_())
        a = self.type_atom()
        if self.peek() == "->":
            self.take("->")
            return Arrow(a, self.type_())
        return a

    def type_atom(self):
        tok = self.take()
        if tok == "(":
            ty = self.type_()
            self.take(")")
            return ty
        return TVar(tok)

    def term(self):
        if self.peek() in ("\\", "/\\"):
            return self.lam()
        t = self.atom()
        while self.peek() not in (None, ")"):
            if self.peek() in ("\\", "/\\"):
                return App(t, self.lam())
            if self.peek() == "[":
                self.take("[")
                ty = self.type_()
                self.take("]")
                t = TApp(t, ty)
            else:
                t = App(t, self.atom())
        return t

    def lam(self):
        if self.take() == "/\\":
            a = self.take()
            self.take(".")
            return TLam(a, self.term())
        x = self.take()
        self.take(":")
        a = self.type_()
        self.take(".")
        return Lam(x, a, self.term())

    def atom(self):
        tok = self.take()
        if tok == "(":
            t = self.term()
            self.take(")")
            return t
        if tok in SYMBOLS:
            raise SyntaxError(f"expected a term: {tok!r}")
        return Var(tok)


def _whole(src, rule):
    p = Parser(src)
    t = rule(p)
    if p.peek() is not None:
        raise SyntaxError(f"unexpected token: {p.peek()!r}")
    return t


def parse(src):
    return _whole(src, Parser.term)


def parse_type(src):
    return _whole(src, Parser.type_)


def check(src, ctx=None):
    # type-check a term; print it and its type (or the error)
    t = parse(src)
    ctx = {x: parse_type(ty) for x, ty in (ctx or {}).items()}
    print(fold(show_b(t)))
    try:
        ty = type_of(t, ctx)
    except TypeError_ as e:
        print(f"  type error: {e}")
        return None
    print(fold(show_type_b(ty), "  : ", "      "))
    return ty
