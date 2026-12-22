from pathlib import Path
import webbrowser
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from sklearn.datasets import load_iris
from lab_output import make_page

folder = Path(__file__).resolve().parent / "lab3_results"
folder.mkdir(exist_ok=True)
colors = ["#087E83", "#7641AE", "#BF305F"]
fills = ["#A1DAD4", "#CBB7E7", "#F2B1C3"]

def save_table(name, table):
    table.to_csv(folder / (name + ".csv"), index=False, encoding="utf-8-sig")
    print(name)
    print(table.round(4).to_string(index=False), "\n")

def save_plot(fig, name):
    fig.savefig(folder / (name + ".png"), dpi=160)
    plt.close(fig)

def save_html(fig, name):
    fig.update_layout(template="simple_white", font=dict(size=17, color="black"),
                      margin=dict(l=80, r=55, t=65, b=70))
    fig.write_html(folder / (name + ".html"), include_plotlyjs=True,
                   config={"displayModeBar": False})


rng = np.random.default_rng(67)
A = rng.normal(0, 1, 1000)
B = rng.uniform(-3, 3, 1000)
C = np.concatenate([rng.normal(-2, 0.5, 500), rng.normal(2, 0.5, 500)])
rng.shuffle(C)
samples = pd.DataFrame({"A": A, "B": B, "C": C})
samples.to_csv(folder / "samples.csv", index=False)

data = load_iris(as_frame=True)
iris = data.data.copy()
features = ["sepal_length", "sepal_width", "petal_length", "petal_width"]
iris.columns = features
iris["species"] = data.target_names[data.target]
iris.to_csv(folder / "iris.csv", index=False)

print("Размер Iris:", iris.shape)
save_table("01_head", iris.head())
info = pd.DataFrame({"Столбец": iris.columns, "Тип": iris.dtypes.astype(str),
                     "Пропуски": iris.isna().sum()})
save_table("02_info", info)
groups = iris.groupby("species")
counts = groups.size()
save_table("03_counts", counts.reset_index(name="Количество"))


def stats(df):
    t = df.agg(["count", "min", "max", "mean", "median", "std"]).T
    t["count"] = t["count"].astype(int)
    t["Q25"] = df.quantile(0.25)
    t["Q75"] = df.quantile(0.75)
    t["R"] = t["max"] - t["min"]
    t["IQR"] = t["Q75"] - t["Q25"]
    return t

s = stats(samples)
t = stats(iris[features])
save_table("04_stats", pd.concat([s, t]).rename_axis("Признак").reset_index())
print("Наибольшее стандартное отклонение:", s["std"].idxmax())
print("Наибольший IQR:", t["IQR"].idxmax())
petals = groups["petal_length"].agg(["count", "mean", "median", "std"])
petals["Q25"] = groups["petal_length"].quantile(0.25)
petals["Q75"] = groups["petal_length"].quantile(0.75)
petals["IQR"] = petals["Q75"] - petals["Q25"]
save_table("05_petals", petals.reset_index())
a = np.sort(A)
ends = pd.DataFrame({"Часть ряда A": ["Начало", "Конец"]})
for i in range(5):
    ends[str(i + 1)] = [a[i], a[-5 + i]]
save_table("06_sorted", ends)


def histograms(names, numbers, file):
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), layout="constrained")
    for ax, name, n in zip(axes, names, numbers):
        x = samples[name]
        if file == "07_hist":
            edges = np.linspace(samples.min().min(), samples.max().max(), n + 1)
        else:
            edges = np.linspace(C.min(), C.max(), n + 1)
        i = "ABC".index(name)
        ax.hist(x, bins=edges, color=fills[i], edgecolor=colors[i], linewidth=0.9)
        if file == "07_hist":
            ax.axvline(x.mean(), color="#242034", lw=3, label="Среднее")
            ax.axvline(x.median(), color="#DC6500", ls="--", lw=2, label="Медиана")
            ax.set_ylim(0, ax.get_ylim()[1] * 1.2)
            ax.legend(fontsize=9)
        ax.set(title=f"Выборка {name}, интервалов {n}", xlabel="Значение",
               ylabel="Число наблюдений")
    save_plot(fig, file)

histograms(["A", "B", "C"], [20, 20, 20], "07_hist")
histograms(["C", "C", "C"], [5, 15, 40], "08_bins")

labels = [f"{n} ({n / len(iris):.1%})" for n in counts]
fig, ax = plt.subplots(figsize=(8, 3.6), layout="constrained")
bars = ax.bar(counts.index, counts, width=0.55, color=fills, edgecolor=colors)
ax.bar_label(bars, labels=labels, padding=4)
ax.set(title="Виды ирисов", xlabel="Вид", ylabel="Число растений", ylim=(0, 60))
save_plot(fig, "09_species")

fig = go.Figure(go.Bar(x=counts.index.tolist(), y=counts.tolist(), text=labels,
                       texttemplate="%{text}", textfont=dict(color="black", size=16),
                       textposition="outside", marker_color=fills,
                       marker_line_color=colors, marker_line_width=1))
fig.update_layout(title="Виды ирисов", xaxis_title="Вид", yaxis_title="Число растений",
                  yaxis_range=[0, 60])
save_html(fig, "10_species")

fig, ax = plt.subplots(figsize=(8, 3.9), layout="constrained")
boxes = ax.boxplot([part.petal_length for name, part in groups], tick_labels=counts.index,
                   whis=(0, 100), patch_artist=True, widths=0.35,
                   medianprops={"color": "black", "linewidth": 2})
for box, fill in zip(boxes["boxes"], fills):
    box.set_facecolor(fill)
ax.set(title="Длина лепестка по видам", xlabel="Вид", ylabel="Длина лепестка, см")
save_plot(fig, "11_box")

fig, ax = plt.subplots(figsize=(8, 4.1), layout="constrained")
interactive = go.Figure()
for i, (name, part) in enumerate(groups):
    x = part.petal_length
    y = part.petal_width
    ax.scatter(x, y, label=name, color=colors[i], marker=["o", "^", "x"][i])
    interactive.add_scatter(x=x.tolist(), y=y.tolist(), mode="markers", name=name,
                            marker=dict(color=colors[i], size=9,
                                        symbol=["circle", "triangle-up", "x"][i]))
ax.set(title="Размеры лепестка", xlabel="Длина лепестка, см", ylabel="Ширина лепестка, см")
ax.legend()
save_plot(fig, "12_scatter")
interactive.update_layout(title="Размеры лепестка", xaxis_title="Длина лепестка, см",
                          yaxis_title="Ширина лепестка, см", legend=dict(x=0.02, y=0.98))
save_html(interactive, "13_scatter")

corr = iris[features].corr(method="pearson")
fig = go.Figure(go.Heatmap(x=features, y=features, z=corr.values.tolist(),
                           colorscale=[[0, "#83449F"], [0.5, "white"], [1, "#087274"]],
                           zmin=-1, zmax=1,
                           texttemplate="%{z:.2f}", textfont=dict(size=19)))
fig.update_layout(title="Корреляции Пирсона между измерениями Iris",
                  yaxis_autorange="reversed", margin=dict(l=135, b=65))
save_html(fig, "14_corr")
pairs = {}
for i in range(len(features)):
    for j in range(i + 1, len(features)):
        pairs[features[i], features[j]] = corr.iloc[i, j]
best = max(pairs, key=lambda pair: abs(pairs[pair]))
print("Самая тесная связь:", best, pairs[best])


def ecdf(ax, x, name, color, left, right):
    values, counts = np.unique(x, return_counts=True)
    y = np.cumsum(counts) / len(x)
    ax.step(np.r_[left, values, right], np.r_[0, y, 1], where="post",
            color=color, label=name, lw=1.8)
    median = np.median(x)
    ax.vlines(median, 0, 0.5, colors=color, linestyles="--")
    ax.plot(median, 0.5, "o", color=color, markersize=5)

def distribution(series, title, xlabel, file):
    fig, ax = plt.subplots(figsize=(8.8, 4.2), layout="constrained")
    left = min(min(x) for x in series.values()) - 0.2
    right = max(max(x) for x in series.values()) + 0.2
    ax.axhline(0.5, color="0.6", lw=1)
    for (name, x), color in zip(series.items(), colors):
        ecdf(ax, x, name, color, left, right)
    ax.set(title=title, xlabel=xlabel, ylabel="Накопленная доля", xlim=(left, right))
    ax.set_yticks(np.arange(0, 1.1, 0.1))
    if file == "16_iris":
        ax.axvline(4, color="0.2", ls="-.", label="4 см")
    ax.legend(loc="lower right")
    save_plot(fig, file)


distribution({"A": A, "B": B, "C": C}, "Эмпирические функции распределения A, B и C",
             "Значение", "15_samples")
by_species = {name: part.petal_length.to_numpy() for name, part in groups}
distribution(by_species, "Распределение длины лепестка по видам",
             "Длина лепестка, см", "16_iris")
short = (iris.petal_length <= 4).groupby(iris.species)
check = pd.DataFrame({"Всего": counts, "До 4 см включительно": short.sum(),
                      "Доля": short.mean()})
save_table("17_share", check.reset_index())

x = by_species["versicolor"]
rows = []
for i in range(1000):
    sample = rng.choice(x, size=len(x), replace=True)
    rows.append([i + 1, sample.mean(), np.median(sample)])
boot = pd.DataFrame(rows, columns=["Номер", "Среднее", "Медиана"])
boot.to_csv(folder / "18_boot.csv", index=False, encoding="utf-8-sig")
save_table("18_first", boot.head())
original = [x.mean(), np.median(x)]
summary = pd.DataFrame({"Показатель": ["Среднее", "Медиана"], "Исходное, см": original,
                        "Мин., см": boot.iloc[:, 1:].min().values,
                        "Макс., см": boot.iloc[:, 1:].max().values,
                        "Среднее, см": boot.iloc[:, 1:].mean().values,
                        "Ст. откл., см": boot.iloc[:, 1:].std().values})
save_table("19_summary", summary)

fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained", sharex=True)
edges = np.linspace(boot.iloc[:, 1:].min().min(), boot.iloc[:, 1:].max().max(), 21)
for ax, name, value in zip(axes, ["Среднее", "Медиана"], original):
    i = 0 if name == "Среднее" else 1
    ax.hist(boot[name], bins=edges, color=fills[i], edgecolor=colors[i])
    ax.axvline(value, color="black", lw=2, ls="--", label=f"Исходное значение {value:g}")
    ax.set(title=name + " по выборкам versicolor", xlabel=name + ", см",
           ylabel="Число выборок")
    ax.legend(fontsize=9)
save_plot(fig, "20_boot")

page = make_page(folder)
if __name__ == "__main__":
    webbrowser.open(page.as_uri())
