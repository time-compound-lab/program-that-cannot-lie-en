# the type Bad, wrapping "a function negating itself"
import sys
from dataclasses import dataclass
from typing import Callable, NoReturn

sys.setrecursionlimit(100)


@dataclass
class Bad:
    f: "Callable[[Bad], NoReturn]"      # Bad -> Void


def not_bad(b: Bad) -> NoReturn:        # Bad -> Void
    return b.f(b)


bad = Bad(not_bad)                      # Bad
try:
    not_bad(bad)                        # Void?
except RecursionError:
    print("RecursionError: no value of Void")

# ---- Output ----
# RecursionError: no value of Void
