# Church numerals in Python's lambda, too
zero = lambda f: lambda x: x
succ = lambda n: lambda f: lambda x: f(n(f)(x))
add = lambda m: lambda n: m(succ)(n)
mul = lambda m: lambda n: m(add(n))(zero)

def to_int(n):
    return n(lambda k: k + 1)(0)

two = succ(succ(zero))
three = succ(two)
print(to_int(add(two)(three)),
      to_int(mul(two)(three)))
# n is itself a for loop that repeats f n times
print(three(lambda s: s + "!")("hi"))

# ---- Output ----
# 5 6
# hi!!!
