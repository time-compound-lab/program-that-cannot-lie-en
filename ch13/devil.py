# excluded middle A + ~A in continuation-passing style
# instead of returning v, pass v to the rest, k


def lem(k):
    # first answer "~A": a function that takes an A
    def not_a(a):
        print("  (the devil turns back time)")
        return k(("left", a))
    return k(("right", not_a))


def client(choice):
    # the rest of the computation after lem answers
    tag, v = choice
    if tag == "left":
        return f"got an A: {v}"
    print('Devil: "Give me an A; I grant any wish."')
    a = "a billion dollars"
    print(f"You work for {a} and hand it over")
    return v(a)


print(lem(client))

# ---- Output ----
# Devil: "Give me an A; I grant any wish."
# You work for a billion dollars and hand it over
#   (the devil turns back time)
# got an A: a billion dollars
