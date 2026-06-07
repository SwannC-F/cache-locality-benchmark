import os
import subprocess
import csv
import time

def main():
    print("Compiling mmul_bench...")
    # Compile the binary using make
    subprocess.run(["make"], check=True)
    
    # Define parameters
    sizes = [16, 32, 64, 128, 256, 512, 1024]
    algorithms = ["ijk", "jik", "kij", "ikj", "jki", "kji"]
    
    # Output file
    os.makedirs("data", exist_ok=True)
    output_file = "data/benchmark_results.csv"
    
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
                        ["./mmul_bench", str(size), algo],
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
                                ["./mmul_bench", str(size), algo],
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
