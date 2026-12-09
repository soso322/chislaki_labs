import mpmath

from common import write_csv, write_histories
from functions import C, INFO, dist_to_set
from search import golden_section

mpmath.mp.dps = 80
EPS = 1e-6
AS = (1e-12, 1.0, 1e12)
BS = (0.0, 1e16)
POWERS = {"f3": 2, "f5": 4}


def exact_scaled(x, A, B, power):
    return mpmath.mpf(A) * (mpmath.mpf(x) - mpmath.mpf(C)) ** power + mpmath.mpf(B)


def decisions(res):
    return [h["left"] for h in res["history"][1:]]


def main():
    rows, diff_rows, runs = [], [], []
    for name, power in POWERS.items():
        f, fstar, (lo, hi) = INFO[name]
        base = golden_section(f, -2.0, 2.0, eps=EPS)
        base_dec = decisions(base)
        runs.append((name + " base", base))
        for A in AS:
            for B in BS:
                ft = (lambda A, B: (lambda x: A * f(x) + B))(A, B)
                res = golden_section(ft, -2.0, 2.0, eps=EPS)
                dec = decisions(res)
                runs.append(("%s A=%g B=%g" % (name, A, B), res))
                first_diff = next((i + 1 for i, (u, v) in enumerate(zip(dec, base_dec)) if u != v), "")

                ties = wrong = 0
                for h in res["history"][1:]:
                    fc_ex = exact_scaled(h["c"], A, B, power)
                    fd_ex = exact_scaled(h["d"], A, B, power)
                    exact_left = fc_ex <= fd_ex
                    if h["fc"] == h["fd"]:
                        ties += 1
                    if exact_left != h["left"]:
                        wrong += 1
                        if len([r for r in diff_rows if r[:3] == [name, A, B]]) < 2:
                            diff_rows.append([name, A, B, h["k"], repr(h["c"]), repr(h["d"]),
                                              repr(h["fc"]), repr(h["fd"]),
                                              mpmath.nstr(fc_ex - fd_ex, 6),
                                              "[a,d]" if h["left"] else "[c,b]",
                                              "[a,d]" if exact_left else "[c,b]"])
                ex = dist_to_set(res["x"], lo, hi)
                ef_orig = f(res["x"]) - fstar
                ef_scaled = res["fx"] - (A * fstar + B)
                rows.append([name, A, B, res["nf"], res["iters"], res["L"], repr(res["x"]), ex, ef_orig,
                             ef_scaled, first_diff, ties, wrong, res["reason"]])
                print(name, A, B, "nf", res["nf"], "x", res["x"], "Ex %.3g" % ex, "first diff", first_diff,
                      "ties", ties, "wrong", wrong)
    write_csv("task6_scaling.csv", ["func", "A", "B", "nf", "iters", "L", "x_hat", "E_x", "E_f_orig",
                                    "E_f_scaled_float", "first_diff_step", "float_ties",
                                    "wrong_vs_exact", "reason"], rows)
    write_csv("task6_mpmath_checks.csv", ["func", "A", "B", "k", "c", "d", "f~(c) float", "f~(d) float",
                                          "f~(c)-f~(d) exact", "float decision", "exact decision"],
              diff_rows)
    write_histories("task6_histories.jsonl", runs)
    for r in diff_rows:
        print(r)


if __name__ == "__main__":
    main()
