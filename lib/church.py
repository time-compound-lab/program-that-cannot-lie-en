# Church numerals (Chapters 2-3): n is "apply f to x n times"
from lam import Defs, Var, Lam, App, normalize, show

d = Defs()
d.define("zero", r"\f x. x")
d.define("one", r"\f x. f x")
d.define("two", r"\f x. f (f x)")
d.define("succ", r"\n f x. f (n f x)")
d.define("add", r"\m n. m succ n")
d.define("mul", r"\m n. m (add n) zero")


def to_int(t, limit=10_000):
    # if t is \f x. f (f (... x)), count the f's
    t = normalize(t, limit)
    match t:
        case Lam(f, Lam(x, body)):
            n = 0
            while isinstance(body, App):
                assert body.fn == Var(f)
                body, n = body.arg, n + 1
            assert body == Var(x)
            return n
    raise ValueError(show(t))
