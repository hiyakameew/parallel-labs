
"""Проверка всех результатов MPI через NumPy: python verify.py"""

import sys
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent

SIZES = [200, 400, 800, 1200, 1600, 2000]
PROCESSES = [1, 2, 4, 8]


def read_matrix(name):
    values = (HERE / name).read_text().split()

    n = int(values[0])
    matrix = np.array(values[1:], dtype=float)

    if matrix.size != n * n:
        raise ValueError(
            f"Неверное количество элементов в файле {name}"
        )

    return matrix.reshape(n, n)


def main():
    report = []
    total = 0
    passed = 0

    for n in SIZES:
        a_name = f"A{n}.txt"
        b_name = f"B{n}.txt"

        if not (HERE / a_name).exists() or not (HERE / b_name).exists():
            report.append(f"N={n}: НЕТ ВХОДНЫХ ФАЙЛОВ")
            continue

        a = read_matrix(a_name)
        b = read_matrix(b_name)

        expected = a @ b

        for p in PROCESSES:
            c_name = f"C{n}_p{p}.txt"
            total += 1

            if not (HERE / c_name).exists():
                report.append(
                    f"N={n}, P={p}: НЕТ ФАЙЛА {c_name}"
                )
                continue

            c = read_matrix(c_name)

            good = np.allclose(
                expected,
                c,
                rtol=1e-9,
                atol=1e-9
            )

            if good:
                passed += 1
                report.append(f"N={n}, P={p}: совпадает")
            else:
                report.append(f"N={n}, P={p}: ОШИБКА")

    report.append("")
    report.append(f"Проверено: {passed}/{total}")

    all_ok = passed == total

    report.append(
        "ИТОГ: " + (
            "ВЕРИФИКАЦИЯ ПРОЙДЕНА"
            if all_ok
            else "ВЕРИФИКАЦИЯ НЕ ПРОЙДЕНА"
        )
    )

    result = "\n".join(report)

    print(result)

    (HERE / "verification.txt").write_text(
        result + "\n",
        encoding="utf-8"
    )

    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
1