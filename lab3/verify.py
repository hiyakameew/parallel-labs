"""Проверка всех результатов через NumPy: python verify.py"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def read_matrix(name):
    values = (HERE / name).read_text().split()
    n = int(values[0])
    return np.array(values[1:], dtype=float).reshape(n, n)


report, ok = [], True
for suffix in ["", "_200", "_400", "_800", "_1200", "_1600", "_2000"]:
    names = [f"Matrix(A){suffix}.txt", f"Matrix(B){suffix}.txt", f"RESULT{suffix}.txt"]
    size = suffix[1:] or "4"
    if not all((HERE / name).exists() for name in names):
        report.append(f"N={size}: НЕТ ФАЙЛОВ")
        ok = False
        continue
    a, b, c = map(read_matrix, names)
    good = np.allclose(a @ b, c, rtol=1e-9, atol=1e-9)
    ok = ok and good
    report.append(f"N={size}: {'совпадает' if good else 'ОШИБКА'}")

report.append("ИТОГ: " + ("ВЕРИФИКАЦИЯ ПРОЙДЕНА" if ok else "ВЕРИФИКАЦИЯ НЕ ПРОЙДЕНА"))
print("\n".join(report))
(HERE / "verification.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
sys.exit(0 if ok else 1)
