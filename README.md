# Cache locality in matrix multiplication

Academic project, EPITA, May–June 2026, with Zineb Ammari.

Same algorithm, same number of operations, six ways of ordering three nested loops: on the machine used, the slowest order took up to 149 times longer than the fastest. This repository holds the C benchmark, the scripts, the raw measurements and the analysis.

**[Open the results page](https://cache-locality-benchmark.onrender.com)**: the six orders by matrix size against the cache levels, a step-by-step picture of reading a row against reading a column, and every order at one size.

![The results page: throughput of the six loop orders by matrix size, shaded by the cache level that holds the matrices](docs/site.png)

## In 30 seconds

- A naive matrix multiplication `C += A × B` is three nested loops over `i`, `j`, `k`. All six orders compute exactly the same result.
- In C, a matrix is stored row by row. Loop orders that walk memory row by row reuse each cache line the processor loads; orders that jump down columns waste most of it.
- Measured result: the row-friendly order `ikj` peaked at 9.57 GFLOP/s; the column-walking orders `jki` / `kji` fell to about 0.06 GFLOP/s once the matrices no longer fit in cache.

## The question

How much does the memory hierarchy (L1, L2 and L3 caches, then DRAM) change the speed of matrix multiplication, depending only on the order of the loops? The project compares the six permutations of `i`, `j`, `k` in

```c
C[i][j] += A[i][k] * B[k][j];
```

grouped by which index is innermost:

| Innermost loop | Variants | Access pattern in the inner loop |
|---|---|---|
| `j` | `ikj`, `kij` | `C` and `B` read along a row (stride 1) |
| `k` | `ijk`, `jik` | `A` along a row, `B` down a column (stride N) |
| `i` | `jki`, `kji` | `C` and `A` down a column (stride N) |

The starting hypothesis was that `ikj` and `kij` would be the fastest, with the gap growing once the matrices outgrow the first cache levels. Blocking (tiling) is discussed in the original report as a next step but was not implemented or measured.

## Method

All of this comes from the project's code and report; none of it was re-measured for this repository.

- **Machine (as stated in the report):** AMD Ryzen 7 4800H, 8 cores / 16 threads; L1d 32 KB per core, L2 512 KB per core, L3 8 MB shared (two 4 MB core complexes); 16 GB DDR4; GNU/Linux. The CSV itself does not record the machine.
- **Compiler:** `gcc -O3 -march=native -Wall -Wextra` (see `bench/Makefile`).
- **Code:** `bench/main.c`, one function per loop order, square matrices of random doubles, single-threaded.
- **Sizes:** N = 16, 32, 64, 128, 256, 512, 1024.
- **Work per run:** each process repeats the multiplication `2^30 / N^3 + 1` times (262,145 times at N = 16, 2 times at N = 1024) and reports the total time; the scripts divide by that count to get the time per multiplication.
- **Repetitions:** `scripts/run_benchmarks.py` launches a pilot run and chooses the number of repetitions from its duration. In the recorded data that gave 2 to 5 runs per (size, order), 141 runs in total, and only 2 runs for most orders at N ≥ 256.
- **Statistics (`scripts/analyze.py`):** arithmetic mean and standard deviation for times, harmonic mean for throughput (GFLOP/s = 2·N³ / time), and Welch t-tests between every pair of orders at N = 1024.

## Results

Execution time per multiplication (log-log):

![Execution time vs N](docs/plot_time.png)

Throughput (GFLOP/s):

![Throughput vs N](docs/plot_throughput.png)

Key numbers, computed from `data/benchmark_results.csv`:

| | Value |
|---|---|
| Peak throughput, `ikj` at N = 128 | 9.57 GFLOP/s |
| Slowest / fastest order at N = 512 (`kji` vs `ikj`) | 4,679 ms vs 31.4 ms, about 149× |
| Slowest / fastest order at N = 1024 (`kji` vs `ikj`) | 35,844 ms vs 548 ms, about 65× |
| `ikj` from N = 512 to N = 1024 | 8.56 → 3.92 GFLOP/s |
| `jki` vs `kji` at N = 1024, Welch t-test | p ≈ 0.66 (no detectable difference) |

At N = 16 the spread between all six orders is only about 2×; it grows with N (3.9× at 64, 23× at 256).

## What it shows

- **Loop order matters far more than the arithmetic count suggests.** Same operations, up to two orders of magnitude apart in time.
- **The three groups separate as predicted.** `ikj` and `kij` (stride-1 inner loop) stay above 6 GFLOP/s from N = 32 to N = 512. `ijk` and `jik` drop from about 3–4 to about 0.24 GFLOP/s. `jki` and `kji` end around 0.06 GFLOP/s.
- **The size thresholds line up with the cache sizes.** The three matrices take 3·N²·8 bytes: 393 KB at N = 128 (within L2), 1.5 MB and 6 MB at N = 256 and 512 (within the 8 MB L3), 24 MB at N = 1024 (beyond L3). The sharp drop of `ikj` and `kij` between 512 and 1024 is consistent with the working set spilling out of L3 into DRAM.

## Limits

- **Few repetitions.** Most configurations at N ≥ 256 have only 2 runs, so the standard deviations and the t-tests at N = 1024 (2 or 3 samples per order) are weak evidence. The size of the gaps carries the conclusion more than the p-values do.
- **Cache behaviour is inferred, not measured.** No hardware counters (e.g. `perf`) were used; the link to L1/L2/L3 comes from timings and working-set sizes.
- **One machine, one compiler, one thread.** The machine is only known from the report.
- **Not all observations are explained.** `ikj` and `kij` share the same inner loop, yet `ikj` is faster at every size and twice as fast at N = 1024 (3.92 vs 1.97 GFLOP/s). The ordering among the slow variants is also mixed at small N (`kji` beats `ijk` at N = 32).
- **Naive code only.** This compares naive loops with each other, not with blocked code or an optimised BLAS library.

## How to run

Requirements: a C compiler with `make`, and Python 3 with the packages in `requirements.txt`.

```bash
pip install -r requirements.txt

# Build and run the benchmark directly (N, then optional comma-separated orders)
make -C bench
./bench/mmul_bench 64
./bench/mmul_bench 256 ikj,jki
```

Each enabled order prints one line `order:total_time_µs:iterations` on stdout. The last element of the result matrix is printed on stderr so the compiler cannot remove the computation.

```bash
# Rebuild the data of the web page from the original measurements, then serve it
python3 scripts/build_site_data.py
python3 -m http.server --directory site

# Re-plot the original measurements (writes docs/plot_time.png and docs/plot_throughput.png,
# prints the aggregated tables and the t-tests)
python3 scripts/analyze.py

# Run a new benchmark (writes results/benchmark_results.csv, never data/)
python3 scripts/run_benchmarks.py --sizes 16 32 64
python3 scripts/analyze.py --input results/benchmark_results.csv --outdir results
```

The full run (`run_benchmarks.py` with no `--sizes`) goes up to N = 1024, where the column-walking orders take tens of seconds per multiplication.

## Repository layout

```
bench/main.c              six loop orders + timing harness
bench/Makefile
scripts/run_benchmarks.py runs the binary over sizes and orders, writes a CSV
scripts/analyze.py        aggregates, t-tests, plots
scripts/build_site_data.py  aggregates the measurements for the web page (site/data.json)
site/                     the static results page (design rules in DESIGN.md)
data/benchmark_results.csv  original measurements (141 runs)
docs/                     plots of the original measurements, screenshot of the page
```

## Authors

Swann Charlery-Fontes and Zineb Ammari.
