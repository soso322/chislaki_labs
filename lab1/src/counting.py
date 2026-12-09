K_SPARSE = 500


def check_params(a, b, c):
    if b < 2:
        raise ValueError("нужно b >= 2")
    if not (0 <= a < b and 0 <= c < b):
        raise ValueError("нужно 0 <= a, c <= b - 1")


def count_naive(a: int, b: int, c: int) -> int:
    check_params(a, b, c)
    n = 0
    for y in range(b):
        r = 1
        for _ in range(y):
            r = r * a % b
        if r == c:
            n += 1
    return n


def count_fastpow(a: int, b: int, c: int) -> int:
    check_params(a, b, c)
    n = 0
    for y in range(b):
        if pow(a, y, b) == c:
            n += 1
    return n


def count_iter(a: int, b: int, c: int) -> int:
    check_params(a, b, c)
    n = 0
    r = 1
    for y in range(b):
        if r == c:
            n += 1
        r = r * a % b
    return n


def sparse_set(b, k=K_SPARSE):
    ys = []
    for i in range(k):
        y = i * (b - 1) // (k - 1)
        if not ys or y != ys[-1]:
            ys.append(y)
    return ys


def count_sp_naive(a: int, b: int, c: int, k: int = K_SPARSE) -> int:
    check_params(a, b, c)
    n = 0
    for y in sparse_set(b, k):
        r = 1
        for _ in range(y):
            r = r * a % b
        if r == c:
            n += 1
    return n


def count_sp_fastpow(a: int, b: int, c: int, k: int = K_SPARSE) -> int:
    check_params(a, b, c)
    n = 0
    for y in sparse_set(b, k):
        if pow(a, y, b) == c:
            n += 1
    return n


def count_sp_iter(a: int, b: int, c: int, k: int = K_SPARSE) -> int:
    check_params(a, b, c)
    ys = sparse_set(b, k)
    n = 0
    j = 0
    r = 1
    for y in range(b):
        if y == ys[j]:
            if r == c:
                n += 1
            j += 1
            if j == len(ys):
                break
        r = r * a % b
    return n


FULL = {"count_naive": count_naive, "count_fastpow": count_fastpow, "count_iter": count_iter}
SPARSE = {"count_sp_naive": count_sp_naive, "count_sp_fastpow": count_sp_fastpow,
          "count_sp_iter": count_sp_iter}
