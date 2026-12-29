# Лабораторная работа №4 — умножение матриц на CUDA

Проект является CUDA-продолжением ЛР №1. Сохраняются входной формат матриц,
умножение `C = A * B`, файл результата и независимая проверка Python/NumPy.

## Состав проекта

- `src/main.cu` — CUDA-программа.
- `input/Matrix(A).txt`, `input/Matrix(B).txt` — пример входных матриц 4x4.
- `output/` — сюда записываются результат и статистика.
- `verify.py` — автоматическая проверка результата через NumPy.
- `benchmark.py` — эксперименты по размерам и конфигурациям CUDA.
- `plot_results.py` — построение графиков по `results.csv`.

## Требования

- NVIDIA GPU с поддержкой CUDA (GTX 1650 подходит; Compute Capability 7.5).
- Установленный NVIDIA-драйвер.
- CUDA Toolkit с компилятором `nvcc`.
- Python 3 и библиотеки из `requirements.txt`.

Проверка установки в терминале:

```bash
nvidia-smi
nvcc --version
```

## Сборка

Откройте терминал в корне проекта.

### Windows (PowerShell / Developer PowerShell for Visual Studio)

```powershell
nvcc -O2 -std=c++17 src/main.cu -o matrix_cuda.exe
```

### Linux

```bash
nvcc -O2 -std=c++17 src/main.cu -o matrix_cuda
```

Если `nvcc` не найден, сначала установите CUDA Toolkit и откройте новый терминал.
Для сборки под Windows нужен совместимый MSVC из Visual Studio / Build Tools.

## Обычный запуск на примерах 4x4

Windows:

```powershell
.\matrix_cuda.exe
python verify.py
```

Linux:

```bash
./matrix_cuda
python3 verify.py
```

Результат появится в `output/RESULT.txt`, статистика — в `output/final.txt`.

## Ручной запуск с собственными файлами и блоком

```text
matrix_cuda A.txt B.txt C.txt info.txt blockX blockY
```

Например:

```powershell
.\matrix_cuda.exe input/Matrix(A).txt input/Matrix(B).txt output/RESULT.txt output/final.txt 16 16
```

Допустимы положительные blockX и blockY, произведение не более 1024 потоков
на блок. Размеры матрицы не обязаны делиться на размер блока.

## Автоматические эксперименты

Установите Python-зависимости:

```bash
python -m pip install -r requirements.txt
```

После сборки CUDA-программы:

Windows:
```powershell
python benchmark.py --exe .\matrix_cuda.exe
```

Linux:
```bash
python3 benchmark.py --exe ./matrix_cuda
```

Скрипт проверяет каждое вычисление через NumPy и записывает медианное время
пяти запусков в `results.csv`. Для быстрой отладки можно указать, например,
`--repeats 2`.

Проверяемые размеры: 100, 200, 300, 500, 1024, 2048.
Проверяемые блоки: 8x8, 16x16, 32x8, 8x32, 32x32.

После экспериментов:

```bash
python plot_results.py
```

Будут созданы `time_by_size.png` и `time_by_block.png`.

## Что измеряется

- `kernel_ms_median` — медианное время CUDA-ядра по CUDA Events.
- `total_ms_median` — полное время внутри измеряемого участка: передача A/B
  на GPU, запуск ядра и возврат C на CPU. Выделение памяти не включено.
- `operations` — условный объём `2*N^3` операций, как в ЛР №1.
- `GFLOPS` — `2*N^3 / время_ядра_в_секундах / 10^9`.

Первый запуск ядра используется для прогрева и не входит в kernel time.
Время чтения входных файлов и записи результата также не входит в GPU kernel time.

## Важные замечания для отчёта

1. Не подставляйте вымышленные времена: используйте значения из своего `results.csv`.
2. В отчёт добавьте модель GPU, версию CUDA Toolkit, таблицу экспериментов,
   два графика и результат NumPy-верификации.
3. Сравнивая ЛР №1 и ЛР №4, учитывайте, что в ЛР №1 измерялось CPU-умножение,
   а здесь отдельно приводятся время ядра и полное время с передачами.
4. Простое ядро назначает одному потоку один элемент C. Это базовая CUDA-реализация;
   shared-memory оптимизация не используется.
