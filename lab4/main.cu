// Формат входного файла: N, затем N*N чисел (по строкам или через пробел).
// Запуск:
//   matrix_cuda.exe
//   matrix_cuda.exe A.txt B.txt C.txt info.txt [blockX] [blockY]

#include <cuda_runtime.h>

#include <chrono>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

using Matrix = std::vector<double>;

#define CUDA_CHECK(call) do { \
    cudaError_t err = (call); \
    if (err != cudaSuccess) { \
        std::cerr << "CUDA error: " << cudaGetErrorString(err) \
                  << " at " << __FILE__ << ":" << __LINE__ << '\n'; \
        return 1; \
    } \
} while (0)

bool readMatrix(const std::string& path, Matrix& matrix, int& n) {
    std::ifstream in(path);
    if (!in || !(in >> n) || n <= 0) return false;

    matrix.resize(static_cast<size_t>(n) * n);
    for (double& value : matrix) {
        if (!(in >> value)) return false;
    }
    return true;
}

bool writeMatrix(const std::string& path, const Matrix& matrix, int n) {
    std::ofstream out(path);
    if (!out) return false;

    out << n << '\n' << std::setprecision(17);
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            if (j) out << ' ';
            out << matrix[static_cast<size_t>(i) * n + j];
        }
        out << '\n';
    }
    return static_cast<bool>(out);
}

__global__ void multiplyMatrices(const double* A, const double* B,
                                 double* C, int n) {
    const int col = blockIdx.x * blockDim.x + threadIdx.x;
    const int row = blockIdx.y * blockDim.y + threadIdx.y;

    if (row < n && col < n) {
        double sum = 0.0;
        for (int k = 0; k < n; ++k) {
            sum += A[static_cast<size_t>(row) * n + k] *
                   B[static_cast<size_t>(k) * n + col];
        }
        C[static_cast<size_t>(row) * n + col] = sum;
    }
}

int main(int argc, char** argv) {
    if (argc != 1 && argc != 5 && argc != 7) {
        std::cerr << "Usage: matrix_cuda [A B C info [blockX blockY]]\n";
        return 1;
    }

    const bool custom = argc >= 5;
    const std::string pathA = custom ? argv[1] : "input/Matrix(A).txt";
    const std::string pathB = custom ? argv[2] : "input/Matrix(B).txt";
    const std::string pathC = custom ? argv[3] : "output/RESULT.txt";
    const std::string pathInfo = custom ? argv[4] : "output/final.txt";

    int blockX = argc == 7 ? std::stoi(argv[5]) : 16;
    int blockY = argc == 7 ? std::stoi(argv[6]) : 16;
    if (blockX <= 0 || blockY <= 0 || blockX * blockY > 1024) {
        std::cerr << "Invalid block dimensions. Use positive values and blockX*blockY <= 1024.\n";
        return 1;
    }

    Matrix a, b;
    int n = 0, nb = 0;
    if (!readMatrix(pathA, a, n) || !readMatrix(pathB, b, nb) || n != nb) {
        std::cerr << "Input error: matrices must be square and have equal dimensions.\n";
        return 1;
    }

    const size_t bytes = static_cast<size_t>(n) * n * sizeof(double);
    Matrix c(static_cast<size_t>(n) * n);

    double *dA = nullptr, *dB = nullptr, *dC = nullptr;
    CUDA_CHECK(cudaMalloc(&dA, bytes));
    CUDA_CHECK(cudaMalloc(&dB, bytes));
    CUDA_CHECK(cudaMalloc(&dC, bytes));

    const auto totalStart = std::chrono::steady_clock::now();

    CUDA_CHECK(cudaMemcpy(dA, a.data(), bytes, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(dB, b.data(), bytes, cudaMemcpyHostToDevice));

    dim3 block(static_cast<unsigned int>(blockX),
               static_cast<unsigned int>(blockY));
    dim3 grid(static_cast<unsigned int>((n + blockX - 1) / blockX),
              static_cast<unsigned int>((n + blockY - 1) / blockY));

    multiplyMatrices<<<grid, block>>>(dA, dB, dC, n);
    CUDA_CHECK(cudaGetLastError());
    CUDA_CHECK(cudaDeviceSynchronize());

    cudaEvent_t start, stop;
    CUDA_CHECK(cudaEventCreate(&start));
    CUDA_CHECK(cudaEventCreate(&stop));
    CUDA_CHECK(cudaEventRecord(start));
    multiplyMatrices<<<grid, block>>>(dA, dB, dC, n);
    CUDA_CHECK(cudaGetLastError());
    CUDA_CHECK(cudaEventRecord(stop));
    CUDA_CHECK(cudaEventSynchronize(stop));

    float kernelMs = 0.0f;
    CUDA_CHECK(cudaEventElapsedTime(&kernelMs, start, stop));
    CUDA_CHECK(cudaMemcpy(c.data(), dC, bytes, cudaMemcpyDeviceToHost));

    const auto totalStop = std::chrono::steady_clock::now();
    const double totalMs =
        std::chrono::duration<double, std::milli>(totalStop - totalStart).count();

    if (!writeMatrix(pathC, c, n)) {
        std::cerr << "Cannot write result file: " << pathC << '\n';
        return 1;
    }

    const long long operations = 2LL * n * n * n;
    const double gflops = kernelMs > 0.0f
        ? static_cast<double>(operations) / (kernelMs / 1000.0) / 1e9
        : 0.0;

    cudaDeviceProp prop{};
    int device = 0;
    CUDA_CHECK(cudaGetDevice(&device));
    CUDA_CHECK(cudaGetDeviceProperties(&prop, device));

    std::ofstream info(pathInfo);
    if (!info) {
        std::cerr << "Cannot write info file: " << pathInfo << '\n';
        return 1;
    }

    info << "ЛАБОРАТОРНАЯ РАБОТА: 4 (CUDA)\n\n"
         << "ВХОДНЫЕ ДАННЫЕ:\n"
         << "Размер матрицы: " << n << 'x' << n << "\n"
         << "Матрица A: " << pathA << "\n"
         << "Матрица B: " << pathB << "\n\n"
         << "ВЫЧИСЛИТЕЛЬНОЕ УСТРОЙСТВО:\n"
         << "GPU: " << prop.name << "\n"
         << "Compute capability: " << prop.major << '.' << prop.minor << "\n\n"
         << "КОНФИГУРАЦИЯ CUDA:\n"
         << "Block: " << blockX << 'x' << blockY << "\n"
         << "Grid: " << grid.x << 'x' << grid.y << "\n"
         << "Потоков в блоке: " << blockX * blockY << "\n\n"
         << "РЕЗУЛЬТАТЫ:\n"
         << "Результат в: " << pathC << "\n"
         << std::fixed << std::setprecision(6)
         << "Время CUDA kernel: " << kernelMs << " ms\n"
         << "Полное время (копирование + kernel): " << totalMs << " ms\n"
         << "Объем задачи (2*N^3 операций): " << operations << "\n"
         << "Производительность kernel: " << std::setprecision(3)
         << gflops << " GFLOPS\n\n"
         << "ВЕРИФИКАЦИЯ:\n"
         << "Выполняется отдельно командой: python verify.py "
         << pathA << ' ' << pathB << ' ' << pathC << "\n";

    CUDA_CHECK(cudaEventDestroy(start));
    CUDA_CHECK(cudaEventDestroy(stop));
    CUDA_CHECK(cudaFree(dA));
    CUDA_CHECK(cudaFree(dB));
    CUDA_CHECK(cudaFree(dC));

    std::cout << "N=" << n
              << ", block=" << blockX << 'x' << blockY
              << ", kernel_ms=" << std::fixed << std::setprecision(6)
              << kernelMs << ", operations=" << operations << '\n';
    return 0;
}
