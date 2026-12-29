
"""Графики и результаты MPI-экспериментов."""

import csv
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


SCRIPTS = Path(__file__).resolve().parent
DATA = SCRIPTS.parent / "lab3_results"

FIGURES = SCRIPTS / "figures"
FIGURES.mkdir(exist_ok=True)

sizes = [200, 400, 800, 1200, 1600, 2000]
procs = [1, 2, 4, 8]

data = {}

for n in sizes:
    for p in procs:
        filename = DATA / f"info_N{n}_P{p}.txt"

        if not filename.exists():
            raise FileNotFoundError(f"Не найден файл: {filename}")

        content = filename.read_text(encoding="utf-8")

        match = re.search(
            r"Execution time:\s*([\d.]+)\s*ms",
            content
        )

        if not match:
            raise ValueError(f"Не удалось прочитать время: {filename}")

        time_s = float(match.group(1)) / 1000
        data[n, p] = time_s


with open(
    SCRIPTS / "results.csv",
    "w",
    newline="",
    encoding="utf-8"
) as file:
    writer = csv.writer(file)
    writer.writerow(["size", "processes", "time_s"])

    for n in sizes:
        for p in procs:
            writer.writerow([n, p, data[n, p]])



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


chart(
    "time_by_size.png",
    sizes,
    [
        (f"процессов: {p}", [data[n, p] for n in sizes])
        for p in procs
    ],
    "Размер матрицы N",
    "Время, с"
)

chart(
    "speedup.png",
    procs,
    [
        (f"N={n}", [data[n, 1] / data[n, p] for p in procs])
        for n in sizes
    ],
    "Число процессов",
    "Ускорение"
)



def table(value):
    head = "| N | " + " | ".join(
        f"P={p}" for p in procs
    ) + " |\n"

    head += "|---|" + "|".join(
        ["---:"] * len(procs)
    ) + "|\n"

    return head + "".join(
        f"| {n} | "
        + " | ".join(value(n, p) for p in procs)
        + " |\n"
        for n in sizes
    )


# Расчёт результатов
big = sizes[-1]
best = min(procs, key=lambda p: data[big, p])
speedup = data[big, 1] / data[big, best]
efficiency = speedup / best

text = (
    "### Время выполнения, с\n\n"
    + table(lambda n, p: f"{data[n, p]:.4f}")
    + "\n### Ускорение\n\n"
    + table(lambda n, p: f"{data[n, 1] / data[n, p]:.2f}")
    + "\n### Эффективность\n\n"
    + table(
        lambda n, p: f"{data[n, 1] / data[n, p] / p:.2f}"
    )
    + "\n### Графики\n\n"
    + "![Время](figures/time_by_size.png)\n\n"
    + "![Ускорение](figures/speedup.png)\n\n"
    + "### Выводы\n\n"
    + f"- Для N={big} наименьшее время получено "
    + f"на {best} процессах: {data[big, best]:.4f} с.\n"
    + f"- Ускорение при этом составляет {speedup:.2f}, "
    + f"эффективность — {efficiency:.2f}.\n"
    + f"- Для N={sizes[0]} ускорение на {best} процессах "
    + f"составляет "
    + f"{data[sizes[0], 1] / data[sizes[0], best]:.2f}.\n"
)


readme = SCRIPTS.parent / "README.md"

if readme.exists():
    head = readme.read_text(
        encoding="utf-8"
    ).split("## Результаты")[0]
else:
    head = "# Лабораторная работа №3 (MPI)\n\n"

readme.write_text(
    head + "## Результаты\n\n" + text,
    encoding="utf-8"
)

print("results.csv создан.")
print("Графики сохранены в папке figures.")
print("README.md обновлён.")
print("Обработано экспериментов:", len(data))
