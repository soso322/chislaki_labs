from common import COLORS, plt, save, write_csv, write_histories
from functions import f3
from search import TAU, dichotomy, fib_numbers, fibonacci_search, golden_section
from theory import L_dichotomy, L_golden

A, B = -2.0, 2.0
L0 = B - A
EPS = 1e-6


def lengths(res):
    return [h["b"] - h["a"] for h in res["history"]]


def main():
    rows = []
    runs = []
    series = {}
    for delta in (1e-2, 1e-4, 1e-6):
        r = dichotomy(f3, A, B, delta=delta, max_iter=30)
        Ls = lengths(r)
        series["дихотомия δ=%g" % delta] = Ls
        runs.append(("dichotomy delta=%g" % delta, r))
        for k, L in enumerate(Ls):
            rk = Ls[k + 1] / L if k + 1 < len(Ls) else ""
            rows.append(["дихотомия", delta, k, L, L_dichotomy(L0, delta, k), rk])
    r = golden_section(f3, A, B, eps=EPS)
    Ls = lengths(r)
    series["золотое сечение"] = Ls
    runs.append(("golden eps=1e-6", r))
    for k, L in enumerate(Ls):
        rk = Ls[k + 1] / L if k + 1 < len(Ls) else ""
        rows.append(["золотое сечение", "", k, L, L_golden(L0, k), rk])
    r = fibonacci_search(f3, A, B, eps=EPS)
    m, delta = r["m"], r["delta"]
    F = fib_numbers(m)
    Ls = lengths(r)
    series["Фибоначчи"] = Ls
    runs.append(("fibonacci eps=1e-6", r))
    for k, L in enumerate(Ls):
        rk = Ls[k + 1] / L if k + 1 < len(Ls) else ""
        theo = L0 * F[m - k] / F[m] if k <= m - 3 else ""
        rows.append(["Фибоначчи", "m=%d" % m, k, L, theo, rk])
    write_csv("task3_lengths.csv", ["method", "param", "k", "L_k", "L_k_theory", "r_k"], rows)
    write_histories("task3_histories.jsonl", runs)

    gold = series["золотое сечение"]
    fib = series["Фибоначчи"]
    fr = [fib[k + 1] / fib[k] for k in range(len(fib) - 1)]
    print("golden: iters", len(gold) - 1, "r min/max", min(gold[k + 1] / gold[k] for k in range(len(gold) - 1)),
          max(gold[k + 1] / gold[k] for k in range(len(gold) - 1)), "TAU", TAU)
    print("fibonacci m =", m, "F_m =", F[m], "iters", len(fib) - 1)
    print("fib ratios first 3", fr[:3], "last 4", fr[-4:])
    for key in series:
        if key.startswith("дихотомия"):
            Ls = series[key]
            print(key, "L_30 =", Ls[-1], "r_0 =", Ls[1] / Ls[0], "r_29 =", Ls[-1] / Ls[-2])
    write_csv("task3_summary.csv", ["key", "value"],
              [["golden_iters", len(gold) - 1], ["fib_m", m], ["fib_Fm", F[m]],
               ["fib_iters", len(fib) - 1], ["fib_last_ratio", fr[-1]],
               ["fib_ratio_before_last", fr[-2]], ["fib_delta", delta]]
              + [["dich_%s_L30" % k.split("=")[1], series[k][-1]] for k in series if "δ" in k]
              + [["dich_%s_r29" % k.split("=")[1], series[k][-1] / series[k][-2]] for k in series if "δ" in k])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.1))
    dstyles = {"дихотомия δ=0.01": "-", "дихотомия δ=0.0001": "--", "дихотомия δ=1e-06": ":"}
    for key, Ls in series.items():
        if key.startswith("дихотомия"):
            col, ls, mk = COLORS["дихотомия"], dstyles[key], None
        else:
            col, ls, mk = COLORS[key], "-", "o"
        ks = range(len(Ls))
        ax1.semilogy(ks, Ls, color=col, ls=ls, marker=mk, ms=2.5, lw=1.3, label=key)
        rk = [Ls[k + 1] / Ls[k] for k in range(len(Ls) - 1)]
        ax2.plot(range(len(rk)), rk, color=col, ls=ls, marker=mk, ms=2.5, lw=1.3, label=key)
    ax2.axhline(TAU, color="0.4", lw=0.8, ls="-.")
    ax2.text(0.5, TAU + 0.012, "τ", fontsize=8, color="0.3")
    ax2.axhline(0.5, color="0.4", lw=0.8, ls="-.")
    ax1.set_xlabel("k")
    ax1.set_ylabel("$L_k$")
    ax2.set_xlabel("k")
    ax2.set_ylabel("$r_k = L_{k+1}/L_k$")
    ax2.set_ylim(0.45, 1.02)
    ax1.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    save(fig, "task3_lengths.pdf")


if __name__ == "__main__":
    main()
