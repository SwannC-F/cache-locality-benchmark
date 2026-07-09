import argparse
import os
import subprocess
import csv
import time

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BENCH_DIR = os.path.join(REPO_ROOT, "bench")
BINARY = os.path.join(BENCH_DIR, "mmul_bench")


def parse_args():
    parser = argparse.ArgumentParser(description="Run the loop-order matrix multiplication benchmark.")
    parser.add_argument(
        "--sizes", type=int, nargs="+", default=[16, 32, 64, 128, 256, 512, 1024],
        help="Matrix dimensions N to benchmark (default: 16 32 64 128 256 512 1024)",
    )
    parser.add_argument(
        "--output", default=os.path.join(REPO_ROOT, "results", "benchmark_results.csv"),
        help="CSV file to write (default: results/benchmark_results.csv; "
             "the original measurements in data/ are never overwritten by default)",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    print("Compiling mmul_bench...")
    # Compile the binary using make
    subprocess.run(["make", "-C", BENCH_DIR], check=True)
    
    # Define parameters
    sizes = args.sizes
    algorithms = ["ijk", "jik", "kij", "ikj", "jki", "kji"]
    
    # Output file
    output_file = args.output
    os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
    
    # Prepare CSV
    fieldnames = ["size", "algo", "run", "time_us", "nb_iter"]
    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        # Execute benchmarks
        for size in sizes:
            for algo in algorithms:
                # Do a quick pilot run to measure execution time and decide repetitions
                try:
                    start_pilot = time.time()
                    res = subprocess.run(
                        [BINARY, str(size), algo],
                        capture_output=True,
                        text=True,
                        check=True
                    )
                    end_pilot = time.time()
                    pilot_duration = end_pilot - start_pilot
                    
                    # Parse pilot output
                    stdout = res.stdout.strip()
                    parts = stdout.split(":")
                    if len(parts) >= 3:
                        algo_name = parts[0]
                        time_part = parts[1].replace("μs", "").replace("us", "")
                        time_us = float(time_part)
                        nb_iter = int(parts[2])
                        
                        # Decide repetitions based on pilot duration
                        if pilot_duration < 0.1:
                            repetitions = 10
                        elif pilot_duration < 0.5:
                            repetitions = 5
                        elif pilot_duration < 2.0:
                            repetitions = 3
                        else:
                            repetitions = 2
                        
                        print(f"Benchmarking N={size}, Algo={algo}: pilot took {pilot_duration:.3f}s -> running {repetitions} repetitions...")
                        
                        # Write pilot run as run 1
                        writer.writerow({
                            "size": size,
                            "algo": algo_name,
                            "run": 1,
                            "time_us": time_us,
                            "nb_iter": nb_iter
                        })
                        f.flush()
                        
                        # Run remaining repetitions
                        for run in range(2, repetitions + 1):
                            res = subprocess.run(
                                [BINARY, str(size), algo],
                                capture_output=True,
                                text=True,
                                check=True
                            )
                            stdout = res.stdout.strip()
                            parts = stdout.split(":")
                            if len(parts) >= 3:
                                time_part = parts[1].replace("μs", "").replace("us", "")
                                time_us = float(time_part)
                                nb_iter = int(parts[2])
                                
                                writer.writerow({
                                    "size": size,
                                    "algo": algo_name,
                                    "run": run,
                                    "time_us": time_us,
                                    "nb_iter": nb_iter
                                })
                                f.flush()
                    else:
                        print(f"Warning: unexpected pilot output format: {stdout}")
                except subprocess.CalledProcessError as e:
                    print(f"Error running benchmark for N={size}, Algo={algo}: {e}")
                    print(f"Stderr: {e.stderr}")

    print(f"Benchmarks completed. Results saved to {output_file}")

if __name__ == "__main__":
    main()
