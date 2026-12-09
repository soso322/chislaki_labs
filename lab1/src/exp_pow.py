import csv
import os
import statistics
import time

from opcount import binpow

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
MOD = 10**9 + 7


def per_call(fn, y, reps=20000):
    ts = []
    for _ in range(5):
        t0 = time.perf_counter()
        for _ in range(reps):
            fn(2, y, MOD)
        ts.append((time.perf_counter() - t0) / reps)
    return statistics.median(ts)


def main():
    rows = []
    for bits in (8, 32, 128, 512, 2048):
        y = 2**bits - 1
        t_c = per_call(pow, y, reps=20000 if bits <= 512 else 4000)
        t_py = per_call(binpow, y, reps=2000 if bits <= 512 else 400)
        rows.append([bits, 2 * bits - 1, t_c, t_py, t_py / t_c])
        print(bits, "pow %.3g s" % t_c, "binpow %.3g s" % t_py, "ratio %.1f" % (t_py / t_c))
    with open(os.path.join(DATA, "pow_scaling.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["bits_y", "mults", "pow_s", "python_binpow_s", "ratio"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
