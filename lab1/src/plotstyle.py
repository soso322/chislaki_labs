import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

COLORS = {"naive": "#c0533a", "fastpow": "#6a3d9a", "iter": "#17807a", "extra": "#b8860b"}
MARKERS = {"naive": "o", "fastpow": "s", "iter": "^", "extra": "D"}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 9.5,
    "axes.labelsize": 9,
    "legend.fontsize": 8,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linewidth": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 150,
    "savefig.bbox": "tight",
})


def save(fig, path):
    fig.savefig(path)
    plt.close(fig)
