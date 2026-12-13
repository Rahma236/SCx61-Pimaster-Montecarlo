# Failure and Straggler Experiment Log

## Experiment: Dynamic MPI with a Straggler

### 1. Objective
Test how the dynamic Master–Worker implementation handles workers with different processing speeds.

### 2. Symptom
Worker 1 was intentionally slowed down using an artificial delay of 0.1 seconds per chunk. Worker 2 processed tasks faster.

### 3. Hypothesis
Dynamic task scheduling should allow the faster worker to receive more chunks instead of waiting for the slower worker.

### 4. Test Configuration
- Total samples: 10,000,000
- MPI processes: 3
- Master: Rank 0
- Workers: 2
- Chunk size: 500,000
- Artificial delay: 0.1 seconds per chunk on Worker 1
- Communication: `MPI.ANY_SOURCE`

### 5. Observed Results
- Worker 1 (Slow): 3 chunks
- Worker 2 (Fast): 17 chunks
- Estimated Pi: 3.14181560
- Actual Pi: 3.14159265
- Absolute error: 2.22946410e-04
- Execution time: 0.3816 seconds

### 6. Root Cause / Explanation
This was an intentional performance experiment, not an unexpected software failure. The artificial delay created a straggler to test whether dynamic scheduling could adapt to different worker speeds.

### 7. Fix / Design
The Master uses `MPI.ANY_SOURCE` to receive results from whichever worker finishes first. It then assigns the next available chunk to that worker.

### 8. Verification
The experiment completed successfully.

**Status: PASS**

The faster worker processed more chunks than the slower worker, demonstrating dynamic load distribution.

### 9. AI Usage
AI assistance was used to help explain the experiment and organize its documentation. The experiment configuration and results were obtained from the project run.