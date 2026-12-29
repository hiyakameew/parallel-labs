"""Замеры: разные размеры, числа потоков и числа ядер."""
import csv
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import psutil

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
sys.path.insert(0, str(ROOT))
from verify import verify

SIZES = [200, 400, 800, 1200, 1600, 2000]
THREADS = [1, 2, 4, 8, 16]
CORES = [1, 2, 4, 8, 16]
REPEATS = 3

os.chdir(ROOT)
exe = str(ROOT / ("matrix.exe" if os.name == "nt" else "matrix"))
subprocess.run(["g++", "-O2", "-std=c++17", "-fopenmp", "-static",
                "main.cpp", "-o", exe], check=True)

process = psutil.Process()
available = process.cpu_affinity()
physical = psutil.cpu_count(logical=False) or len(available)
step = 2 if len(available) == 2 * physical else 1
core_ids = available[::step][:physical]
cores_list = [k for k in CORES if k <= len(core_ids)]
print(f"Физических ядер: {physical}, логических: {len(available)}")

rng = np.random.default_rng(42)
rows = []
for n in SIZES:
    a, b = f"Matrix(A)_{n}.txt", f"Matrix(B)_{n}.txt"
    for path in (a, b):
        np.savetxt(path, rng.integers(1, 10, (n, n)), fmt="%d",
                   header=str(n), comments="")
    for cores in cores_list:
        process.cpu_affinity(core_ids[:cores])
        for threads in THREADS:

            stats = Path(f"stats_{n}_T{threads}.txt")
            subprocess.run([exe, a, b, "RESULT.txt", str(stats),
                            str(threads), str(REPEATS)],
                           check=True, stdout=subprocess.DEVNULL)
            text = stats.read_text(encoding="utf-8")
            ms = re.search(r"Время выполнения: ([\d.]+) ms", text).group(1)
            ok = verify(a, b, "RESULT.txt")
            stats.write_text(text.split("ВЕРИФИКАЦИЯ")[0]
                             + "ВЕРИФИКАЦИЯ\nРезультаты совпадают: "
                             + ("ДА" if ok else "НЕТ") + "\n", encoding="utf-8")
            if not ok:
                sys.exit(f"Ошибка верификации: N={n}, потоков={threads}")
            t = float(ms) / 1000
            rows.append([n, cores, threads, f"{t:.6f}"])
            print(f"N={n} ядер={cores} потоков={threads}: {t:.4f} с", flush=True)
        process.cpu_affinity(available)

with open(SCRIPTS / "results.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["size", "cores", "threads", "time_s"])
    writer.writerows(rows)


subprocess.run([exe], check=True)