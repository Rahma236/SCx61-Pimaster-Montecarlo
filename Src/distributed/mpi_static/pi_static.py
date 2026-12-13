
import time
import numpy as np
from mpi4py import MPI


def estimate_pi_static(num_samples, seed=42, slow_rank=2, delay=3):
    comm = MPI.COMM_WORLD

    rank = comm.Get_rank()
    size = comm.Get_size()

    samples_per_process = num_samples // size
    remainder = num_samples % size

    local_samples = samples_per_process

    if rank < remainder:
        local_samples += 1

    rng = np.random.default_rng(seed + rank)

    if rank == slow_rank:
        time.sleep(delay)

    x = rng.random(local_samples)
    y = rng.random(local_samples)

    local_inside = np.sum((x * x + y * y) <= 1.0)

    print(
        f"Rank {rank} on {MPI.Get_processor_name()} "
        f"processed {local_samples:,} samples",
        flush=True
    )

    total_inside = comm.reduce(local_inside, op=MPI.SUM, root=0)
    total_samples = comm.reduce(local_samples, op=MPI.SUM, root=0)

    if rank == 0:
        pi_estimate = 4.0 * total_inside / total_samples
        return pi_estimate

    return None


if __name__ == "__main__":
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()

    num_samples = 10_000_000

    comm.Barrier()
    start_time = time.perf_counter()

    pi_estimate = estimate_pi_static(num_samples)

    comm.Barrier()
    elapsed_seconds = time.perf_counter() - start_time

    if rank == 0:
        actual_pi = np.pi
        absolute_error = abs(pi_estimate - actual_pi)

        print("\nStatic MPI Results")
        print("------------------")
        print("Samples:", f"{num_samples:,}")
        print("Estimated Pi:", f"{pi_estimate:.8f}")
        print("Actual Pi:", f"{actual_pi:.8f}")
        print("Absolute Error:", f"{absolute_error:.8e}")
        print("Elapsed Time:", f"{elapsed_seconds:.4f} seconds")
        print("Slow Rank:", 2)
        print("Artificial Delay:", "3 seconds")
