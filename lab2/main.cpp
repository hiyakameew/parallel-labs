// Перемножение квадратных матриц C = A * B с помощью OpenMP.
// Без аргументов: Matrix(A).txt, Matrix(B).txt -> RESULT.txt, final.txt
// С аргументами:  matrix A B C info потоки повторы
#include <omp.h>
#include <algorithm>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

using Matrix = std::vector<double>;

bool readMatrix(const std::string& path, Matrix& m, int& n) {
    std::ifstream in(path);
    if (!(in >> n) || n <= 0) return false;
    m.resize(static_cast<size_t>(n) * n);
    for (double& x : m)
        if (!(in >> x)) return false;
    return true;
}

// Строки матрицы C делятся между потоками поровну, общих записей нет.
int multiply(const Matrix& a, const Matrix& b, Matrix& c, int n, int threads) {
    int used = 1;
    std::fill(c.begin(), c.end(), 0.0);
#pragma omp parallel num_threads(threads)
    {
#pragma omp single
        used = omp_get_num_threads();
#pragma omp for schedule(static)
        for (int i = 0; i < n; ++i)
            for (int k = 0; k < n; ++k) {
                const double aik = a[static_cast<size_t>(i) * n + k];
                for (int j = 0; j < n; ++j)
                    c[static_cast<size_t>(i) * n + j] += aik * b[static_cast<size_t>(k) * n + j];
            }
    }
    return used;
}

int main(int argc, char** argv) {
    if (argc != 1 && argc != 7) {
        std::cerr << "Usage: matrix [A B result info threads repeats]\n";
        return 1;
    }
    const bool custom = argc == 7;
    const std::string fa = custom ? argv[1] : "Matrix(A).txt";
    const std::string fb = custom ? argv[2] : "Matrix(B).txt";
    const std::string fc = custom ? argv[3] : "RESULT.txt";
    const std::string fi = custom ? argv[4] : "final.txt";
    const int threads = custom ? std::stoi(argv[5]) : omp_get_max_threads();
    const int repeats = custom ? std::stoi(argv[6]) : 1;

    Matrix a, b;
    int n = 0, nb = 0;
    if (threads < 1 || repeats < 1 || !readMatrix(fa, a, n) || !readMatrix(fb, b, nb) || n != nb) {
        std::cerr << "Input error\n";
        return 1;
    }

    Matrix c(a.size());
    std::vector<double> times;
    int used = 1;
    for (int r = 0; r < repeats; ++r) {
        const double start = omp_get_wtime();
        used = multiply(a, b, c, n, threads);
        times.push_back(omp_get_wtime() - start);
    }
    std::sort(times.begin(), times.end());
    const double time = times[times.size() / 2];  // медиана

    std::ofstream out(fc);
    out << n << '\n' << std::setprecision(17);
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < n; ++j)
            out << c[static_cast<size_t>(i) * n + j] << (j + 1 == n ? '\n' : ' ');

    const long long ops = 2LL * n * n * n;
    std::ofstream info(fi);
    info << "ЛАБОРАТОРНАЯ РАБОТА: 2\n\n"
         << "ВХОДНЫЕ ДАННЫЕ:\n\n"
         << "Размер матрицы: " << n << 'x' << n << "\n\n"
         << "Матрица A: " << fa << '\n'
         << "Матрица B: " << fb << "\n\n"
         << "РЕЗУЛЬТАТЫ\n"
         << "Результат в: " << fc << "\n\n"
         << "СТАТИСТИКА ВЫПОЛНЕНИЯ\n"
         << "Потоков: " << used << '\n'
         << "Время выполнения: " << std::fixed << std::setprecision(6) << time * 1000 << " ms\n"
         << "Объем задачи (операций): " << ops << "\n\n"
         << "ВЕРИФИКАЦИЯ\n"
         << "Не выполнялась (запустите verify.py)\n";
    if (!out || !info) {
        std::cerr << "Output error\n";
        return 1;
    }
    std::cout << "N=" << n << ", threads=" << used << ", time=" << time << " s\n";
}
