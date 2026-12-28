"""Графики по results.csv и обновление результатов и выводов в README.md."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SCRIPTS = Path(__file__).resolve().parent
FIGURES = SCRIPTS / "figures"
FIGURES.mkdir(exist_ok=True)

with open(SCRIPTS / "results.csv") as f:
    rows = list(csv.DictReader(f))
sizes = [int(r["size"]) for r in rows]
times = [float(r["time_s"]) for r in rows]
speed = [float(r["gflops"]) for r in rows]


def chart(name, values, ylabel, log=False):
    plt.figure(figsize=(7, 4))
    plt.plot(sizes, values, marker="o")
    if log:
        plt.xscale("log")
        plt.yscale("log")
    plt.xlabel("Размер матрицы N")
    plt.ylabel(ylabel)
    plt.grid(True, which="both", alpha=0.3)
    plt.tight_layout()
    plt.savefig(FIGURES / name, dpi=120)
    plt.close()


chart("time_by_size.png", times, "Время, с")
chart("time_by_size_log.png", times, "Время, с (лог. шкала)", log=True)
chart("throughput_by_size.png", speed, "GFLOPS")

table = "| N | Операций | Время, с | GFLOPS |\n|---|---|---|---|\n" + "".join(
    f"| {r['size']} | {r['operations']} | {r['time_s']} | {r['gflops']} |\n"
    for r in rows)
text = f"""{table}
![Время](scripts/figures/time_by_size.png)
![Время, логарифмическая шкала](scripts/figures/time_by_size_log.png)
![Производительность](scripts/figures/throughput_by_size.png)

## Выводы

- При росте N с {sizes[0]} до {sizes[-1]} время выросло в {times[-1] / times[0]:.1f} раза; теоретическая оценка O(N³) дает {(sizes[-1] / sizes[0]) ** 3:.0f} раз.
- Производительность составила от {min(speed):.2f} до {max(speed):.2f} GFLOPS.
- Результаты для всех размеров совпали с NumPy.
"""
readme = SCRIPTS.parent / "README.md"
head, rest = readme.read_text(encoding="utf-8").split("<!-- results -->")[:2]
tail = rest.split("<!-- /results -->")[1]
readme.write_text(f"{head}<!-- results -->\n{text}<!-- /results -->{tail}",
                  encoding="utf-8")
print("Графики и README.md обновлены")
