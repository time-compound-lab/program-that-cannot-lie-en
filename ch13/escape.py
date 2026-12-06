# a continuation as a one-shot escape by exception
class Escape(Exception):
    def __init__(self, value):
        self.value = value


def callcc(f):
    # give f a function k that jumps to the rest
    class Mine(Escape):
        pass

    def k(v):
        raise Mine(v)
    try:
        return f(k)
    except Mine as e:
        return e.value


def product(xs):
    def body(k):
        r = 1
        for x in xs:
            if x == 0:
                k(0)          # return 0 at once
            r *= x
        return r
    return callcc(body)


print(product([3, 4, 5]), product([3, 0, 5]))

# ---- Output ----
# 60 0
