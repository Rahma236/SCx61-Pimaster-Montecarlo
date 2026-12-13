import csv
import statistics
import matplotlib.pyplot as plt


INPUT_FILE = "data/results_bash.csv"
OUTPUT_FILE = "docs/speedup.png"

times = {}

with open(INPUT_FILE, newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        mode = row["Mode"]
        workers = int(row["Workers"])
        elapsed = float(row["ElapsedSeconds"])

        key = (mode, workers)
        times.setdefault(key, []).append(elapsed)

baseline = statistics.median(times[("SerialChunked", 1)])

worker_counts = [1, 2, 4, 6]
speedups = []

print("Benchmark Summary")
print("-----------------")
print(f"Serial Chunked baseline: {baseline:.4f} seconds\n")

for workers in worker_counts:
    runs = times[("Dynamic", workers)]
    median_time = statistics.median(runs)
    speedup = baseline / median_time
    efficiency = speedup / workers

    speedups.append(speedup)

    print(
        f"{workers} workers | "
        f"Median: {median_time:.4f}s | "
        f"Speedup: {speedup:.2f}x | "
        f"Efficiency: {efficiency:.2%}"
    )

plt.figure(figsize=(8, 5))
plt.plot(worker_counts, speedups, marker="o")
plt.xticks(worker_counts)
plt.xlabel("Number of Workers")
plt.ylabel("Speedup")
plt.title("Dynamic MPI Speedup (Serial Chunked Baseline)")
plt.grid(True)

plt.savefig(OUTPUT_FILE, dpi=300, bbox_inches="tight")
plt.close()

print(f"\nChart saved to {OUTPUT_FILE}")