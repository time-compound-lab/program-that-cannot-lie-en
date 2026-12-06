# Decide in finite time whether a formula is provable in
# intuitionistic propositional logic (Ch. 12)
# Dyckhoff's G4ip (1992): every rule makes the sequent smaller.
from stlc import TVar, Arrow, Prod, Sum, Void, UnitT


def provable(goal, hyps=()):
    return search(frozenset(hyps), goal)


def search(gamma, goal):
    # 1. first the always-safe (invertible) rules
    if goal in gamma or Void() in gamma:
        return True
    if isinstance(goal, UnitT):
        return True
    if isinstance(goal, Prod):
        return (search(gamma, goal.left)
                and search(gamma, goal.right))
    if isinstance(goal, Arrow):
        return search(gamma | {goal.dom}, goal.cod)
    for h in gamma:
        rest = gamma - {h}
        match h:
            case Prod(a, b):
                return search(rest | {a, b}, goal)
            case Sum(a, b):
                return (search(rest | {a}, goal)
                        and search(rest | {b}, goal))
            case Arrow(TVar() as p, b) if p in gamma:
                return search(rest | {b}, goal)
            case Arrow(Prod(c, d), b):
                h2 = Arrow(c, Arrow(d, b))
                return search(rest | {h2}, goal)
            case Arrow(Sum(c, d), b):
                hs = {Arrow(c, b), Arrow(d, b)}
                return search(rest | hs, goal)
            case Arrow(Void(), _):
                return search(rest, goal)
            case Arrow(UnitT(), b):
                return search(rest | {b}, goal)
    # 2. rules with a choice: one success suffices
    if isinstance(goal, Sum):
        if search(gamma, goal.left) or \
                search(gamma, goal.right):
            return True
    for h in gamma:
        match h:
            case Arrow(Arrow(c, d), b):
                rest = gamma - {h}
                db = Arrow(d, b)
                if (search(rest | {db}, Arrow(c, d))
                        and search(rest | {b}, goal)):
                    return True
    return False
