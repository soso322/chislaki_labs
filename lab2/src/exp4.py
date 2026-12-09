import math

from common import COLORS, MARKERS, plt, save, write_csv, write_histories
from functions import INFO, MAIN, dist_to_set
from search import METHODS
from theory import nf_theory

A, B = -2.0, 2.0
EPSILONS = (1e-2, 1e-4, 1e-6)
BUDGETS = (10, 20, 40)
HEADER = ["func", "method", "eps", "budget", "nf", "nf_theory", "iters", "L", "x_hat", "E_x", "E_f",
          "reason", "accuracy_reached"]


def run_row(name, mname, eps=None, budget=None):
    f, fstar, (lo, hi) = INFO[name]
    res = METHODS[mname](f, A, B, eps=eps, budget=budget)
    if res["x"] is None:
        row = [name, mname, eps or "", budget or "", "", res["nf_theory"], "", "", "", "", "",
               res["reason"], False]
        return row, res
    ex = dist_to_set(res["x"], lo, hi)
    ef = res["fx"] - fstar

    boundary = mname == "сетка" and res["history"][1]["i_best"] in (0, res["grid_n"])
    theory = nf_theory(mname, B - A, eps, boundary=boundary) if eps is not None else ""
    row = [name, mname, eps or "", budget or "", res["nf"], theory, res["iters"], res["L"], res["x"],
           ex, ef, res["reason"], res["accuracy_reached"]]
    return row, res


def main():
    rows, runs = [], []
    for name in MAIN:
        for eps in EPSILONS:
            for mname in METHODS:
                row, res = run_row(name, mname, eps=eps)
                rows.append(row)
                runs.append(("%s %s eps=%g" % (name, mname, eps), res))
    for name in ("f0", "(x-2)^2"):
        for mname in METHODS:
            row, res = run_row(name, mname, eps=1e-4)
            rows.append(row)
            runs.append(("%s %s eps=1e-4" % (name, mname), res))
    write_csv("task4_accuracy.csv", HEADER, rows)

    brows = []
    for name in ("f3", "f6"):
        for N in BUDGETS:
            for mname in METHODS:
                row, res = run_row(name, mname, budget=N)
                brows.append(row)
                runs.append(("%s %s N=%d" % (name, mname, N), res))
    write_csv("task4_budget.csv", HEADER, brows)
    write_histories("task4_histories.jsonl", runs)

    for r in rows + brows:
        print(r[:8], "%s" % r[9:12])

    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.0))
    eps_dense = [10 ** (-e / 4) for e in range(8, 25)]
    for mname in METHODS:
        th = [nf_theory(mname, B - A, e) for e in eps_dense]
        ax.loglog(eps_dense, th, color=COLORS[mname], lw=1.0, ls="--", alpha=0.8)
        pts = [(r[2], r[4]) for r in rows if r[1] == mname and r[0] in MAIN and r[4] != ""]
        lim = [(r[2], r[5]) for r in rows if r[1] == mname and r[0] in MAIN and r[4] == ""]
        ax.loglog([p[0] for p in pts], [p[1] for p in pts], ls="none", marker=MARKERS[mname],
                  color=COLORS[mname], ms=5, label=mname)
        if lim:
            ax.loglog([p[0] for p in lim], [p[1] for p in lim], ls="none", marker=MARKERS[mname],
                      mfc="white", color=COLORS[mname], ms=6)
        if mname != "сетка":
            ax2.plot([-math.log10(e) for e in eps_dense], th, color=COLORS[mname], lw=1.0, ls="--")
            ax2.plot([-math.log10(p[0]) for p in pts], [p[1] for p in pts], ls="none",
                     marker=MARKERS[mname], color=COLORS[mname], ms=5, label=mname)
    ax.axhline(1e5, color="0.4", lw=0.8, ls=":")
    ax.text(3e-5, 1.5e5, "лимит $10^5$", fontsize=7.5, color="0.3")
    ax.set_xlabel("$\\varepsilon_x$")
    ax.set_ylabel("$N_f$")
    ax.invert_xaxis()
    ax.legend(frameon=False, loc="upper left", fontsize=7)
    ax2.set_xlabel("$\\log_{10}(1/\\varepsilon_x)$")
    ax2.set_ylabel("$N_f$")
    ax2.legend(frameon=False, loc="upper left", fontsize=7)
    fig.tight_layout()
    save(fig, "task4_nf_vs_eps.pdf")

    fig, axes = plt.subplots(2, 3, figsize=(7.4, 4.6), sharex=True)
    floors = {9: 1e-18, 10: 1e-32}
    for row_i, name in enumerate(("f3", "f6")):
        for mname in METHODS:
            sel = [r for r in brows if r[0] == name and r[1] == mname]
            nf = [r[4] for r in sel]
            kw = dict(color=COLORS[mname], marker=MARKERS[mname], ms=3.5, lw=1.1)
            axes[row_i][0].semilogy(nf, [r[7] for r in sel], label=mname, **kw)
            for col, idx in ((1, 9), (2, 10)):
                ax_ = axes[row_i][col]
                pos = [(n, r[idx]) for n, r in zip(nf, sel) if r[idx] > 0]
                zero = [n for n, r in zip(nf, sel) if r[idx] == 0]
                if pos:
                    ax_.semilogy(*zip(*pos), **kw)
                if zero:
                    ax_.semilogy(zero, [floors[idx]] * len(zero), ls="none", marker=MARKERS[mname],
                                 mfc="white", color=COLORS[mname], ms=5)
        axes[row_i][0].set_ylabel("%s:  $L$" % name)
        axes[row_i][1].set_ylabel("$E_x$")
        axes[row_i][2].set_ylabel("$E_f$")
    axes[1][1].text(10, 3e-18, "полые маркеры: $E = 0$", fontsize=7, color="0.3")
    for ax_ in axes[1]:
        ax_.set_xlabel("$N_f$")
    axes[0][0].legend(frameon=False, fontsize=7)
    fig.tight_layout()
    save(fig, "task4_budget.pdf")


if __name__ == "__main__":
    main()
