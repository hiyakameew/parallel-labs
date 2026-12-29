"""Автоматическая проверка CUDA-результата с помощью NumPy.

Запуск:
    python verify.py
    python verify.py input/Matrix(A).txt input/Matrix(B).txt output/RESULT.txt
"""
import sys
from pathlib import Path

import numpy as np


def read_matrix(path: str | Path) -> np.ndarray:
    values = Path(path).read_text(encoding="utf-8").split()
    if not values:
        raise ValueError(f"Пустой файл: {path}")
    n = int(values[0])
    data = np.asarray(values[1:], dtype=np.float64)
    if data.size != n * n:
        raise ValueError(f"В {path}: ожидалось {n*n} элементов, найдено {data.size}")
    return data.reshape(n, n)


def verify(path_a: str | Path, path_b: str | Path,
           path_c: str | Path) -> bool:
    a = read_matrix(path_a)
    b = read_matrix(path_b)
    c = read_matrix(path_c)
    if a.shape != b.shape or a.shape != c.shape:
        return False
    expected = a @ b
    return bool(np.allclose(expected, c, rtol=1e-9, atol=1e-9))


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    paths = sys.argv[1:] or [
        base / "input/Matrix(A).txt",
        base / "input/Matrix(B).txt",
        base / "output/RESULT.txt",
    ]
    if len(paths) != 3:
        raise SystemExit("Использование: python verify.py [A.txt B.txt C.txt]")
    try:
        ok = verify(*paths)
    except (OSError, ValueError) as error:
        print(f"ОШИБКА ПРОВЕРКИ: {error}")
        raise SystemExit(1)
    print("ВЕРИФИКАЦИЯ ПРОЙДЕНА: результаты совпадают"
          if ok else "ОШИБКА ВЕРИФИКАЦИИ: результаты различаются")
    raise SystemExit(0 if ok else 1)
