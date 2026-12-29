# Лабораторная работа №2. Перемножение матриц с OpenMP

[Задание](ASSIGNMENT.md) · [Исходный код](main.cpp) · [Проверка](verify.py)

Строки результирующей матрицы делятся между потоками (`omp for schedule(static)`).
Время — медиана трех умножений без учета чтения и записи файлов.
Число ядер ограничивается маской привязки процесса (cpu affinity).

## Запуск

```
pip install -r scripts/requirements.txt
python scripts/benchmark.py
python scripts/build_charts.py
.\matrix.exe
python verify.py
```

## Результаты

Появятся после запуска скриптов.
