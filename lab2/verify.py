"""Проверка через NumPy: python verify.py [A B C]"""
import sys
from pathlib import Path

import numpy as np


def read_matrix(path):
    values = Path(path).read_text().split()
    n = int(values[0])
    return np.array(values[1:], dtype=float).reshape(n, n)


def verify(a, b, c):
    return np.allclose(read_matrix(a) @ read_matrix(b), read_matrix(c),
                       rtol=1e-9, atol=1e-9)


if __name__ == "__main__":
    here = Path(__file__).parent
    files = sys.argv[1:] or [here / name for name in
                             ("Matrix(A).txt", "Matrix(B).txt", "RESULT.txt")]
    ok = verify(*files)
    print("ВЕРИФИКАЦИЯ ПРОЙДЕНА" if ok else "ОШИБКА ВЕРИФИКАЦИИ")
    if not sys.argv[1:]:  # обычный запуск: записываем итог в final.txt
        report = here / "final.txt"
        head = report.read_text(encoding="utf-8").split("ВЕРИФИКАЦИЯ")[0]
        report.write_text(head + "ВЕРИФИКАЦИЯ\nРезультат проверен через Python\n"
                          f"Результаты совпадают: {'ДА' if ok else 'НЕТ'}\n",
                          encoding="utf-8")
    sys.exit(0 if ok else 1)
