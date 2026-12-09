import csv
import math
import os
import random
import statistics
import time
from collections import Counter

from counting import SPARSE, count_sp_naive, count_sp_fastpow, count_sp_iter, sparse_set
from opcount import sparse_counts
from sensitivity import kappa_lab

HERE = os.path.dirname(__file__)
DATA = os.path.join(HERE, "..", "data")
os.makedirs(DATA, exist_ok=True)

LIMIT = 60.0
SAFETY = 2.0


def task1():
    rng = random.Random(2026)
    bs = [2, 10, 499, 500, 501, 1000, 1009, 4096, 10007, 65536, 99991, 10**5]
    rows = []
    for b in bs:
        pairs = [(2 % b, 1 % b), (3 % b, 1 % b)] + [(rng.randrange(b), rng.randrange(b)) for _ in range(2)]
        for a, c in pairs:
            vals = [fn(a, b, c) for fn in SPARSE.values()]
            rows.append([a, b, c, *vals, len(set(vals)) == 1])
            assert len(set(vals)) == 1, (a, b, c, vals)
    with open(os.path.join(DATA, "sparse_agreement.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["a", "b", "c", *SPARSE, "equal"])
        w.writerows(rows)
    print("sparse agreement:", len(rows), "points, all equal")


def task2():
    a, c = 2, 1
    exps = [3, 5, 7, 9, 12, 15]
    ops_key = {"count_sp_naive": "naive", "count_sp_fastpow": "fastpow", "count_sp_iter": "iter"}
    rows = []
    for name, fn in SPARSE.items():
        last = None
        for e in exps:
            b = 10**e
            ops = sparse_counts(b)[ops_key[name]]
            if last is not None:
                lb, lt = last
                pred = lt * ops / sparse_counts(lb)[ops_key[name]]
            else:
                pred = 0.0
            if pred > LIMIT / SAFETY:
                rows.append([name, b, "extrapolated", "", pred, ops, ""])
                print(name, "1e%d" % e, "НЕ ВЫПОЛНЯЛСЯ, оценка %.4g с" % pred)
                continue
            repeats = 3 if pred > 1 else 7
            times = []
            res = None
            for _ in range(repeats):
                t0 = time.perf_counter()
                res = fn(a, b, c)
                times.append(time.perf_counter() - t0)
            m = statistics.median(times)
            last = (b, m)
            rows.append([name, b, "measured", m, pred, ops, res])
            print(name, "1e%d" % e, "%.4g с" % m, "N_sp =", res)

    for name, fn, b in (("count_sp_naive", count_sp_naive, 10**6), ("count_sp_iter", count_sp_iter, 10**8)):
        t0 = time.perf_counter()
        res = fn(a, b, c)
        t = time.perf_counter() - t0
        ops = sparse_counts(b)[ops_key[name]]
        ref = [r for r in rows if r[0] == name and r[2] == "measured"][-1]
        pred = ref[3] * ops / ref[5]
        rows.append([name, b, "validation", t, pred, ops, res])
        print(name, b, "проверочный замер %.4g с, прогноз %.4g с" % (t, pred))
    with open(os.path.join(DATA, "timing_sparse.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["impl", "b", "status", "median_s", "predicted_s", "mults", "N_sp"])
        w.writerows(rows)
    plot_sparse(rows)


def plot_sparse(rows):
    from plotstyle import plt, COLORS, MARKERS, save
    fig, ax = plt.subplots(figsize=(5.6, 3.4))
    for name in SPARSE:
        short = name.split("_")[2]
        meas = [(r[1], r[3]) for r in rows if r[0] == name and r[2] == "measured"]
        extr = [(r[1], r[4]) for r in rows if r[0] == name and r[2] == "extrapolated"]
        val = [(r[1], r[3]) for r in rows if r[0] == name and r[2] == "validation"]
        ax.loglog(*zip(*meas), color=COLORS[short], marker=MARKERS[short], ms=5, lw=1.4, label=name)
        if extr:
            xs = [meas[-1][0]] + [x for x, _ in extr]
            ys = [meas[-1][1]] + [y for _, y in extr]
            ax.loglog(xs, ys, color=COLORS[short], ls="--", lw=1.0, marker=MARKERS[short],
                      mfc="white", ms=5)
        if val:
            ax.loglog(*zip(*val), ls="none", marker="x", color=COLORS[short], ms=6)
    ax.axhline(LIMIT, color="0.4", lw=0.8, ls=":")
    ax.text(1.2e3, LIMIT * 1.6, "60 с", color="0.3", fontsize=8)
    ax.set_xlabel("b")
    ax.set_ylabel("время, с")
    ax.legend(frameon=False, loc="upper left")
    save(fig, os.path.join(HERE, "..", "figures", "timing_sparse.pdf"))


def task3():
    rows = []
    for e in (6, 9, 12):
        b = 10**e
        ys = sparse_set(b)
        c_hit = pow(3, ys[250], b)
        for p in ((2, b, 1), (3, b, 1), (3, b, c_hit), (b - 1, b, 1)):
            k, n0, pr = kappa_lab(p, count_sp_fastpow)
            for name, p2, n1, s in pr:
                rows.append([e, p[0], p[2], n0, name, n1, s, k])
            print("b=1e%d" % e, p[0], p[2], "N_sp =", n0, "kappa =", k, [(r[0], r[2]) for r in pr])
    with open(os.path.join(DATA, "kappa_sparse.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["log10_b", "a", "c", "N_sp", "perturbation", "N2", "S", "kappa"])
        w.writerows(rows)


def task4():
    b, c = 10**12, 1
    special = [0, 1, 2, 3, 5, 7, 10, 11, 13, 999, 10**6 + 1, b // 2 + 1, b - 1]
    rows = []
    for a in special:
        n = count_sp_fastpow(a, b, c)
        rows.append([a, math.gcd(a, b), n])
        print("a =", a, "gcd =", math.gcd(a, b), "N_sp =", n)
    rng = random.Random(7)
    dist_coprime = Counter()
    dist_noncoprime = Counter()
    for _ in range(300):
        a = rng.randrange(b)
        n = count_sp_fastpow(a, b, c)
        (dist_coprime if math.gcd(a, 10) == 1 else dist_noncoprime)[n] += 1
    with open(os.path.join(DATA, "b1e12_c1.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["a", "gcd_a_b", "N_sp"])
        w.writerows(rows)
        w.writerow([])
        w.writerow(["random_sample", "N_sp", "count"])
        for n, cnt in sorted(dist_coprime.items()):
            w.writerow(["coprime_with_10", n, cnt])
        for n, cnt in sorted(dist_noncoprime.items()):
            w.writerow(["not_coprime_with_10", n, cnt])
    print("random coprime:", dict(dist_coprime), "non-coprime:", dict(dist_noncoprime))


def main():
    task1()
    task3()
    task4()
    task2()


if __name__ == "__main__":
    main()
