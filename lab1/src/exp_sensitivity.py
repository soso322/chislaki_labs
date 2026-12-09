import csv
import math
import os
from collections import Counter

from counting import count_iter
from sensitivity import perturbations, sensitivity, strict_sensitivity, kappa_lab
from plotstyle import plt, COLORS, save

HERE = os.path.dirname(__file__)
DATA = os.path.join(HERE, "..", "data")
FIG = os.path.join(HERE, "..", "figures")
os.makedirs(DATA, exist_ok=True)
os.makedirs(FIG, exist_ok=True)

B_MAX = 50


def build_table(b_max):
    table = {}
    for b in range(2, b_max + 1):
        rows = []
        for a in range(b):
            cnt = [0] * b
            r = 1
            for _ in range(b):
                cnt[r] += 1
                r = r * a % b
            rows.append(cnt)
        table[b] = rows
    return table


def task1_2(table):
    names = ["c+1", "c-1", "a+1", "a-1", "b+1", "b-1"]
    path = os.path.join(DATA, "perturb_small.csv")
    summary = []
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["a", "b", "c", "N"] + ["N_" + n for n in names])
        for b in (7, 11, 13, 17):
            for a in (2, 3, 5):
                changed = Counter()
                total_abs = Counter()
                for c in range(b):
                    n0 = table[b][a][c]
                    pert = dict(perturbations(a, b, c))
                    vals = []
                    for n in names:
                        a2, b2, c2 = pert[n]
                        n1 = table[b2][a2][c2]
                        vals.append(n1)
                        if n1 != n0:
                            changed[n[0]] += 1
                        total_abs[n[0]] += abs(n1 - n0)
                    w.writerow([a, b, c, n0] + vals)
                summary.append([a, b, changed["c"], changed["a"], changed["b"],
                                total_abs["c"], total_abs["a"], total_abs["b"]])
    with open(os.path.join(DATA, "perturb_small_summary.csv"), "w", newline="") as f:
        w = csv.writer(f)

        w.writerow(["a", "b", "changed_c", "changed_a", "changed_b", "sumabs_c", "sumabs_a", "sumabs_b"])
        w.writerows(summary)


def count_from_table(table):
    def count(a, b, c):
        return table[b][a][c]
    return count


def task3(table):
    points = [(2, 7, 4), (2, 7, 3), (3, 11, 1), (0, 7, 0), (1, 13, 1),
              (2, 11, 1), (3, 7, 6), (5, 17, 3), (4, 15, 1), (10, 11, 1)]
    count = count_from_table(table)
    with open(os.path.join(DATA, "kappa_10_points.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["a", "b", "c", "N", "perturbation", "p2", "N2", "S", "kappa"])
        for p in points:
            k, n0, rows = kappa_lab(p, count)
            for name, p2, n1, s in rows:
                w.writerow([*p, n0, name, "(%d,%d,%d)" % p2, n1, s, k])
            print(p, "N =", n0, "kappa =", round(k, 4))


def task4(table):
    found = []
    seen_types = set()
    for b in range(5, 18):
        for a in range(b):
            for c in range(b):
                if table[b][a][c] != 0:
                    continue
                for name, p2 in perturbations(a, b, c):
                    n1 = table[p2[1]][p2[0]][p2[2]]
                    no_wrap = all(abs(q - x) <= 1 for x, q in zip((a, b, c), p2))
                    if n1 > 0 and no_wrap and name[0] not in seen_types:
                        found.append(((a, b, c), name, p2, n1))
                        seen_types.add(name[0])

    best = None
    for b in range(5, 18):
        for a in range(b):
            for c in range(b):
                if table[b][a][c] == 0:
                    for name, p2 in perturbations(a, b, c):
                        n1 = table[p2[1]][p2[0]][p2[2]]
                        s = sensitivity((a, b, c), p2, 0, n1)
                        if best is None or s > best[0]:
                            best = (s, (a, b, c), name, p2, n1)
    found.append((best[1], best[2], best[3], best[4]))
    with open(os.path.join(DATA, "zero_to_positive.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["p", "perturbation", "p2", "N_p", "N_p2", "rel_dp", "S_reg", "S_strict"])
        for p, name, p2, n1 in found:
            s = sensitivity(p, p2, 0, n1)
            ss = strict_sensitivity(p, p2, 0, n1)
            rel = (abs(n1) / 1) / s
            w.writerow(["(%d,%d,%d)" % p, name, "(%d,%d,%d)" % p2, 0, n1, rel, s, ss])
            print(p, name, p2, n1, s, ss)


def task5(table):
    total = n_zero = n_ge2 = 0
    hist = Counter()
    best = []
    stable = []
    by_type = {t: [0, 0.0, 0.0] for t in "abc"}
    frac = []
    count = count_from_table(table)
    for b in range(2, B_MAX + 1):
        ch = Counter()
        for a in range(b):
            for c in range(b):
                n0 = table[b][a][c]
                total += 1
                hist[n0] += 1
                n_zero += n0 == 0
                n_ge2 += n0 >= 2
                k = 0.0
                changed_types = set()
                for name, p2 in perturbations(a, b, c):
                    n1 = count(*p2)
                    if n1 != n0:
                        changed_types.add(name[0])
                    s = sensitivity((a, b, c), p2, n0, n1)
                    if s is not None:
                        k = max(k, s)
                        st = by_type[name[0]]
                        st[0] += 1
                        st[1] += s
                        st[2] = max(st[2], s)
                if k == 0 and len(perturbations(a, b, c)) == 6:
                    stable.append((a, b, c, n0))
                best.append((k, a, b, c, n0))
                for t in changed_types:
                    ch[t] += 1
                if changed_types:
                    ch["any"] += 1
        frac.append([b] + [ch[t] / b**2 for t in ("a", "b", "c", "any")])
    best.sort(reverse=True)
    kmax = best[0][0]
    argmax = [x for x in best if x[0] == kmax]

    with open(os.path.join(DATA, "mini_study_summary.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "value"])
        w.writerow(["points_total", total])
        w.writerow(["N_eq_0", n_zero])
        w.writerow(["N_ge_2", n_ge2])
        w.writerow(["kappa_max", kmax])
        w.writerow(["kappa_argmax", " ".join("(%d,%d,%d)N=%d" % x[1:] for x in argmax)])
        w.writerow(["top10", "; ".join("(%d,%d,%d) N=%d k=%.4g" % (x[1], x[2], x[3], x[4], x[0])
                                       for x in best[:10])])
        w.writerow(["stable_points_count", len(stable)])
        w.writerow(["stable_points_N_pos", sum(1 for s in stable if s[3] > 0)])
        w.writerow(["stable_examples", " ".join("(%d,%d,%d)N=%d" % s for s in stable[:8])])
        w.writerow(["stable_examples_N_pos", " ".join("(%d,%d,%d)N=%d" % s for s in [t for t in stable if t[3] > 0][:12])])
        for t in "abc":
            cnt, tot, mx = by_type[t]
            w.writerow(["S_mean_" + t, tot / cnt])
            w.writerow(["S_max_" + t, mx])
        for t, idx in (("a", 1), ("b", 2), ("c", 3), ("any", 4)):
            w.writerow(["frac_changed_overall_" + t, sum(r[idx] * r[0] ** 2 for r in frac) / total])
    with open(os.path.join(DATA, "mini_study_hist.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["N", "count"])
        for n in sorted(hist):
            w.writerow([n, hist[n]])
    with open(os.path.join(DATA, "mini_study_frac_changed.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["b", "frac_a", "frac_b", "frac_c", "frac_any"])
        w.writerows(frac)
    print("total", total, "N=0:", n_zero, "N>=2:", n_ge2, "kmax", kmax, argmax[:5])
    print("top", best[:10])
    print("stable", len(stable), stable[:10])

    fig, ax = plt.subplots(figsize=(5.6, 3.0))
    ns = sorted(hist)
    ax.bar(ns, [hist[n] for n in ns], color=COLORS["iter"], width=0.8)
    ax.set_yscale("log")
    ax.set_xlabel("N(a, b, c)")
    ax.set_ylabel("число точек")
    save(fig, os.path.join(FIG, "hist_N.pdf"))

    fig, ax = plt.subplots(figsize=(5.6, 3.2))
    bs = [r[0] for r in frac]
    styles = [("a", 1, "a ± 1", COLORS["fastpow"], "s"), ("b", 2, "b ± 1", COLORS["naive"], "o"),
              ("c", 3, "c ± 1", COLORS["iter"], "^"), ("any", 4, "хотя бы одно", "0.2", None)]
    for _, idx, lab, col, mk in styles:
        ax.plot(bs, [r[idx] for r in frac], color=col, marker=mk, ms=3, lw=1.2, label=lab)
    ax.set_xlabel("b")
    ax.set_ylabel("доля точек с ΔN ≠ 0")
    ax.set_ylim(0, 1.02)
    ax.legend(frameon=False, ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    save(fig, os.path.join(FIG, "frac_changed.pdf"))


def main():
    table = build_table(B_MAX + 1)

    for b in (2, 7, 30, 51):
        for a in range(b):
            for c in range(0, b, 3):
                assert table[b][a][c] == count_iter(a, b, c)
    task1_2(table)
    task3(table)
    task4(table)
    task5(table)


if __name__ == "__main__":
    main()
