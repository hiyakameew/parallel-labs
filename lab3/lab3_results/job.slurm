#!/bin/bash
#SBATCH --job-name=lab3
#SBATCH --partition=batch
#SBATCH --nodes=1
#SBATCH --ntasks=8
#SBATCH --cpus-per-task=1
#SBATCH --hint=nomultithread
#SBATCH --mem=4G
#SBATCH --time=00:30:00
#SBATCH --output=lab3-%j.out
#SBATCH --error=lab3-%j.err
set -e

cd "$SLURM_SUBMIT_DIR"

module load intel/mpi4

for n in 200 400 800 1200 1600 2000
do
    for p in 1 2 4 8
    do
        echo "Matrix: ${n}x${n}, processes: ${p}"

        mpirun -r ssh -np "$p" ./matrix_mpi \
            "A${n}.txt" \
            "B${n}.txt" \
            "C${n}_p${p}.txt" \
            "info_N${n}_P${p}.txt"
    done
done

echo "All experiments completed."