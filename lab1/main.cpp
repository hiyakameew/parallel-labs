// Перемножение квадратных матриц C = A * B.
// Запуск без аргументов: Matrix(A).txt, Matrix(B).txt -> RESULT.txt, final.txt
// Свои файлы: matrix A.txt B.txt C.txt info.txt
#include <chrono>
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

int main(int argc, char** argv) {
    if (argc != 1 && argc != 5) {
        std::cerr << "Usage: matrix [A B result info]\n";
        return 1;
    }
    const bool custom = argc == 5;
    Matrix a, b;
    int n = 0, nb = 0;
    if (!readMatrix(custom ? argv[1] : "Matrix(A).txt", a, n) ||
        !readMatrix(custom ? argv[2] : "Matrix(B).txt", b, nb) || n != nb) {
        std::cerr << "Input error\n";
        return 1;
    }

    Matrix c(a.size(), 0.0);
    const auto start = std::chrono::steady_clock::now();
    for (int i = 0; i < n; ++i)
        for (int k = 0; k < n; ++k)  // порядок i-k-j эффективнее использует кэш
            for (int j = 0; j < n; ++j)
                c[static_cast<size_t>(i) * n + j] +=
                    a[static_cast<size_t>(i) * n + k] * b[static_cast<size_t>(k) * n + j];
    const auto stop = std::chrono::steady_clock::now();
    const double time = std::chrono::duration<double>(stop - start).count();

    std::ofstream out(custom ? argv[3] : "RESULT.txt");
    out << n << '\n' << std::setprecision(17);
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < n; ++j)
            out << c[static_cast<size_t>(i) * n + j] << (j + 1 == n ? '\n' : ' ');

    const long long ops = 2LL * n * n * n;
    std::ofstream info(custom ? argv[4] : "final.txt");
    info << "ЛАБОРАТОРНАЯ РАБОТА: 1\n\n"
         << "ВХОДНЫЕ ДАННЫЕ:\n\n"
         << "Размер матрицы: " << n << 'x' << n << "\n\n"
         << "Матрица A: " << (custom ? argv[1] : "Matrix(A).txt") << '\n'
         << "Матрица B: " << (custom ? argv[2] : "Matrix(B).txt") << "\n\n"
         << "РЕЗУЛЬТАТЫ\n"
         << "Результат в: " << (custom ? argv[3] : "RESULT.txt") << "\n\n"
         << "СТАТИСТИКА ВЫПОЛНЕНИЯ\n"
         << "Время выполнения: " << std::fixed << std::setprecision(6) << time * 1000 << " ms\n"
         << "Объем задачи (операций): " << ops << "\n\n"
         << "ВЕРИФИКАЦИЯ\n"
         << "Не выполнялась (запустите verify.py)\n";
    if (!out || !info) {
        std::cerr << "Output error\n";
        return 1;
    }
    std::cout << "N=" << n << ", operations=" << ops << ", time=" << time << " s\n";
}
