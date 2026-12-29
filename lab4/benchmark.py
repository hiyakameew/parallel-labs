"""Эксперименты по размерам матриц и конфигурациям CUDA.

Программа создаёт тестовые матрицы, запускает CUDA-приложение для каждой
комбинации параметров, проверяет результат NumPy и сохраняет results.csv.
"""
import argparse
import csv
import statistics
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from verify import verify

SIZES = [100, 200, 300, 500, 1024, 2048]
BLOCKS = [(8, 8), (16, 16), (32, 8), (8, 32), (32, 32)]
REPEATS = 5


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--exe", default="matrix_cuda.exe" if __import__("os").name == "nt"
                        else "./matrix_cuda", help="Путь к собранной CUDA-программе")
    parser.add_argument("--repeats", type=int, default=REPEATS)
    args = parser.parse_args()

    root = Path(__file__).resolve().parent
    exe = Path(args.exe).resolve()
    if not exe.exists():
        raise SystemExit(f"Не найден исполняемый файл: {exe}. Сначала соберите main.cu.")
    if args.repeats < 1:
        raise SystemExit("--repeats должен быть не меньше 1")

    rng = np.random.default_rng(42)
    rows = []
    with tempfile.TemporaryDirectory() as temp_dir:
        temp = Path(temp_dir)
        a_path, b_path = temp / "A.txt", temp / "B.txt"
        c_path, info_path = temp / "C.txt", temp / "info.txt"

        for n in SIZES:
            a = rng.integers(1, 10, size=(n, n)).astype(np.float64)
            b = rng.integers(1, 10, size=(n, n)).astype(np.float64)
            np.savetxt(a_path, a, fmt="%.0f", header=str(n), comments="")

            np.savetxt(b_path, b, fmt="%.0f", header=str(n), comments="")

            for bx, by in BLOCKS:
                kernel_times = []
                total_times = []
                for _ in range(args.repeats):
                    subprocess.run(
                        [str(exe), str(a_path), str(b_path), str(c_path),
                         str(info_path), str(bx), str(by)],
                        check=True,
                        stdout=subprocess.DEVNULL,
                    )
                    if not verify(a_path, b_path, c_path):
                        raise SystemExit(
                            f"Верификация не пройдена: N={n}, block={bx}x{by}"
                        )
                    info = info_path.read_text(encoding="utf-8")
                    for line in info.splitlines():
                        if line.startswith("Время CUDA kernel:"):
                            kernel_times.append(float(line.split(":")[1].split()[0]))
                        elif line.startswith("Полное время"):
                            total_times.append(float(line.split(":")[1].split()[0]))

                ops = 2 * n**3
                median_ms = statistics.median(kernel_times)
                gflops = ops / (median_ms / 1000.0) / 1e9 if median_ms else 0.0
                rows.append([
                    n, ops, bx, by, (n + bx - 1) // bx,
                    (n + by - 1) // by, f"{median_ms:.6f}",
                    f"{statistics.median(total_times):.6f}", f"{gflops:.3f}",
                    args.repeats, "PASS",
                ])
                print(f"N={n}, block={bx}x{by}: {median_ms:.6f} ms, проверка PASS")

    output = root / "results.csv"
    with output.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow([
            "N", "operations", "block_x", "block_y", "grid_x", "grid_y",
            "kernel_ms_median", "total_ms_median", "GFLOPS", "repeats",
            "verification",
        ])
        writer.writerows(rows)
    print(f"\nЭксперименты завершены. Таблица сохранена: {output}")


if __name__ == "__main__":
    main()
