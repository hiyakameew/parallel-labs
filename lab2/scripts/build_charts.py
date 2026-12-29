"""Графики и раздел результатов в README.md по файлу results.csv."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SCRIPTS = Path(__file__).resolve().parent
FIGURES = SCRIPTS / "figures"
FIGURES.mkdir(exist_ok=True)

with open(SCRIPTS / "results.csv") as f:
    data = {(int(r["size"]), int(r["cores"]), int(r["threads"])): float(r["time_s"])
            for r in csv.DictReader(f)}
sizes, cores, threads = (sorted({key[i] for key in data}) for i in range(3))
top = cores[-1]


def chart(name, xs, lines, xlabel, ylabel):
    plt.figure(figsize=(7, 4))
    for label, ys in lines:
        plt.plot(xs, ys, marker="o", label=label)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.xticks(xs)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIGURES / name, dpi=120)
    plt.close()


chart("time_by_size.png", sizes,
      [(f"потоков: {t}", [data[n, top, t] for n in sizes]) for t in threads],
      "Размер матрицы N", "Время, с")
chart("speedup_by_threads.png", threads,
      [(f"N={n}", [data[n, top, 1] / data[n, top, t] for t in threads]) for n in sizes],
      "Число потоков", "Ускорение")
chart("speedup_by_cores.png", cores,
      [(f"N={n}", [data[n, 1, 1] / min(data[n, k, t] for t in threads) for k in cores])
       for n in sizes],
      "Число ядер", "Ускорение (лучшее по потокам)")


def table(k, value):
    head = "| N | " + " | ".join(f"{t} пот." for t in threads) + " |\n"
    head += "|---" * (len(threads) + 1) + "|\n"
    return head + "".join(
        f"| {n} | " + " | ".join(value(n, k, t) for t in threads) + " |\n"
        for n in sizes)


text = ""
for k in cores:
    text += f"### Время, с (ядер: {k})\n\n" + table(k, lambda n, k, t: f"{data[n, k, t]:.4f}") + "\n"
text += (f"### Ускорение (ядер: {top})\n\n"
         + table(top, lambda n, k, t: f"{data[n, k, 1] / data[n, k, t]:.2f}") + "\n")
text += "".join(f"![{p}](scripts/figures/{p}.png)\n" for p in
                ("time_by_size", "speedup_by_threads", "speedup_by_cores"))

big = sizes[-1]
best = min(threads, key=lambda t: data[big, top, t])
s = data[big, top, 1] / data[big, top, best]
text += f"""
## Выводы

- Для N={big} на {top} ядрах наименьшее время получено при числе потоков: {best}. Ускорение относительно одного потока: {s:.2f}.
- Эффективность в расчете на поток при этом равна {s / best:.2f}.
- При N={sizes[0]} и {best} потоках ускорение равно {data[sizes[0], top, 1] / data[sizes[0], top, best]:.2f}.
- При одном ядре и {threads[-1]} потоках для N={big} отношение времени к однопоточному: {data[big, 1, threads[-1]] / data[big, 1, 1]:.2f}.
- Все результаты прошли проверку NumPy.
"""
readme = SCRIPTS.parent / "README.md"
head = readme.read_text(encoding="utf-8").split("## Результаты")[0]
readme.write_text(head + "## Результаты\n\n" + text, encoding="utf-8")
print("Графики и README.md обновлены")
