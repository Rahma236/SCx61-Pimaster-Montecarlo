#!/bin/bash
set -e

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"

NODE="pimaster-node0"
OUTPUT="data/results_bash.csv"
SAMPLES=10000000
CHUNK_SIZE=500000

mkdir -p data

if ! docker ps --format '{{.Names}}' | grep -qx "$NODE"; then
    echo "Error: $NODE is not running."
    exit 1
fi

echo "Mode,Workers,Run,Samples,ChunkSize,EstimatedPi,AbsoluteError,ElapsedSeconds,MedianSeconds,Speedup,Efficiency" > "$OUTPUT"

extract_value() {
    echo "$1" | grep "$2" | awk '{print $3}'
}

run_serial() {
    local mode=$1
    local script=$2
    local run=$3
    local chunk=0

    if [ "$mode" = "SerialChunked" ]; then
        chunk=$CHUNK_SIZE
    fi

    local result
    result=$(docker exec "$NODE" python3 "$script")

    local pi error elapsed
    pi=$(extract_value "$result" "Estimated Pi:")
    error=$(extract_value "$result" "Absolute Error:")
    elapsed=$(extract_value "$result" "Elapsed Time:")

    echo "$mode,1,$run,$SAMPLES,$chunk,$pi,$error,$elapsed,,," >> "$OUTPUT"
    echo "$mode run $run: $elapsed seconds"
}

run_dynamic() {
    local workers=$1
    local run=$2
    local hosts

    case "$workers" in
        1) hosts="node0:1,node1:1" ;;
        2) hosts="node0:1,node1:1,node2:1" ;;
        4) hosts="node0:1,node1:2,node2:2" ;;
        6) hosts="node0:3,node1:2,node2:2" ;;
        *) echo "Unsupported worker count"; exit 1 ;;
    esac

    local result
    result=$(docker exec "$NODE" mpirun \
        --allow-run-as-root \
        --host "$hosts" \
        -x PYTHONPATH=/app \
        -np "$((workers + 1))" \
        python3 /app/src/distributed/mpi_dynamic/pi_dynamic.py)

    local pi error elapsed
    pi=$(extract_value "$result" "Estimated Pi:")
    error=$(extract_value "$result" "Absolute Error:")
    elapsed=$(extract_value "$result" "Elapsed Time:")

    echo "Dynamic,$workers,$run,$SAMPLES,$CHUNK_SIZE,$pi,$error,$elapsed,,," >> "$OUTPUT"
    echo "Dynamic $workers workers run $run: $elapsed seconds"
}

echo "Starting Pi Masters benchmarks..."

for run in 1 2 3; do
    run_serial "Serial" "/app/src/serial/pi_serial.py" "$run"
done

for run in 1 2 3; do
    run_serial "SerialChunked" "/app/src/serial/pi_serial_chunked.py" "$run"
done

for workers in 1 2 4 6; do
    for run in 1 2 3; do
        run_dynamic "$workers" "$run"
    done
done

echo "Raw results saved to $OUTPUT"