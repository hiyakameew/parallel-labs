#include <mpi.h>

#include <algorithm>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

using Matrix = std::vector<double>;

void fail(const std::string& message) {
    std::cerr << "Error: " << message << std::endl;
    MPI_Abort(MPI_COMM_WORLD, 1);
}

Matrix readMatrix(const std::string& path, int& n) {
    std::ifstream in(path);

    if (!(in >> n) || n <= 0) {
        fail("Cannot read matrix: " + path);
    }

    Matrix matrix(static_cast<size_t>(n) * n);

    for (double& value : matrix) {
        if (!(in >> value)) {
            fail("Invalid matrix data: " + path);
        }
    }

    return matrix;
}

void writeMatrix(const std::string& path, const Matrix& matrix, int n) {
    std::ofstream out(path);

    if (!out) {
        fail("Cannot create file: " + path);
    }

    out << n << '\n' << std::setprecision(17);

    for (size_t i = 0; i < matrix.size(); ++i) {
        out << matrix[i];

        if ((i + 1) % n == 0) {
            out << '\n';
        } else {
            out << ' ';
        }
    }

    if (!out) {
        fail("Cannot write file: " + path);
    }
}

void generateMatrices(int n, const std::string& pathA,
                      const std::string& pathB) {
    if (n <= 0) {
        fail("Invalid matrix size");
    }

    std::srand(42 + n);

    const std::string paths[2] = {pathA, pathB};

    for (int k = 0; k < 2; ++k) {
        Matrix matrix(static_cast<size_t>(n) * n);

        for (double& value : matrix) {
            value = 1 + std::rand() % 9;
        }

        writeMatrix(paths[k], matrix, n);
    }
}

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);

    int rank = 0;
    int size = 1;

    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    if (argc == 5 && std::string(argv[1]) == "gen") {
        if (rank == 0) {
            generateMatrices(std::atoi(argv[2]), argv[3], argv[4]);
        }

        MPI_Finalize();
        return 0;
    }

    if (argc != 1 && argc != 5 && argc != 6) {
        fail("Wrong arguments");
    }

    const std::string fileA =
        argc > 1 ? argv[1] : "Matrix(A).txt";

    const std::string fileB =
        argc > 1 ? argv[2] : "Matrix(B).txt";

    const std::string fileC =
        argc > 1 ? argv[3] : "RESULT.txt";

    const std::string fileInfo =
        argc > 1 ? argv[4] : "final.txt";

    Matrix A;
    Matrix B;
    int n = 0;

    if (rank == 0) {
        int nb = 0;

        A = readMatrix(fileA, n);
        B = readMatrix(fileB, nb);

        if (n != nb) {
            fail("Matrix sizes do not match");
        }
    }

    MPI_Bcast(&n, 1, MPI_INT, 0, MPI_COMM_WORLD);

    B.resize(static_cast<size_t>(n) * n);

    std::vector<int> counts(size);
    std::vector<int> offsets(size);

    int offset = 0;

    for (int p = 0; p < size; ++p) {
        const int rows = n / size + (p < n % size ? 1 : 0);

        counts[p] = rows * n;
        offsets[p] = offset;

        offset += counts[p];
    }

    const int localRows = counts[rank] / n;

    Matrix localA(counts[rank]);
    Matrix localC(counts[rank]);
    Matrix C;

    if (rank == 0) {
        C.resize(static_cast<size_t>(n) * n);
    }

    const int repeats = 3;
    std::vector<double> times;

    for (int r = 0; r < repeats; ++r) {
        MPI_Barrier(MPI_COMM_WORLD);

        const double start = MPI_Wtime();

        MPI_Scatterv(
            A.data(),
            counts.data(),
            offsets.data(),
            MPI_DOUBLE,
            localA.data(),
            counts[rank],
            MPI_DOUBLE,
            0,
            MPI_COMM_WORLD
        );

        MPI_Bcast(
            B.data(),
            n * n,
            MPI_DOUBLE,
            0,
            MPI_COMM_WORLD
        );

        std::fill(localC.begin(), localC.end(), 0.0);

        for (int i = 0; i < localRows; ++i) {
            for (int k = 0; k < n; ++k) {
                const double aik =
                    localA[static_cast<size_t>(i) * n + k];

                for (int j = 0; j < n; ++j) {
                    localC[static_cast<size_t>(i) * n + j] +=
                        aik * B[static_cast<size_t>(k) * n + j];
                }
            }
        }

        MPI_Gatherv(
            localC.data(),
            counts[rank],
            MPI_DOUBLE,
            C.data(),
            counts.data(),
            offsets.data(),
            MPI_DOUBLE,
            0,
            MPI_COMM_WORLD
        );

        double localTime = MPI_Wtime() - start;

        double maxTime = 0.0;

        MPI_Reduce(
            &localTime,
            &maxTime,
            1,
            MPI_DOUBLE,
            MPI_MAX,
            0,
            MPI_COMM_WORLD
        );

        if (rank == 0) {
            times.push_back(maxTime);
        }
    }

    if (rank == 0) {
        std::sort(times.begin(), times.end());

        const double time = times[repeats / 2];

        writeMatrix(fileC, C, n);

        std::ofstream info(fileInfo);

        if (!info) {
            fail("Cannot create info file");
        }

        info << "LABORATORY WORK: 3 (MPI)\n\n"
             << "Matrix size: " << n << 'x' << n << '\n'
             << "Matrix A: " << fileA << '\n'
             << "Matrix B: " << fileB << '\n'
             << "Result: " << fileC << "\n\n"
             << "Processes: " << size << '\n'
             << "Execution time: "
             << std::fixed << std::setprecision(6)
             << time * 1000 << " ms\n"
             << "Operations: " << 2LL * n * n * n << '\n';

        if (!info) {
            fail("Cannot write info file");
        }

        if (argc == 6) {
            std::ofstream csv(argv[5], std::ios::app);

            if (!csv) {
                fail("Cannot open CSV file");
            }

            csv << n << ','
                << size << ','
                << std::fixed << std::setprecision(6)
                << time << '\n';

            if (!csv) {
                fail("Cannot write CSV file");
            }
        }

        std::cout << "N=" << n
                  << " processes=" << size
                  << " time=" << time << " s"
                  << std::endl;
    }

    MPI_Finalize();

    return 0;
}