
import time
import numpy as np
from mpi4py import MPI


def estimate_pi_dynamic(
    num_samples,
    chunk_size=500_000,
    seed=42,
    slow_rank=2,
    delay_per_batch=0.45
):
    comm = MPI.COMM_WORLD

    rank = comm.Get_rank()
    size = comm.Get_size()

    if size < 2:
        raise ValueError("Dynamic MPI requires at least 2 processes")

    processor_names = comm.gather(
        MPI.Get_processor_name(),
        root=0
    )

    if rank == 0:
        next_chunk = 0
        total_inside = 0
        total_samples = 0
        active_workers = 0

        batch_counts = {
            worker: 0 for worker in range(1, size)
        }

        for worker in range(1, size):
            if next_chunk < num_samples:
                current_size = min(
                    chunk_size,
                    num_samples - next_chunk
                )

                comm.send(
                    (next_chunk, current_size),
                    dest=worker,
                    tag=1
                )

                next_chunk += current_size
                active_workers += 1
            else:
                comm.send(None, dest=worker, tag=0)

        while active_workers > 0:
            status = MPI.Status()

            result = comm.recv(
                source=MPI.ANY_SOURCE,
                tag=2,
                status=status
            )

            worker = status.Get_source()

            local_inside, local_samples = result

            total_inside += local_inside
            total_samples += local_samples
            batch_counts[worker] += 1

            if next_chunk < num_samples:
                current_size = min(
                    chunk_size,
                    num_samples - next_chunk
                )

                comm.send(
                    (next_chunk, current_size),
                    dest=worker,
                    tag=1
                )

                next_chunk += current_size
            else:
                comm.send(None, dest=worker, tag=0)
                active_workers -= 1

        pi_estimate = 4.0 * total_inside / total_samples

        print("\nBatches per Worker")
        print("------------------")

        for worker in range(1, size):
            print(
                f"Rank {worker} on {processor_names[worker]}: "
                f"{batch_counts[worker]} batches"
            )

        return pi_estimate

    else:
        rng = np.random.default_rng(seed + rank)

        while True:
            task = comm.recv(source=0, tag=MPI.ANY_TAG)

            if task is None:
                break

            start_index, local_samples = task

            if rank == slow_rank:
                time.sleep(delay_per_batch)

            x = rng.random(local_samples)
            y = rng.random(local_samples)

            local_inside = int(
                np.sum((x * x + y * y) <= 1.0)
            )

            comm.send(
                (local_inside, local_samples),
                dest=0,
                tag=2
            )

        return None


if __name__ == "__main__":
    comm = MPI.COMM_WORLD
    rank = comm.Get_rank()

    num_samples = 10_000_000
    chunk_size = 500_000

    comm.Barrier()
    start_time = time.perf_counter()

    pi_estimate = estimate_pi_dynamic(
        num_samples,
        chunk_size
    )

    elapsed_seconds = time.perf_counter() - start_time

    if rank == 0:
        actual_pi = np.pi
        absolute_error = abs(pi_estimate - actual_pi)

        print("\nDynamic MPI Results")
        print("-------------------")
        print("Samples:", f"{num_samples:,}")
        print("Chunk Size:", f"{chunk_size:,}")
        print("Estimated Pi:", f"{pi_estimate:.8f}")
        print("Actual Pi:", f"{actual_pi:.8f}")
        print("Absolute Error:", f"{absolute_error:.8e}")
        print("Elapsed Time:", f"{elapsed_seconds:.4f} seconds")
        print("Slow Rank:", 2)
        print("Artificial Delay per Batch:", "0.45 seconds")
