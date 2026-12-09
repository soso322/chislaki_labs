from counting import sparse_set


def binpow(a, y, b):
    result = 1
    base = a % b
    mults = 0
    while y > 0:
        if y & 1:
            result = result * base % b
            mults += 1
        y >>= 1
        if y > 0:
            base = base * base % b
            mults += 1
    return result, mults


def mults_naive(ys):
    return sum(ys)


def mults_fastpow(ys, a=2, b=10**9 + 7):
    return sum(binpow(a, y, b)[1] for y in ys)


def mults_iter(b):
    return b


def mults_fastpow_formula(y):
    if y == 0:
        return 0
    return bin(y).count("1") + y.bit_length() - 1


def full_counts(b):
    ys = range(b)
    return {"naive": mults_naive(ys), "fastpow": mults_fastpow(ys), "iter": mults_iter(b)}


def sparse_counts(b, k=500):
    ys = sparse_set(b, k)
    return {"naive": mults_naive(ys),
            "fastpow": sum(mults_fastpow_formula(y) for y in ys),
            "iter": ys[-1]}
