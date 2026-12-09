# Pi Masters — Distributed Monte Carlo Estimation of π

**A distributed Monte Carlo application that estimates π using Serial and MPI execution across a Docker-based cluster, with dynamic Master–Worker load balancing.**

## 1. Team

**Course:** SCx61 Distributed Computing  
**University:** Faculty of Computers and Artificial Intelligence, Benha University  
**Semester:** Fall 2026

| Team Member | GitHub Handle | Team Role | Owned Parts / Files | Contribution % |
|---|---|---|---|---:|
| Rahma Mosaad Ibrahim (Team Leader) | [@Rahma236](https://github.com/Rahma236) | Project Coordinator & Team Leader | Project coordination, Final review, LinkedIn post & README | 18% |
| Rodina Abd El-Ghaffar Mohamed Soliman | [@Rodina878](https://github.com/Rodina878) | Docker & Infrastructure Developer | Docker cluster setup (`Dockerfile`, `docker-compose.yml`) | 17% |
| Omnia Ali Mohamed Mahmoud Shaqran | [@oaly967-hue](https://github.com/oaly967-hue) | Repository Setup & Serial Developer | Repo setup, Serial baseline (`src/serial/`) | 17% |
| Omnia Magdy Taha Mohamed | [@omnia-magdy](https://github.com/omnia-magdy) | Static MPI Developer | Static MPI implementation (`src/distributed/`) | 16% |
| Heba Mahmoud Ahmed Mohamed | [@heba-6](https://github.com/heba-6) | Dynamic Master–Worker Developer | Dynamic Master-Worker extension (`MPI.ANY_SOURCE`) | 16% |
| Rawda Ahmed Mohamed Saber | [@Rawda-Ahmed2](https://github.com/Rawda-Ahmed2) | Testing & Benchmarking Engineer | Correctness tests, Benchmarking, Failure log & Slides (`tests/`, `benchmarks/`, `docs/`) | 16% |
| **Total** | | | | **100%** |

## 2. Demo

**Demo video:** [Watch the Pi Masters Demo](https://drive.google.com/file/d/1eKtAgbusOl97OpcTK7N1a9GBodbPaE1W/view?usp=sharing)

**Running screenshot:**

![Dynamic MPI execution](docs/dynamic-mpi.png)

## 3. The Problem

Estimating π with the Monte Carlo method requires generating and evaluating a large number of random points.

Running the entire workload on one process can become time-consuming as the number of samples increases.

This project explores distributing the workload across multiple MPI processes running in a Docker-based cluster.

It also investigates dynamic task assignment to reduce worker idle time when processes finish at different speeds.

## 4. Architecture

![Pi Masters Architecture](docs/architecture.png)

The application runs in a Docker cluster containing three nodes: `node0`, `node1`, and `node2`.

MPI processes communicate to distribute work and collect partial results.

In the dynamic implementation, rank 0 acts as the Master and assigns sample batches to Worker processes.

Workers generate random points, evaluate whether each point falls inside the quarter circle, and return their counts.

The Master receives results from available workers using `MPI.ANY_SOURCE`, assigns more work, and calculates the final π estimate.

## 5. Quick Start

**Requirements:**
- Git
- Docker Desktop with Docker Compose
- WSL on Windows (or a compatible Linux environment)

### Clone the repository

```bash
git clone https://github.com/Rahma236/SCx61-Pimaster-Montecarlo.git
cd SCx61-Pimaster-Montecarlo
```

### Build and start the cluster

```bash
docker compose up -d --build
```

### Run the dynamic MPI implementation

```bash
make run
```

### Run the benchmarks

```bash
make bench
```

### Stop and remove the containers and network

```bash
docker compose down
```

## 6. Results

### 6.1 General Benchmark Results

The benchmark experiment used 10,000,000 samples, a chunk size of 500,000 for chunked execution, and three runs per configuration. The table reports median execution times.

| Configuration | Median Time (seconds) |
|---|---:|
| Serial | 0.1969 |
| Serial Chunked | 0.2710 |
| Dynamic MPI — 1 worker | 0.2504 |
| Dynamic MPI — 2 workers | 0.1779 |
| Dynamic MPI — 4 workers | 0.1101 |
| Dynamic MPI — 6 workers | 0.1084 |

![Speedup Chart](docs/speedup.png)

**Speedup relative to the Serial Chunked baseline:**

| Workers | Speedup |
|---:|---:|
| 1 | 1.08x |
| 2 | 1.52x |
| 4 | 2.46x |
| 6 | 2.50x |

**Analysis:**

Performance improved as the number of workers increased from 1 to 4. Increasing the number of workers from 4 to 6 produced only a small additional improvement.

This suggests that communication and scheduling overhead, as well as available computing resources, can limit further scaling.

The measurements are from one benchmark session on the project environment. Results may vary depending on system load and execution conditions.

### 6.2 Straggler Experiment: Static vs Dynamic Load Balancing

This experiment demonstrates how a slow worker affects distributed execution.

The experiment used:
- 10,000,000 samples.
- Three MPI processes distributed across `node0`, `node1`, and `node2`.
- `node2` (Rank 2) was intentionally slowed down.
- Dynamic batch size: 500,000 samples.
- Three runs for each approach.
- Median execution time used for comparison.

The artificial delay was proportional to the assigned workload:
- Static MPI: Rank 2 received approximately one-third of the samples and had a 3-second delay.
- Dynamic MPI: Rank 2 had a 0.45-second delay per batch.

**Execution Time Comparison**

| Approach | Run 1 | Run 2 | Run 3 | Median |
|---|---:|---:|---:|---:|
| Static MPI | 3.1886 | 3.1499 | 3.1631 | **3.1631 s** |
| Dynamic MPI | 0.5122 | 0.5526 | 0.5057 | **0.5122 s** |

**Dynamic Speedup: 6.18x**

Dynamic execution reduced the measured execution time by approximately 83.81% compared with the static approach.

**Dynamic Batches Distribution**

| Worker | Node | Number of Batches |
|---|---|---:|
| Rank 1 | node1 | 19 |
| Rank 2 | node2 (slow worker) | 1 |
| **Total** | | **20** |

The Master assigned new batches to workers as they became available. The faster worker on `node1` processed 19 batches, while the intentionally slowed worker on `node2` processed only one batch.

This demonstrates the main advantage of dynamic load balancing: faster workers can continue processing tasks without waiting for a slow worker to finish a large fixed workload.

**Trade-off:**

Dynamic scheduling introduces additional communication overhead because the Master must send tasks to workers and receive their results.

The results demonstrate the behavior under this specific experimental setup; they are not a guarantee of the same speedup on every cluster.

## 7. Correctness

The distributed implementation estimates π using the Monte Carlo method:

\[
\pi \approx 4 \times \frac{\text{points inside the quarter circle}}{\text{total points}}
\]

The correctness tests run with three MPI processes and check that the estimated value is between 3 and 4, and within 0.02 of NumPy's π value.

The test suite completed successfully in the recorded run (`OK`).

Since Monte Carlo uses random sampling, the distributed estimate is expected to be close to π, not necessarily bit-for-bit identical to the serial estimate.

**Run the tests with:**

```bash
docker exec pimaster-node0 bash -c "cd /app && mpirun --allow-run-as-root -x PYTHONPATH=/app -np 3 python3 tests/test_correctness.py"
```

## 8. What Broke and How We Fixed It

During Docker image setup, the build failed because the requested Matplotlib version was unavailable from the package index.

We separated runtime dependencies from development dependencies and used an available Matplotlib version in `requirements-dev.txt`.

The Docker build then completed successfully.

Further details are documented in [docs/FAILURE_LOG.md](docs/FAILURE_LOG.md).

## 9. Limitations and Next Steps

- Monte Carlo estimates are probabilistic and can vary between runs.
- Communication and task scheduling introduce overhead, especially for small workloads.
- Performance measurements can vary with machine load and Docker resource availability.
- The straggler experiment uses artificial delays to simulate a slow worker.
- The benchmark results should be repeated under controlled conditions to verify the observed scaling.
- Future work includes testing larger sample sizes, tuning the chunk size, and evaluating additional worker configurations.

## 10. Tech Stack

| Technology | Version / Details |
|---|---|
| Operating system in Docker | Ubuntu 22.04 |
| Python | 3.10.12 |
| NumPy | 2.2.6 |
| mpi4py | 4.1.2 |
| Open MPI | 4.1.2 |
| Matplotlib | 3.10.9 |
| Docker | Docker Compose |
| Communication | MPI |
| Testing | Python unittest |

## 11. Acknowledgements

We would like to thank **Dr. Eman Mounir** for her guidance throughout the SCx61 Distributed Computing course.

We also thank **TA Norhan Saber** for her support and assistance during the project.

## 12. References

- [Dean & Barroso — The Tail at Scale (CACM 2013)](https://research.google/pubs/pub40801/)
- [mpi4py Tutorial — Point-to-Point Communication](https://mpi4py.readthedocs.io/en/4.1.1/tutorial.html)
- [Python Documentation](https://docs.python.org/3/)
- [NumPy Documentation](https://numpy.org/doc/)
- [Open MPI Documentation](https://docs.open-mpi.org/)
- [Docker Documentation](https://docs.docker.com/)
- [Matplotlib Documentation](https://matplotlib.org/stable/contents.html)