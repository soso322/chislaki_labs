import csv
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
FIG = os.path.join(HERE, "..", "figures")
os.makedirs(DATA, exist_ok=True)
os.makedirs(FIG, exist_ok=True)

COLORS = {"сетка": "#b8860b", "дихотомия": "#c0533a", "золотое сечение": "#17807a",
          "Фибоначчи": "#6a3d9a", "Брент": "#2f4b7c"}
MARKERS = {"сетка": "D", "дихотомия": "o", "золотое сечение": "s", "Фибоначчи": "^", "Брент": "v"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 9.5, "axes.labelsize": 9,
    "legend.fontsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.grid": True,
    "grid.alpha": 0.25, "grid.linewidth": 0.6, "axes.spines.top": False,
    "axes.spines.right": False, "figure.dpi": 150, "savefig.bbox": "tight",
})


def save(fig, name):
    fig.savefig(os.path.join(FIG, name))
    plt.close(fig)


def write_csv(name, header, rows):
    with open(os.path.join(DATA, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def write_histories(name, runs):
    with open(os.path.join(DATA, name), "w") as f:
        for label, res in runs:
            f.write(json.dumps({"run": label, "history": res["history"]}, ensure_ascii=False) + "\n")
