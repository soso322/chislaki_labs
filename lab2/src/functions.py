C = 0.37
R = 0.4
A0, B0 = -2.0, 2.0


def f1(x):
    return x


def f2(x):
    return -x


def f3(x):
    return (x - C) ** 2


def f4(x):
    return abs(x - C)


def f5(x):
    return (x - C) ** 4


def f6(x):
    return max(abs(x - C) - R, 0.0) ** 2


def f0(x):
    return 1.0


def f_boundary(x):
    return (x - 2.0) ** 2


def g(x):
    return min((x - 1.2) ** 2, (x + 0.8) ** 2 + 0.15)


INFO = {
    "f1": (f1, -2.0, (-2.0, -2.0)),
    "f2": (f2, -2.0, (2.0, 2.0)),
    "f3": (f3, 0.0, (C, C)),
    "f4": (f4, 0.0, (C, C)),
    "f5": (f5, 0.0, (C, C)),
    "f6": (f6, 0.0, (C - R, C + R)),
    "f0": (f0, 1.0, (-2.0, 2.0)),
    "(x-2)^2": (f_boundary, 0.0, (2.0, 2.0)),
}

MAIN = ["f1", "f2", "f3", "f4", "f5", "f6"]


def dist_to_set(x, lo, hi):
    if x < lo:
        return lo - x
    if x > hi:
        return x - hi
    return 0.0
