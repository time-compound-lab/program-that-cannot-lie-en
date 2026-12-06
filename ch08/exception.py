from typing import NoReturn


def refute(a) -> NoReturn:
    raise ValueError("impossible")


try:
    refute(42)
except ValueError:
    print("we came back")

# ---- Output ----
# we came back
