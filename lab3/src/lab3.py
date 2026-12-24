from pathlib import Path
from itertools import combinations

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import plotly.express as px
import plotly.graph_objects as go
from sklearn.datasets import load_iris

root = Path(__file__).resolve().parent
for folder in ["data", "tables", "png", "html"]:
    (root / folder).mkdir(exist_ok=True)


def csv(table, name, index=True):
    table.to_csv(root / name, index=index, sep=";", decimal=",", encoding="utf-8-sig")


def png(name):
    plt.savefig(root / "png" / name, dpi=250, bbox_inches="tight")
    plt.close()


def html(fig, name):
    fig.update_layout(template="plotly_white", font_color="black", separators=", ",
                      title_x=0.5, legend_orientation="h", hoverlabel_font_color="black",
                      hoverlabel_bgcolor="white")
    fig.write_html(root / "html" / name, include_plotlyjs=True)


rng = np.random.default_rng(67)
a = rng.normal(0, 1, 1000)
b = rng.uniform(-3, 3, 1000)
c = np.r_[rng.normal(-2, 0.5, 500), rng.normal(2, 0.5, 500)]
rng.shuffle(c)
samples = pd.DataFrame({"A": a, "B": b, "C": c})
csv(samples, "data/samples.csv", index=False)

raw = load_iris(as_frame=True)
iris = raw.data.copy()
features = ["sepal_length", "sepal_width", "petal_length", "petal_width"]
iris.columns = features
iris["species"] = pd.Categorical(raw.target_names[raw.target])
csv(iris, "data/iris.csv", index=False)

schema = pd.DataFrame({"type": iris.dtypes, "missing": iris.isna().sum()})
counts = iris.groupby("species", observed=True).size().to_frame("n")
counts["share"] = counts["n"] / len(iris)
print(iris.head(), iris.shape, schema, counts, sep="\n")
csv(schema, "tables/iris_columns.csv")
csv(counts, "tables/species_counts.csv")

petals = pd.DataFrame()
for species, group in iris.groupby("species", observed=True):
    petals[species] = group["petal_length"].to_numpy()


def stats(data):
    t = data.describe().T
    t["count"] = t["count"].astype(int)
    t["R"] = t["max"] - t["min"]
    t["IQR"] = t["75%"] - t["25%"]
    return t.rename(columns={"25%": "Q1", "50%": "median", "75%": "Q3"})


for name, data in [("samples", samples), ("iris", iris[features]), ("petal_by_species", petals)]:
    table = stats(data)
    print(name, table.round(4).to_string(), sep="\n")
    csv(table, f"tables/{name}_stats.csv")

ordered = np.sort(a)
print("Первые и последние пять элементов A:", ordered[:5], ordered[-5:])
csv(pd.DataFrame({"A": ordered}), "tables/sorted_A.csv", index=False)
print("Наибольшее s:", samples.std().idxmax())
print("Наибольший IQR:", stats(iris[features])["IQR"].idxmax())

colors = ["#2065A0", "#C35A15", "#00816E"]
length = "Длина лепестка, см"
width = "Ширина лепестка, см"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True,
                     "grid.color": "#DFE4E8", "legend.frameon": False, "font.size": 11})

edges = np.linspace(samples.min().min(), samples.max().max(), 21)
fig, axes = plt.subplots(1, 3, figsize=(10, 3.7), sharey=True)
titles = ["A · Нормальное", "B · Равномерное", "C · Смесь двух групп"]
for i, name in enumerate(samples):
    x = samples[name]
    ax = axes[i]
    ax.hist(x, bins=edges, color=colors[i], edgecolor="white", alpha=0.85)
    ax.axvline(x.mean(), color="black", label="Среднее")
    ax.axvline(x.median(), color="crimson", ls="--", label="Медиана")
    ax.set(title=titles[i], xlabel="Значение", xticks=range(-3, 4))
axes[0].set_ylabel("Число наблюдений")
fig.suptitle("Распределение значений A, B и C по 20 общим интервалам")
fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=2)
fig.tight_layout(rect=(0, 0.09, 1, 1))
png("01_samples.png")

fig, axes = plt.subplots(1, 3, figsize=(10, 3.35), layout="constrained")
for ax, k in zip(axes, [5, 15, 40]):
    ax.hist(c, bins=k, color=colors[2], edgecolor="white", alpha=0.85)
    ax.set(title=f"{k} интервалов", xlabel="Значение", xticks=range(-3, 4))
axes[0].set_ylabel("Число наблюдений")
fig.suptitle("Выборка C при разном числе интервалов")
png("02_bins.png")

fig, ax = plt.subplots(figsize=(8, 3.15), layout="constrained")
bars = ax.bar(petals.columns, counts["n"], color=colors, width=0.56)
labels = [f"{n} ({n / len(iris):.1%})".replace(".", ",") for n in counts["n"]]
ax.bar_label(bars, labels=labels, padding=4)
ax.set(title="Число растений каждого вида в Iris", xlabel="Вид ириса",
       ylabel="Число растений", ylim=(0, 62))
png("03_species.png")

fig, ax = plt.subplots(figsize=(8, 3.65), layout="constrained")
boxes = ax.boxplot(petals.to_numpy(), tick_labels=petals.columns, whis=1.5,
                   patch_artist=True, widths=0.48, medianprops={"color": "black"})
for box, color in zip(boxes["boxes"], colors):
    box.set(facecolor=color, alpha=0.55)
ax.set(title="Разброс длины лепестка по видам", xlabel="Вид ириса", ylabel=length)
png("04_boxplot.png")

title = "Связь длины и ширины лепестка"
fig, ax = plt.subplots(figsize=(8.5, 4.1), layout="constrained")
for i, species in enumerate(petals):
    group = iris[iris["species"] == species]
    ax.scatter(group.petal_length, group.petal_width, color=colors[i], label=species,
               marker=["o", "D", "^"][i], alpha=0.8, edgecolors="white", linewidths=0.5)
ax.set(title=title, xlabel=length, ylabel=width)
ax.legend()
png("05_petals.png")
web = px.scatter(iris, x="petal_length", y="petal_width", color="species", title=title,
                 color_discrete_sequence=colors, symbol="species",
                 labels={"petal_length": length, "petal_width": width, "species": "Вид"})
html(web, "05_petals.html")

r = iris[features].corr()
csv(r, "tables/pearson.csv")
pairs = {}
for x, y in combinations(features, 2):
    pairs[x, y] = abs(r.loc[x, y])
x, y = max(pairs, key=pairs.get)
print("Самая тесная связь:", x, y, "r =", r.loc[x, y])

title = "Корреляции Пирсона между измерениями Iris"
names = ["Длина\nчашелистика", "Ширина\nчашелистика", "Длина\nлепестка", "Ширина\nлепестка"]
scale = ["#E69161", "#F8F9FB", "#75B4DD"]
fig, ax = plt.subplots(figsize=(7.1, 4.15), layout="constrained")
cmap = LinearSegmentedColormap.from_list("corr", scale)
image = ax.imshow(r, cmap=cmap, vmin=-1, vmax=1, aspect="auto")
ax.set_xticks(range(4), names)
ax.set_yticks(range(4), names)
ax.grid(False)
ax.set_title(title)
for i in range(4):
    for j in range(4):
        ax.text(j, i, f"{r.iloc[i, j]:.2f}".replace(".", ","), ha="center", va="center")
fig.colorbar(image, label="Коэффициент r")
png("06_pearson.png")

labels = [s.replace("\n", "<br>") for s in names]
web = px.imshow(r.to_numpy(), x=labels, y=labels, title=title, aspect="auto",
                color_continuous_scale=scale, zmin=-1, zmax=1, text_auto=".2f",
                labels={"x": "Признак (см)", "y": "Признак (см)", "color": "r"})
web.update_traces(textfont_color="black")
html(web, "06_pearson.html")


def plot_ecdf(data, name, title, xlabel, threshold=None):
    fig, ax = plt.subplots(figsize=(9, 3.8), layout="constrained")
    web = go.Figure()
    ax.axhline(0.5, color="gray", ls="--")
    web.add_hline(y=0.5, line_dash="dash", line_color="gray")
    if threshold is not None:
        ax.axvline(threshold, color="black", ls=":")
        web.add_vline(x=threshold, line_dash="dot")

    left, right = data.min().min() - 0.3, data.max().max() + 0.3
    for column, color in zip(data, colors):
        values = data[column]
        x, counts = np.unique(values, return_counts=True)
        y = counts.cumsum() / len(values)
        x = np.r_[left, x, right]
        y = np.r_[0, y, 1]
        m = values.median()
        label = f"{column} ({m:.3f})".replace(".", ",")
        ax.step(x, y, where="post", label=label, color=color, clip_on=False)
        web.add_scatter(x=x, y=y, mode="lines", name=label, line_shape="hv",
                        line_color=color, line_simplify=False, legendgroup=column)
        points = [m]
        shares = [0.5]
        if threshold is not None:
            points.append(threshold)
            shares.append((values <= threshold).mean())
        ax.scatter(points, shares, color=color, edgecolors="white", zorder=5, clip_on=False)
        web.add_scatter(x=points, y=shares, mode="markers", marker_color=color,
                        name=column, legendgroup=column, showlegend=False)

    ax.set(title=title, xlabel=xlabel, ylabel="Накопленная доля", ylim=(0, 1), xlim=(left, right))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.19), ncol=3, title="В скобках указаны медианы")
    png(name + ".png")
    web.update_layout(title=title, xaxis_title=xlabel, yaxis_title="Накопленная доля",
                      yaxis_range=[0, 1], legend_title="В скобках — медианы")
    html(web, name + ".html")


plot_ecdf(samples, "07_samples_ecdf", "Эмпирические функции распределения A, B и C", "Значение признака")
plot_ecdf(petals, "08_iris_ecdf", "Распределение длины лепестка по видам", length, threshold=4)

m = petals.median()
check = pd.DataFrame({"n": petals.count(), "n_le_4": (petals <= 4).sum(),
                      "F_4": (petals <= 4).mean(), "median": m,
                      "F_left": (petals < m).mean(), "F_median": (petals <= m).mean()})
check.index.name = "species"
print(check)
csv(check, "tables/iris_ecdf.csv")

inside = samples.abs() < 1
central = pd.DataFrame({"count_abs_less_1": inside.sum(), "share": inside.mean()})
print(central)
csv(central, "tables/central_interval.csv")

values = petals["versicolor"].to_numpy()
n = len(values)
original = [values.mean(), np.median(values)]
results = []
for _ in range(1000):
    sample = rng.choice(values, size=n, replace=True)
    results.append([sample.mean(), np.median(sample)])

estimates = pd.DataFrame(results, columns=["mean", "median"])
csv(estimates, "tables/bootstrap_versicolor.csv", index=False)
summary = stats(estimates)
summary["original"] = original
summary["mean_abs_change"] = (estimates - original).abs().mean()
print(summary.to_string())
csv(summary, "tables/bootstrap_stats.csv")

low = estimates.min().min()
high = estimates.max().max()
edges = np.arange(low - 0.025, high + 0.05, 0.05).round(3)
fig, axes = plt.subplots(1, 2, figsize=(9, 3.7), sharey=True, layout="constrained")
for i, label in enumerate(["Среднее", "Медиана"]):
    ax = axes[i]
    ax.hist(estimates.iloc[:, i], bins=edges, color=colors[i], alpha=0.8, edgecolor="white")
    ax.axvline(original[i], color="black", ls="--")
    ax.set_title(f"{label} в исходной выборке — {original[i]:.2f} см".replace(".", ","), fontsize=11)
    ax.set_xlabel(label + ", см")
axes[0].set_ylabel("Число повторов")
fig.suptitle("Длина лепестка versicolor в 1000 бутстреп-выборках")
png("09_bootstrap.png")
