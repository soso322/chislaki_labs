from common import COLORS, MARKERS, plt, save, write_csv, write_histories
from functions import g
from search import METHODS

EPS = 1e-4
X_STAR, G_STAR = 1.2, 0.0
SWITCH = 0.1625


def main():
    rows, runs, excl_rows = [], [], []
    hist_for_plot = {}
    for (lo, hi) in ((-2.0, 2.0), (0.5, 2.0)):
        for mname, method in METHODS.items():
            res = method(g, lo, hi, eps=EPS)
            runs.append(("g [%g,%g] %s" % (lo, hi, mname), res))
            ex = abs(res["x"] - X_STAR)
            ef = res["fx"] - G_STAR
            rows.append([lo, hi, mname, res["nf"], res["iters"], res["L"], res["x"], ex, ef,
                         res["reason"]])
            if mname != "сетка":
                first = None
                for h in res["history"][1:]:
                    if not (h["a"] <= X_STAR <= h["b"]):
                        first = h
                        break
                if first is not None:
                    excl_rows.append([lo, hi, mname, first["k"], first["c"], first["d"], first["fc"],
                                      first["fd"], first["a"], first["b"]])
                else:
                    excl_rows.append([lo, hi, mname, "", "", "", "", "", "", ""])
                if lo == -2.0:
                    hist_for_plot[mname] = res["history"]
    write_csv("task5_results.csv", ["a", "b", "method", "nf", "iters", "L", "x_hat", "E_x", "E_f",
                                    "reason"], rows)
    write_csv("task5_exclusion.csv", ["a", "b", "method", "k", "c", "d", "f_c", "f_d", "a_k", "b_k"],
              excl_rows)
    write_histories("task5_histories.jsonl", runs)

    first_steps = []
    for label, res in runs:
        if "сетка" in label:
            continue
        for h in res["history"][:7]:
            first_steps.append([label, h["k"], h["a"], h["b"], h.get("c", ""), h.get("d", ""),
                                h.get("fc", ""), h.get("fd", "")])
    write_csv("task5_first_steps.csv", ["run", "k", "a_k", "b_k", "c", "d", "f_c", "f_d"], first_steps)
    for r in rows:
        print(r)
    for r in excl_rows:
        print("excluded:", r)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.0))
    xs = [-2 + 4 * i / 800 for i in range(801)]
    ax1.plot(xs, [g(x) for x in xs], color="0.15", lw=1.4)
    ax1.plot(xs, [(x - 1.2) ** 2 for x in xs], color=COLORS["золотое сечение"], lw=0.8, ls="--",
             label="$(x-1.2)^2$")
    ax1.plot(xs, [(x + 0.8) ** 2 + 0.15 for x in xs], color=COLORS["дихотомия"], lw=0.8, ls="--",
             label="$(x+0.8)^2+0.15$")
    ax1.axvline(SWITCH, color="0.5", lw=0.8, ls=":")
    ax1.axvspan(0.5, 2.0, color="0.85", alpha=0.5, lw=0)
    ax1.plot([X_STAR, -0.8], [0, 0.15], "ko", ms=4)
    ax1.set_ylim(-0.1, 2.0)
    ax1.set_xlabel("x")
    ax1.set_ylabel("g(x)")
    ax1.legend(frameon=False, fontsize=7, loc="upper center")
    for mname, hist in hist_for_plot.items():
        ks = [h["k"] for h in hist]
        ax2.fill_between(ks, [h["a"] for h in hist], [h["b"] for h in hist], step="post",
                         color=COLORS[mname], alpha=0.18, lw=0)
        ax2.step(ks, [h["a"] for h in hist], where="post", color=COLORS[mname], lw=1.1, label=mname)
        ax2.step(ks, [h["b"] for h in hist], where="post", color=COLORS[mname], lw=1.1)
    ax2.axhline(X_STAR, color="k", lw=0.9, ls="--")
    ax2.text(8, X_STAR + 0.07, "x* = 1.2", fontsize=7.5)
    ax2.axhline(-0.8, color="0.4", lw=0.8, ls=":")
    ax2.set_xlim(0, 22)
    ax2.set_xlabel("k")
    ax2.set_ylabel("$[a_k, b_k]$")
    ax2.legend(frameon=False, fontsize=7, loc="lower right")
    fig.tight_layout()
    save(fig, "task5_g.pdf")


if __name__ == "__main__":
    main()
