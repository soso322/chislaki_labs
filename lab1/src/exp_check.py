import csv
import math
import os

from counting import FULL, SPARSE
from opcount import full_counts, sparse_counts

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATA, exist_ok=True)

CHECK = [(2, 7, 4, 2), (2, 7, 3, 0), (3, 11, 1, 1), (0, 7, 0, 1), (0, 7, 1, 1)]


def main():
    with open(os.path.join(DATA, "check_table.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["a", "b", "c", "N_TZ", *FULL, "solutions_y"])
        for a, b, c, n_tz in CHECK:
            vals = [fn(a, b, c) for fn in FULL.values()]
            ys = [y for y in range(b) if pow(a, y, b) == c]
            w.writerow([a, b, c, n_tz, *vals, " ".join(map(str, ys))])
            print(a, b, c, "ТЗ:", n_tz, "получено:", vals, "y:", ys)

    with open(os.path.join(DATA, "opcounts_full.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["b", "naive", "naive_formula", "fastpow", "fastpow_bound", "iter"])
        for b in (100, 300, 1000, 3000, 10**4):
            cnt = full_counts(b)
            bound = sum(2 * int(math.log2(y)) + 1 for y in range(1, b))
            w.writerow([b, cnt["naive"], b * (b - 1) // 2, cnt["fastpow"], bound, cnt["iter"]])
            print("full", b, cnt)

    with open(os.path.join(DATA, "opcounts_sparse.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["b", "naive", "fastpow", "iter"])
        for e in (3, 5, 7, 9, 12, 15):
            cnt = sparse_counts(10**e)
            w.writerow([10**e, cnt["naive"], cnt["fastpow"], cnt["iter"]])
            print("sparse 1e%d" % e, cnt)


if __name__ == "__main__":
    main()
