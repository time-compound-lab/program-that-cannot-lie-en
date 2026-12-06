# A type checker for the simply typed lambda calculus (Ch. 4-11)
# Types: variables, arrows (Ch. 4), * and + (Ch. 7), Void, Unit
# (Ch. 8)
# Terms: var, lambda, app; pair, fst, snd; inl, inr, case;
# absurd, unit
from dataclasses import dataclass

# the longest line when folding output to the page width,
# and the mark for where a line may be folded
WIDTH = 54
BRK = "\x01"


# ---- types ----

@dataclass(frozen=True)
class TVar:            # type variables A, B, ...
    name: str


@dataclass(frozen=True)
class Arrow:           # A -> B
    dom: object
    cod: object


@dataclass(frozen=True)
class Prod:            # A * B (Ch. 7)
    left: object
    right: object


@dataclass(frozen=True)
class Sum:             # A + B (Ch. 7)
    left: object
    right: object


@dataclass(frozen=True)
class Void:            # no values (Ch. 8)
    pass


@dataclass(frozen=True)
class UnitT:           # exactly one value (Ch. 8)
    pass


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
class Inl:             # inl[B] a  :  A + B
    other: object
    val: object


@dataclass(frozen=True)
class Inr:             # inr[A] b  :  A + B
    other: object
    val: object


@dataclass(frozen=True)
class Case:            # case s of inl x => l
                       #        | inr y => r
    scrut: object
    lname: str
    lbody: object
    rname: str
    rbody: object


@dataclass(frozen=True)
class Absurd:          # absurd[A] v  :  A  (v : Void)
    ty: object
    val: object


@dataclass(frozen=True)
class Unit:            # unit : Unit
    pass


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
            if tf.dom != ta:
                want = show_type(tf.dom)
                got = show_type(ta)
                raise TypeError_(
                    f"{show(f)} expects {want}, "
                    f"but {show(arg)} has {got}")
            return tf.cod
        case Pair(a, b):
            ta, tb = type_of(a, ctx), type_of(b, ctx)
            return Prod(ta, tb)
        case Fst(p) | Snd(p):
            tp = type_of(p, ctx)
            if not isinstance(tp, Prod):
                raise TypeError_(
                    f"{show(p)} is not a pair")
            if isinstance(t, Fst):
                return tp.left
            return tp.right
        case Inl(other, v):
            return Sum(type_of(v, ctx), other)
        case Inr(other, v):
            return Sum(other, type_of(v, ctx))
        case Case(s, x, left, y, right):
            ts = type_of(s, ctx)
            if not isinstance(ts, Sum):
                raise TypeError_(
                    f"{show(s)} is not a sum")
            tl = type_of(left, {**ctx, x: ts.left})
            tr = type_of(right, {**ctx, y: ts.right})
            if tl != tr:
                a, b = show_type(tl), show_type(tr)
                raise TypeError_(
                    "the branches differ: "
                    f"{a} and {b}")
            return tl
        case Absurd(ty, v):
            tv = type_of(v, ctx)
            if tv != Void():
                raise TypeError_(
                    f"expected Void: {show_type(tv)}")
            return ty
        case Unit():
            return UnitT()


# ---- free variables and substitution (for Ch. 11) ----

def free_vars(t):
    match t:
        case Var(x):
            return {x}
        case Lam(x, _, body):
            return free_vars(body) - {x}
        case App(f, a) | Pair(f, a):
            return free_vars(f) | free_vars(a)
        case Fst(p) | Snd(p) | Inl(_, p) | Inr(_, p) \
                | Absurd(_, p):
            return free_vars(p)
        case Case(s, x, l, y, r):
            return (free_vars(s) | (free_vars(l) - {x})
                    | (free_vars(r) - {y}))
    return set()


def fresh(x, avoid):
    while x in avoid:
        x = x + "'"
    return x


def _rename(x, body, s, y):
    # rename the bound variable x if it clashes with s
    # (the new name must not be y, the variable being replaced)
    if x in free_vars(s):
        x2 = fresh(x, free_vars(s) | free_vars(body) | {y})
        return x2, subst(body, x, Var(x2))
    return x, body


def subst(t, x, s):
    # replace the free x in t with s
    match t:
        case Var(y):
            return s if y == x else t
        case Lam(y, a, body):
            if y == x:
                return t
            y, body = _rename(y, body, s, x)
            return Lam(y, a, subst(body, x, s))
        case App(f, a):
            return App(subst(f, x, s), subst(a, x, s))
        case Pair(a, b):
            return Pair(subst(a, x, s), subst(b, x, s))
        case Fst(p):
            return Fst(subst(p, x, s))
        case Snd(p):
            return Snd(subst(p, x, s))
        case Inl(o, v):
            return Inl(o, subst(v, x, s))
        case Inr(o, v):
            return Inr(o, subst(v, x, s))
        case Absurd(ty, v):
            return Absurd(ty, subst(v, x, s))
        case Case(sc, y, l, z, r):
            sc = subst(sc, x, s)
            if y != x:
                y, l = _rename(y, l, s, x)
                l = subst(l, x, s)
            if z != x:
                z, r = _rename(z, r, s, x)
                r = subst(r, x, s)
            return Case(sc, y, l, z, r)
    return t


# ---- reducing proofs (Ch. 11) ----

def step(t):
    # remove one detour (intro, then elim), else None
    match t:
        case App(Lam(x, _, body), a):
            return subst(body, x, a)
        case Fst(Pair(a, _)):
            return a
        case Snd(Pair(_, b)):
            return b
        case Case(Inl(_, v), x, l, _, _):
            return subst(l, x, v)
        case Case(Inr(_, v), _, _, y, r):
            return subst(r, y, v)
    # look inside (from the left)
    match t:
        case Lam(x, a, body):
            b2 = step(body)
            return None if b2 is None else Lam(x, a, b2)
        case App(f, a) | Pair(f, a):
            f2 = step(f)
            if f2 is not None:
                return type(t)(f2, a)
            a2 = step(a)
            return None if a2 is None else type(t)(f, a2)
        case Fst(p) | Snd(p):
            p2 = step(p)
            return None if p2 is None else type(t)(p2)
        case Inl(o, v) | Inr(o, v) | Absurd(o, v):
            v2 = step(v)
            return None if v2 is None else type(t)(o, v2)
        case Case(s, x, l, y, r):
            for i, part in enumerate((s, l, r)):
                p2 = step(part)
                if p2 is not None:
                    parts = [s, l, r]
                    parts[i] = p2
                    return Case(parts[0], x, parts[1],
                                y, parts[2])
    return None


def normalize(t, limit=10_000, trace=False):
    for n in range(limit):
        if trace:
            print(fold(show_b(t), f"{n}: ", "   "))
            print(fold(show_type_b(type_of(t)), "   : ",
                       "      "))
        t2 = step(t)
        if t2 is None:
            return t
        t = t2
    raise RuntimeError(f"does not halt in {limit} steps")


# ---- printing ----
# show_b / show_type_b put BRK where a line may be folded;
# show / show_type turn each BRK into a space.

def _neg(ty):
    return isinstance(ty, Arrow) and ty.cod == Void()


def _type_atom(ty):
    # can this type stand inside an operator without parentheses?
    return isinstance(ty, (TVar, Void, UnitT)) or _neg(ty)


def show_type_b(ty, top=True):
    sep = BRK if top else " "
    match ty:
        case TVar(x):
            return x
        case Void():
            return "Void"
        case UnitT():
            return "Unit"
        case Arrow(a, b) if _neg(ty):
            return "~" + _wrap_type(a, _type_atom(a))
        case Arrow(a, b):
            sa = _wrap_type(a, _type_atom(a))
            return f"{sa} ->{sep}{show_type_b(b, top)}"
        case Prod(a, b):
            return " * ".join(
                _wrap_type(x, _type_atom(x)) for x in (a, b))
        case Sum(a, b):
            return " + ".join(
                _wrap_type(x, _type_atom(x)
                           or isinstance(x, Prod))
                for x in (a, b))


def _wrap_type(ty, bare):
    s = show_type_b(ty, top=False)
    return s if bare else f"({s})"


def show_type(ty):
    return show_type_b(ty).replace(BRK, " ")


def _annot(ty):
    # the A of \x:A.; arrow types get parentheses
    s = show_type(ty)
    if isinstance(ty, Arrow) and not _neg(ty):
        return f"({s})"
    return s


def _app_like(t):
    return isinstance(t, (App, Fst, Snd, Inl, Inr, Absurd))


def _arg(t):
    s = show_b(t)
    if _app_like(t) or isinstance(t, (Lam, Case)):
        return f"({s})"
    return s


def show_b(t):
    match t:
        case Var(x):
            return x
        case Unit():
            return "unit"
        case Lam(x, a, body):
            return f"\\{x}:{_annot(a)}.{BRK}{show_b(body)}"
        case App(f, a):
            sf = f"({show_b(f)})" if isinstance(f, (Lam, Case)) \
                else show_b(f)
            return f"{sf} {_arg(a)}"
        case Pair(a, b):
            return f"({show_b(a)}, {show_b(b)})"
        case Fst(p):
            return f"fst {_arg(p)}"
        case Snd(p):
            return f"snd {_arg(p)}"
        case Inl(o, v):
            return f"inl[{show_type(o)}] {_arg(v)}"
        case Inr(o, v):
            return f"inr[{show_type(o)}] {_arg(v)}"
        case Absurd(ty, v):
            return f"absurd[{show_type(ty)}] {_arg(v)}"
        case Case(s, x, l, y, r):
            return (f"case {show_b(s)} of{BRK}inl {x} => "
                    f"{show_b(l)}{BRK}| inr {y} => {show_b(r)}")


def show(t):
    return show_b(t).replace(BRK, " ")


def fold(s, first="", cont="  ", width=WIDTH):
    # fold only at BRK, keeping each line within width
    parts = s.split(BRK)
    lines, cur = [], first + parts[0]
    for p in parts[1:]:
        if len(cur) + 1 + len(p) <= width:
            cur += " " + p
        else:
            lines.append(cur)
            cur = cont + p
    lines.append(cur)
    return "\n".join(lines)


# ---- parser ----
# Types: A, A -> B, A * B, A + B, ~A (short for A -> Void),
#        Void, Unit
# Terms: \x:A. M, M N, (a, b), fst p, snd p, inl[B] a, inr[A] b,
#        case s of inl x => L | inr y => R, absurd[A] v, unit

SYMBOLS = ["=>", "->", "\\", ".", ":", "(", ")", ",", "[", "]",
           "*", "+", "~", "|"]
KEYWORDS = {"fst", "snd", "inl", "inr", "case", "of", "absurd",
            "unit"}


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

    # types: -> binds weakest (to the right), then +, *, ~
    def type_(self):
        a = self.sum_()
        if self.peek() == "->":
            self.take("->")
            return Arrow(a, self.type_())
        return a

    def sum_(self):
        a = self.prod_()
        while self.peek() == "+":
            self.take("+")
            a = Sum(a, self.prod_())
        return a

    def prod_(self):
        a = self.neg_()
        while self.peek() == "*":
            self.take("*")
            a = Prod(a, self.neg_())
        return a

    def neg_(self):
        if self.peek() == "~":
            self.take("~")
            return Arrow(self.neg_(), Void())
        return self.type_atom()

    def type_atom(self):
        tok = self.take()
        if tok == "(":
            ty = self.type_()
            self.take(")")
            return ty
        if tok == "Void":
            return Void()
        if tok == "Unit":
            return UnitT()
        return TVar(tok)

    # terms: lambda and case extend as far right as possible
    STOP = (None, ")", ",", "|", "of", "]")

    def term(self):
        if self.peek() == "\\":
            return self.lam()
        if self.peek() == "case":
            return self.case()
        t = self.app_item()
        while self.peek() not in self.STOP:
            if self.peek() in ("\\", "case"):
                return App(t, self.term())
            t = App(t, self.app_item())
        return t

    def lam(self):
        self.take("\\")
        x = self.take()
        self.take(":")
        a = self.type_()
        self.take(".")
        return Lam(x, a, self.term())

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

    def bracket_type(self):
        self.take("[")
        ty = self.type_()
        self.take("]")
        return ty

    def app_item(self):
        # one item of an application; fst, inl[B] take one argument
        tok = self.peek()
        if tok in ("fst", "snd"):
            self.take()
            p = self.atom()
            return Fst(p) if tok == "fst" else Snd(p)
        if tok in ("inl", "inr", "absurd"):
            self.take()
            ty = self.bracket_type()
            v = self.atom()
            return {"inl": Inl, "inr": Inr,
                    "absurd": Absurd}[tok](ty, v)
        return self.atom()

    def atom(self):
        tok = self.peek()
        if tok == "(":
            self.take("(")
            t = self.term()
            if self.peek() == ",":
                self.take(",")
                u = self.term()
                self.take(")")
                return Pair(t, u)
            self.take(")")
            return t
        if tok in ("\\", "case"):
            return self.term()
        if tok in ("fst", "snd", "inl", "inr", "absurd"):
            return self.app_item()
        self.take()
        if tok == "unit":
            return Unit()
        if tok in KEYWORDS or tok in SYMBOLS:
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


# ---- a small tool for display (Ch. 4 on) ----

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
