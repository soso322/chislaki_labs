import math

from search import TAU, fib_numbers, fibonacci_index


def L_dichotomy(L0, delta, k):
    return (L0 - delta) / 2**k + delta


def L_golden(L0, k):
    return L0 * TAU**k


def L_fibonacci(L0, m, k, delta):
    F = fib_numbers(m)
    if k <= m - 3:
        return L0 * F[m - k] / F[m]
    return L0 / F[m] + delta


def iters_dichotomy(L0, eps, delta):
    k = 0
    while L_dichotomy(L0, delta, k) > 2 * eps:
        k += 1
    return k


def iters_golden(L0, eps):
    return max(0, math.ceil(math.log(2 * eps / L0) / math.log(TAU) - 1e-12))


def nf_theory(method, L0, eps, delta=None, boundary=False):
    if delta is None:
        delta = eps / 10
    if method == "сетка":
        n = math.ceil(L0 / eps)
        return n + 1 + (1 if boundary else 0)
    if method == "дихотомия":
        return 2 * iters_dichotomy(L0, eps, delta) + 3
    if method == "золотое сечение":
        return iters_golden(L0, eps) + 4
    if method == "Фибоначчи":
        return fibonacci_index(L0, eps, delta) + 2
    raise ValueError(method)
