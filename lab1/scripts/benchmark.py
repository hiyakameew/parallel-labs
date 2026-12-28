"""Сборка программы и замеры времени для разных размеров матриц."""
import csv
import os
import re
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
sys.path.insert(0, str(ROOT))
from verify import verify  # noqa: E402

SIZES = [100, 200, 300, 400, 500]
REPEATS = 5

exe = ROOT / ("matrix.exe" if os.name == "nt" else "matrix")
subprocess.run(["g++", "-O2", "-std=c++17", "-static", str(ROOT / "main.cpp"),
                "-o", str(exe)], check=True)

rng = np.random.default_rng(42)
rows = []
with tempfile.TemporaryDirectory() as tmp:
    a, b, c, info = (Path(tmp) / f"{x}.txt" for x in ("a", "b", "c", "info"))
    for n in SIZES:
        for path in (a, b):
            np.savetxt(path, rng.integers(1, 10, (n, n)), fmt="%d",
                       header=str(n), comments="")
        times = []
        for _ in range(REPEATS):
            subprocess.run([str(exe), str(a), str(b), str(c), str(info)],
                           check=True, stdout=subprocess.DEVNULL)
            text = info.read_text(encoding="utf-8")
            ms = re.search(r"Время выполнения: ([\d.]+) ms", text).group(1)
            times.append(float(ms) / 1000)
        if not verify(a, b, c):
            sys.exit(f"Ошибка верификации при N={n}")
        t = statistics.median(times)
        rows.append([n, 2 * n**3, f"{t:.9f}", f"{2 * n**3 / t / 1e9:.3f}"])
        print(f"N={n}: {t:.6f} с, проверка пройдена")

with open(SCRIPTS / "results.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["size", "operations", "time_s", "gflops"])
    writer.writerows(rows)
