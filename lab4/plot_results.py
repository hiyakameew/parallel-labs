"""Построение графиков по results.csv."""
import csv
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
with (ROOT / "results.csv").open(encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))

if not rows:
    raise SystemExit("results.csv пуст. Сначала выполните benchmark.py.")

sizes = sorted({int(row["N"]) for row in rows})
blocks = sorted({(int(row["block_x"]), int(row["block_y"])) for row in rows})

plt.figure()
for block in blocks:
    selected = [r for r in rows
                if (int(r["block_x"]), int(r["block_y"])) == block]
    selected.sort(key=lambda r: int(r["N"]))
    plt.plot([int(r["N"]) for r in selected],
             [float(r["kernel_ms_median"]) for r in selected],
             marker="o", label=f"{block[0]}x{block[1]}")
plt.xlabel("Размер матрицы N")
plt.ylabel("Время CUDA kernel, мс")
plt.title("Зависимость времени CUDA от размера матрицы")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(ROOT / "time_by_size.png", dpi=160)
plt.close()

plt.figure()
for n in sizes:
    selected = [r for r in rows if int(r["N"]) == n]
    selected.sort(key=lambda r: (int(r["block_x"]), int(r["block_y"])))
    labels = [f'{r["block_x"]}x{r["block_y"]}' for r in selected]
    values = [float(r["kernel_ms_median"]) for r in selected]
    plt.plot(labels, values, marker="o", label=f"N={n}")
plt.xlabel("Размер блока (X x Y)")
plt.ylabel("Время CUDA kernel, мс")
plt.title("Влияние конфигурации блока на время вычислений")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(ROOT / "time_by_block.png", dpi=160)
plt.close()

print("Графики сохранены: time_by_size.png, time_by_block.png")
