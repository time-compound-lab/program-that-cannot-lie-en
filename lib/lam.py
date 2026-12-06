# An evaluator for the untyped lambda calculus (Chapters 1-3)
# Terms: variables, abstractions, applications. The only rule: beta.
from dataclasses import dataclass


# ---- terms ----

@dataclass(frozen=True)
class Var:
    name: str


@dataclass(frozen=True)
class Lam:
    param: str
    body: object


@dataclass(frozen=True)
class App:
    fn: object
    arg: object


# ---- free variables and renaming ----

def free_vars(t):
    match t:
        case Var(x):
            return {x}
        case App(f, a):
            return free_vars(f) | free_vars(a)
        case Lam(x, body):
            return free_vars(body) - {x}


def fresh(x, avoid):
    # make a name not in avoid by adding ' to x
    while x in avoid:
        x = x + "'"
    return x


# ---- substitution and beta-reduction ----

def subst(t, x, s):
    # replace the free x in t with s
    match t:
        case Var(y):
            return s if y == x else t
        case App(f, a):
            return App(subst(f, x, s), subst(a, x, s))
        case Lam(y, body):
            if y == x:
                return t          # x is bound here
            if y in free_vars(s):
                # rename y to avoid a name clash
                avoid = free_vars(s) | free_vars(body)
                y2 = fresh(y, avoid | {x})
                body = subst(body, y, Var(y2))
                y = y2
            return Lam(y, subst(body, x, s))


def step(t):
    # reduce leftmost-outermost redex; None if none
    match t:
        case App(Lam(x, body), a):
            return subst(body, x, a)
        case App(f, a):
            f2 = step(f)
            if f2 is not None:
                return App(f2, a)
            a2 = step(a)
            if a2 is not None:
                return App(f, a2)
            return None
        case Lam(x, body):
            b2 = step(body)
            return None if b2 is None else Lam(x, b2)
        case Var(_):
            return None


class NoNormalForm(Exception):
    pass


def normalize(t, limit=10_000, trace=False):
    for n in range(limit):
        if trace:
            print(f"{n:3}: {show(t)}")
        t2 = step(t)
        if t2 is None:
            return t
        t = t2
    raise NoNormalForm(
        f"does not halt in {limit} steps")


# ---- named definitions (Ch. 2) ----

class Defs(dict):
    # name a closed term for use in later definitions
    def define(self, name, src):
        self[name] = self.term(src)

    def term(self, src):
        t = parse(src)
        for x in free_vars(t) & self.keys():
            t = subst(t, x, self[x])
        return t


# ---- parser ----
# Syntax: \x y. M (a backslash for lambda), M N (application), (M)

def tokenize(src):
    toks, i = [], 0
    while i < len(src):
        c = src[i]
        if c.isspace():
            i += 1
        elif c in "\\.()":
            toks.append(c)
            i += 1
        elif c.isalnum() or c == "_":
            j = i
            while j < len(src) and (src[j].isalnum()
                                    or src[j] in "_'"):
                j += 1
            toks.append(src[i:j])
            i = j
        else:
            raise SyntaxError(f"unreadable character: {c!r}")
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
        # a term is an abstraction or a sequence of applications
        # (a lambda extends as far to the right as possible)
        if self.peek() == "\\":
            self.take("\\")
            params = []
            while self.peek() != ".":
                params.append(self.take())
            self.take(".")
            body = self.term()
            for x in reversed(params):
                body = Lam(x, body)
            return body
        t = self.atom()
        while self.peek() not in (None, ")"):
            if self.peek() == "\\":
                return App(t, self.term())
            t = App(t, self.atom())
        return t

    def atom(self):
        if self.peek() == "(":
            self.take("(")
            t = self.term()
            self.take(")")
            return t
        tok = self.take()
        if tok in ("\\", ".", ")"):
            raise SyntaxError(f"expected a term: {tok!r}")
        return Var(tok)


def parse(src):
    p = Parser(src)
    t = p.term()
    if p.peek() is not None:
        raise SyntaxError(f"unexpected token: {p.peek()!r}")
    return t


# ---- printing ----

def show(t):
    match t:
        case Var(x):
            return x
        case Lam():
            params = []
            while isinstance(t, Lam):
                params.append(t.param)
                t = t.body
            return "\\" + " ".join(params) + ". " + show(t)
        case App(f, a):
            sf = f"({show(f)})" if isinstance(f, Lam) \
                else show(f)
            sa = show(a) if isinstance(a, Var) \
                else f"({show(a)})"
            return f"{sf} {sa}"
