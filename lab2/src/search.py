import math

TAU = (math.sqrt(5) - 1) / 2
DELTA_BUDGET = 1e-9


class Oracle:
    def __init__(self, f, budget=None):
        self.f = f
        self.budget = budget
        self.cache = {}
        self.nf = 0

    def __call__(self, x):
        if x not in self.cache:
            self.cache[x] = self.f(x)
            self.nf += 1
        return self.cache[x]

    def known(self, x):
        return x in self.cache

    def can_spend(self, need):
        return self.budget is None or self.nf + need + 1 <= self.budget


def finish(oracle, a, b, k, reason, history, eps, x_hat=None, extra=None):
    if x_hat is None:
        x_hat = (a + b) / 2
    fx = oracle(x_hat)
    res = {"x": x_hat, "fx": fx, "a": a, "b": b, "L": b - a, "iters": k, "nf": oracle.nf,
           "reason": reason, "history": history,
           "accuracy_reached": reason == "точность" and eps is not None and b - a <= 2 * eps}
    if extra:
        res.update(extra)
    return res


def compare_and_cut(a, b, c, d, fc, fd):
    if fc <= fd:
        return a, d, True
    return c, b, False


def grid_search(f, a, b, eps=None, budget=None, max_evals=10**5):
    L0 = b - a
    if eps is not None:
        n = math.ceil(L0 / eps)
    else:
        n = budget - 2
    nodes_needed = n + 1
    if nodes_needed > max_evals:
        return {"x": None, "fx": None, "a": a, "b": b, "L": None, "iters": 0,
                "nf": None, "nf_theory": nodes_needed, "reason": "превышен лимит",
                "history": [], "accuracy_reached": False}
    oracle = Oracle(f, budget)
    h = L0 / n
    xs = [a + i * h for i in range(n)] + [b]
    oracle(a)
    oracle(b)
    vals = [oracle(x) for x in xs]
    i_best = min(range(n + 1), key=lambda i: vals[i])
    lo = xs[max(i_best - 1, 0)]
    hi = xs[min(i_best + 1, n)]
    x_hat = xs[i_best] if 0 < i_best < n else None
    reason = "точность" if eps is not None else "бюджет"
    hist = [{"k": 0, "a": a, "b": b}, {"k": 1, "a": lo, "b": hi, "n": n, "i_best": i_best,
                                          "xs": xs, "values": vals}]
    if x_hat is None and not oracle.known((lo + hi) / 2) and oracle.nf >= max_evals:
        return {"x": None, "fx": None, "a": lo, "b": hi, "L": None, "iters": 1,
                "nf": oracle.nf, "nf_theory": nodes_needed + 1, "reason": "превышен лимит",
                "history": hist, "accuracy_reached": False}
    res = finish(oracle, lo, hi, 1, reason, hist, eps, x_hat, {"grid_n": n})

    res["accuracy_reached"] = eps is not None and n * eps >= L0
    return res


def dichotomy(f, a, b, eps=None, budget=None, delta=None, max_iter=10**4):
    if delta is None:
        delta = eps / 10 if eps is not None else DELTA_BUDGET
    oracle = Oracle(f, budget)
    oracle(a)
    oracle(b)
    hist = [{"k": 0, "a": a, "b": b}]
    k = 0
    while True:
        if eps is not None and b - a <= 2 * eps:
            reason = "точность"
            break
        if k >= max_iter:
            reason = "лимит итераций"
            break
        if not oracle.can_spend(2):
            reason = "бюджет"
            break
        m = (a + b) / 2
        c, d = m - delta / 2, m + delta / 2
        if not (a < c < d < b):
            reason = "округление"
            break
        fc, fd = oracle(c), oracle(d)
        a, b, left = compare_and_cut(a, b, c, d, fc, fd)
        k += 1
        hist.append({"k": k, "a": a, "b": b, "c": c, "d": d, "fc": fc, "fd": fd, "left": left})
    return finish(oracle, a, b, k, reason, hist, eps, extra={"delta": delta})


def golden_section(f, a, b, eps=None, budget=None, max_iter=10**4):
    oracle = Oracle(f, budget)
    oracle(a)
    oracle(b)
    hist = [{"k": 0, "a": a, "b": b}]
    k = 0
    if eps is not None and b - a <= 2 * eps:
        return finish(oracle, a, b, 0, "точность", hist, eps)
    if not oracle.can_spend(2):
        return finish(oracle, a, b, 0, "бюджет", hist, eps)
    c, d = b - TAU * (b - a), a + TAU * (b - a)
    fc, fd = oracle(c), oracle(d)
    while True:
        a_old, b_old = a, b
        a, b, left = compare_and_cut(a, b, c, d, fc, fd)
        k += 1
        hist.append({"k": k, "a": a, "b": b, "c": c, "d": d, "fc": fc, "fd": fd, "left": left})
        if eps is not None and b - a <= 2 * eps:
            reason = "точность"
            break
        if k >= max_iter:
            reason = "лимит итераций"
            break
        if not oracle.can_spend(1):
            reason = "бюджет"
            break

        if left:
            d, fd = c, fc
            c = b - TAU * (b - a)
            if not (a < c < d < b) or b - a >= b_old - a_old:
                reason = "округление"
                break
            fc = oracle(c)
        else:
            c, fc = d, fd
            d = a + TAU * (b - a)
            if not (a < c < d < b) or b - a >= b_old - a_old:
                reason = "округление"
                break
            fd = oracle(d)
    return finish(oracle, a, b, k, reason, hist, eps)


def fib_numbers(m):
    F = [0, 1, 1]
    while len(F) <= m:
        F.append(F[-1] + F[-2])
    return F


def fibonacci_index(L0, eps, delta):
    m = 3
    F = fib_numbers(m)
    while L0 / F[m] + delta > 2 * eps:
        m += 1
        F = fib_numbers(m)
    return m


def fibonacci_search(f, a, b, eps=None, budget=None, delta=None, m=None):
    L0 = b - a
    if delta is None:
        delta = eps / 10 if eps is not None else DELTA_BUDGET
    oracle = Oracle(f, budget)
    oracle(a)
    oracle(b)
    hist = [{"k": 0, "a": a, "b": b}]
    if eps is not None and L0 <= 2 * eps:
        return finish(oracle, a, b, 0, "точность", hist, eps, extra={"m": 0, "delta": delta})
    if m is None:
        m = fibonacci_index(L0, eps, delta) if eps is not None else budget - 2
    F = fib_numbers(m)
    k = 0
    reason = None
    j = m
    p = None
    if j >= 4:
        if not oracle.can_spend(2):
            return finish(oracle, a, b, 0, "бюджет", hist, eps, extra={"m": m, "delta": delta})
        c = a + F[j - 2] / F[j] * (b - a)
        d = a + F[j - 1] / F[j] * (b - a)
        fc, fd = oracle(c), oracle(d)
        while j >= 4:
            a, b, left = compare_and_cut(a, b, c, d, fc, fd)
            k += 1
            hist.append({"k": k, "a": a, "b": b, "c": c, "d": d, "fc": fc, "fd": fd,
                         "left": left, "j": j})
            j -= 1
            if j == 3:
                p = c if left else d
                break
            if not oracle.can_spend(1):
                reason = "бюджет"
                break
            if left:
                d, fd = c, fc
                c = a + F[j - 2] / F[j] * (b - a)
                if not (a < c < d < b):
                    reason = "округление"
                    break
                fc = oracle(c)
            else:
                c, fc = d, fd
                d = a + F[j - 1] / F[j] * (b - a)
                if not (a < c < d < b):
                    reason = "округление"
                    break
                fd = oracle(d)
    if reason is None:
        if p is None:
            if not oracle.can_spend(1):
                return finish(oracle, a, b, k, "бюджет", hist, eps, extra={"m": m, "delta": delta})
            p = (a + b) / 2
        q = p + delta
        if not oracle.can_spend(1):
            reason = "бюджет"
            x_hat = p
            return finish(oracle, a, b, k, reason, hist, eps, x_hat, {"m": m, "delta": delta})
        if not (a < p < q < b):
            return finish(oracle, a, b, k, "округление", hist, eps, p, {"m": m, "delta": delta})
        fp, fq = oracle(p), oracle(q)
        a, b, left = compare_and_cut(a, b, p, q, fp, fq)
        k += 1
        hist.append({"k": k, "a": a, "b": b, "c": p, "d": q, "fc": fp, "fd": fq, "left": left,
                     "j": 3})
        reason = "точность" if eps is not None else "бюджет"
        if eps is not None and b - a > 2 * eps:
            reason = "округление"
    return finish(oracle, a, b, k, reason, hist, eps, extra={"m": m, "delta": delta})


def parabola_vertex(x1, f1, x2, f2, x3, f3):
    r = (x2 - x1) * (f2 - f3)
    s = (x2 - x3) * (f2 - f1)
    p = (x2 - x3) * s - (x2 - x1) * r
    q = 2 * (r - s)
    return p, q


def second_difference(x1, f1, x2, f2, x3, f3):
    xs = sorted([(x1, f1), (x2, f2), (x3, f3)])
    (u1, g1), (u2, g2), (u3, g3) = xs
    return ((g3 - g2) / (u3 - u2) - (g2 - g1) / (u2 - u1)) / (u3 - u1)


def brent(f, a, b, eps, max_iter=1000):
    CG = (3 - math.sqrt(5)) / 2
    tol = eps / 2
    oracle = Oracle(f)
    oracle(a)
    oracle(b)
    x = w = v = a + CG * (b - a)
    fx = fw = fv = oracle(x)
    d = e = 0.0
    hist = [{"k": 0, "a": a, "b": b, "x": x, "type": "start"}]
    k = 0
    reason = "лимит итераций"
    while k < max_iter:
        m = (a + b) / 2
        if max(x - a, b - x) <= eps:
            reason = "точность"
            break
        step = "golden"
        if abs(e) > tol and len({x, w, v}) == 3:
            p, q = parabola_vertex(v, fv, x, fx, w, fw)
            if q < 0:
                p, q = -p, -q
            convex = second_difference(v, fv, x, fx, w, fw) > 0
            e_prev, e = e, d

            if convex and q != 0 and abs(p) < abs(0.5 * q * e_prev) and q * (a - x) < p < q * (b - x):
                d = p / q
                u = x + d
                if u - a < 2 * tol or b - u < 2 * tol:
                    d = tol if x < m else -tol
                step = "parabolic"
        if step == "golden":
            e = (a - x) if x >= m else (b - x)
            d = CG * e
        u = x + d if abs(d) >= tol else x + (tol if d > 0 else -tol)
        if not (a < u < b):
            step = "golden"
            e = (a - x) if x >= m else (b - x)
            d = CG * e
            u = x + d
        fu = oracle(u)
        if fu <= fx:
            if u >= x:
                a = x
            else:
                b = x
            v, fv, w, fw, x, fx = w, fw, x, fx, u, fu
        else:
            if u < x:
                a = u
            else:
                b = u
            if fu <= fw or w == x:
                v, fv, w, fw = w, fw, u, fu
            elif fu <= fv or v == x or v == w:
                v, fv = u, fu
        k += 1
        hist.append({"k": k, "a": a, "b": b, "x": x, "u": u, "type": step})
    res = finish(oracle, a, b, k, reason, hist, eps, x_hat=x)
    res["accuracy_reached"] = reason == "точность"
    res["steps"] = [h["type"] for h in hist[1:]]
    return res


METHODS = {"сетка": grid_search, "дихотомия": dichotomy, "золотое сечение": golden_section,
           "Фибоначчи": fibonacci_search}
