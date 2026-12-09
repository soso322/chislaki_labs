import math


def perturbations(a, b, c):
    out = [("a+1", ((a + 1) % b, b, c)),
           ("a-1", ((a - 1) % b, b, c)),
           ("c+1", (a, b, (c + 1) % b)),
           ("c-1", (a, b, (c - 1) % b))]
    for name, b2 in (("b+1", b + 1), ("b-1", b - 1)):
        if b2 >= 2:
            out.append((name, (a % b2, b2, c % b2)))
    return out


def rel_param_change(p, p2):
    return max(abs(q - x) / max(abs(x), 1) for x, q in zip(p, p2))


def sensitivity(p, p2, n0, n1):
    den = rel_param_change(p, p2)
    if den == 0:
        return None
    return (abs(n1 - n0) / max(n0, 1)) / den


def strict_sensitivity(p, p2, n0, n1):
    den = rel_param_change(p, p2)
    if den == 0:
        return None
    if n0 == 0:
        return None if n1 == 0 else math.inf
    return (abs(n1 - n0) / n0) / den


def kappa_lab(p, count):
    n0 = count(*p)
    rows = []
    best = 0.0
    for name, p2 in perturbations(*p):
        n1 = count(*p2)
        s = sensitivity(p, p2, n0, n1)
        rows.append((name, p2, n1, s))
        if s is not None and s > best:
            best = s
    return best, n0, rows
