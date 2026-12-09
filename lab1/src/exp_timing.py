import csv
import math
import os
import platform
import statistics
import time

from counting import FULL
from plotstyle import plt, COLORS, MARKERS, save

HERE = os.path.dirname(__file__)
DATA = os.path.join(HERE, "..", "data")
FIG = os.path.join(HERE, "..", "figures")
os.makedirs(DATA, exist_ok=True)
os.makedirs(FIG, exist_ok=True)

BS = [100, 300, 1000, 3000, 10**4]
A, C = 2, 1


def measure(fn, args, repeats):
    times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn(*args)
        times.append(time.perf_counter() - t0)
    return statistics.median(times), min(times), times


def slope(xs, ys):
    lx = [math.log10(x) for x in xs]
    ly = [math.log10(y) for y in ys]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    return sum((u - mx) * (v - my) for u, v in zip(lx, ly)) / sum((u - mx) ** 2 for u in lx)


def main():
    rows = []
    med = {name: [] for name in FULL}
    for b in BS:
        for name, fn in FULL.items():
            repeats = 3 if (name == "count_naive" and b >= 3000) else 7
            m, mn, all_t = measure(fn, (A, b, C), repeats)
            med[name].append(m)
            rows.append([name, b, repeats, m, mn, " ".join("%.6g" % t for t in all_t)])
            print(name, b, "median %.6f s" % m)

    with open(os.path.join(DATA, "timing_full.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["impl", "b", "repeats", "median_s", "min_s", "all_s"])
        w.writerows(rows)

    summary = {}
    for name in FULL:
        summary["slope_all_" + name] = slope(BS, med[name])
        summary["slope_last3_" + name] = slope(BS[2:], med[name][2:])
    t_naive, t_iter = med["count_naive"][-1], med["count_iter"][-1]
    summary["ratio_naive_iter_1e4"] = t_naive / t_iter
    summary["ratio_naive_fastpow_1e4"] = t_naive / med["count_fastpow"][-1]
    summary["ratio_fastpow_iter_1e4"] = med["count_fastpow"][-1] / t_iter

    summary["naive_1e5_quadratic"] = t_naive * (10**5 / 10**4) ** 2
    summary["naive_1e5_fitted"] = t_naive * 10 ** summary["slope_last3_count_naive"]
    summary["python"] = platform.python_version()
    summary["cpu"] = platform.processor() or platform.machine()
    with open(os.path.join(DATA, "timing_full_summary.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "value"])
        for k, v in summary.items():
            w.writerow([k, v])
            print(k, v)

    fig, ax = plt.subplots(figsize=(5.6, 3.6))
    for name in FULL:
        short = name.split("_")[1]
        ax.loglog(BS, med[name], marker=MARKERS[short], color=COLORS[short], lw=1.4, ms=5,
                  label="%s (наклон %.2f)" % (name, summary["slope_all_" + name]))

    x0, y0 = BS[0], med["count_naive"][0]
    ax.loglog(BS, [y0 * (b / x0) ** 2 for b in BS], ls=":", color="0.45", lw=1, label="наклон 2")
    y1 = med["count_iter"][0]
    ax.loglog(BS, [y1 * (b / x0) for b in BS], ls="--", color="0.45", lw=1, label="наклон 1")
    ax.set_xlabel("b")
    ax.set_ylabel("время, с (медиана)")
    ax.legend(loc="upper left", frameon=False)
    save(fig, os.path.join(FIG, "timing_full.pdf"))


if __name__ == "__main__":
    main()
