from collections import Counter

from common import COLORS, MARKERS, plt, save, write_csv, write_histories
from functions import INFO, dist_to_set
from search import brent, golden_section


def main():
    rows, runs = [], []
    errs = {}
    for name in ("f3", "f4", "f5"):
        f, fstar, (lo, hi) = INFO[name]
        for eps in (1e-4, 1e-6):
            for mname, method in (("золотое сечение", golden_section), ("Брент", brent)):
                res = method(f, -2.0, 2.0, eps=eps)
                ex = dist_to_set(res["x"], lo, hi)
                ef = res["fx"] - fstar
                steps = Counter(res.get("steps", []))
                rows.append([name, eps, mname, res["nf"], res["iters"], steps.get("parabolic", ""),
                             steps.get("golden", ""), res["L"], res["x"], ex, ef, res["reason"]])
                runs.append(("%s eps=%g %s" % (name, eps, mname), res))
                if eps == 1e-6:
                    cur = []
                    if mname == "Брент":
                        for h in res["history"]:
                            cur.append(dist_to_set(h["x"], lo, hi))
                    else:
                        for h in res["history"]:
                            cur.append(dist_to_set((h["a"] + h["b"]) / 2, lo, hi))
                    errs[(name, mname)] = cur
                print(rows[-1])
    write_csv("task7_brent.csv", ["func", "eps", "method", "nf", "iters", "parabolic", "golden", "L",
                                  "x_hat", "E_x", "E_f", "reason"], rows)
    write_histories("task7_histories.jsonl", runs)
    seq = [[label, "".join("P" if s == "parabolic" else "G" for s in res["steps"])]
           for label, res in runs if "Брент" in label]
    write_csv("task7_step_types.csv", ["run", "steps (P - параболический, G - золотое сечение)"], seq)
    for s in seq:
        print(s)

    fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.7), sharey=True)
    for ax, name in zip(axes, ("f3", "f4", "f5")):
        for mname in ("золотое сечение", "Брент"):
            e = [max(v, 1e-17) for v in errs[(name, mname)]]
            ax.semilogy(range(len(e)), e, color=COLORS[mname], marker=MARKERS[mname], ms=2.5, lw=1.1,
                        label=mname)
        ax.set_title(name)
        ax.set_xlabel("итерация")
    axes[0].set_ylabel("$|x_k - x^*|$")
    axes[0].legend(frameon=False, fontsize=7)
    fig.tight_layout()
    save(fig, "task7_brent.pdf")


if __name__ == "__main__":
    main()
