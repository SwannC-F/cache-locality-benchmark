import argparse
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import hmean, ttest_ind

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def parse_args():
    parser = argparse.ArgumentParser(description="Aggregate benchmark results and plot them.")
    parser.add_argument(
        "--input", default=os.path.join(REPO_ROOT, "data", "benchmark_results.csv"),
        help="CSV produced by run_benchmarks.py (default: data/benchmark_results.csv)",
    )
    parser.add_argument(
        "--outdir", default=os.path.join(REPO_ROOT, "docs"),
        help="Directory for the PNG plots (default: docs/)",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    csv_file = args.input
    if not os.path.exists(csv_file):
        print(f"Error: {csv_file} does not exist. Run scripts/run_benchmarks.py first or pass --input.")
        return

    # Load data
    df = pd.read_csv(csv_file)
    
    # Calculate metrics for each individual run
    # time_per_iter_us = time_us / nb_iter
    df["time_per_iter_us"] = df["time_us"] / df["nb_iter"]
    df["time_per_iter_ms"] = df["time_per_iter_us"] / 1000.0
    
    # Computational throughput (GFLOPs/s)
    # Number of operations = 2 * N^3
    # GFLOPs/s = (2 * N^3) / (time_per_iter_us * 1e3)
    df["gflops"] = (2.0 * (df["size"] ** 3)) / (df["time_per_iter_us"] * 1000.0)
    
    # Aggregate data
    # We use arithmetic mean for execution times, and harmonic mean for GFLOPs/s (throughput is a rate)
    grouped = df.groupby(["size", "algo"])
    
    agg_df = grouped.agg(
        mean_time_ms=("time_per_iter_ms", "mean"),
        std_time_ms=("time_per_iter_ms", "std"),
        mean_gflops=("gflops", lambda x: hmean(x))  # Harmonic mean for rates/GFLOPs
    ).reset_index()
    
    print("\n--- Aggregated Results Table (Mean Time in ms) ---")
    print(agg_df.pivot(index="size", columns="algo", values="mean_time_ms"))
    
    print("\n--- Aggregated Results Table (Harmonic Mean Throughput in GFLOPs/s) ---")
    print(agg_df.pivot(index="size", columns="algo", values="mean_gflops"))

    # Generate LaTeX table code
    generate_latex_tables(agg_df)
    
    # Run statistical significance tests (t-test) for N=1024
    run_t_tests(df, size=1024)

    # Plot results
    plot_results(agg_df, args.outdir)

def run_t_tests(df, size=1024):
    print(f"\n--- Statistical Significance (t-test) for N={size} ---")
    df_size = df[df["size"] == size]
    algos = ["ijk", "jik", "kij", "ikj", "jki", "kji"]
    
    # Compare all pairs and print if p < 0.05
    print(f"{'Comparison':<20} | {'t-statistic':<12} | {'p-value':<12} | {'Significant?'}")
    print("-" * 65)
    for i in range(len(algos)):
        for j in range(i + 1, len(algos)):
            a1, a2 = algos[i], algos[j]
            data1 = df_size[df_size["algo"] == a1]["time_per_iter_ms"]
            data2 = df_size[df_size["algo"] == a2]["time_per_iter_ms"]
            
            if len(data1) > 0 and len(data2) > 0:
                t_stat, p_val = ttest_ind(data1, data2, equal_var=False)
                sig = "YES" if p_val < 0.05 else "NO"
                print(f"{a1} vs {a2:<15} | {t_stat:<12.4f} | {p_val:<12.4e} | {sig}")

def generate_latex_tables(agg_df):
    print("\n--- LaTeX Code for Execution Times (ms) ---")
    pivot_time = agg_df.pivot(index="size", columns="algo", values="mean_time_ms")
    pivot_std = agg_df.pivot(index="size", columns="algo", values="std_time_ms")
    
    latex_lines = []
    latex_lines.append("\\begin{table}[h]")
    latex_lines.append("  \\centering")
    latex_lines.append("  \\caption{Average Execution Time per Iteration (ms) $\\pm$ Standard Deviation}")
    latex_lines.append("  \\label{tab:execution_times}")
    latex_lines.append("  \\begin{tabular}{rcccccc}")
    latex_lines.append("    \\toprule")
    latex_lines.append("    $N$ & ijk & jik & kij & ikj & jki & kji \\\\")
    latex_lines.append("    \\midrule")
    
    for size in pivot_time.index:
        line = f"    {size}"
        for algo in ["ijk", "jik", "kij", "ikj", "jki", "kji"]:
            mean_val = pivot_time.loc[size, algo]
            std_val = pivot_std.loc[size, algo]
            # Format nicely
            if mean_val < 0.01:
                line += f" & {mean_val:.2e} $\\pm$ {std_val:.1e}"
            elif mean_val < 1.0:
                line += f" & {mean_val:.4f} $\\pm$ {std_val:.4f}"
            else:
                line += f" & {mean_val:.2f} $\\pm$ {std_val:.2f}"
        line += " \\\\"
        latex_lines.append(line)
        
    latex_lines.append("    \\bottomrule")
    latex_lines.append("  \\end{tabular}")
    latex_lines.append("\\end{table}")
    print("\n".join(latex_lines))

    print("\n--- LaTeX Code for Throughput (GFLOPs/s) ---")
    pivot_gflops = agg_df.pivot(index="size", columns="algo", values="mean_gflops")
    
    latex_lines_g = []
    latex_lines_g.append("\\begin{table}[h]")
    latex_lines_g.append("  \\centering")
    latex_lines_g.append("  \\caption{Harmonic Mean Computational Throughput (GFLOPs/s)}")
    latex_lines_g.append("  \\label{tab:throughput}")
    latex_lines_g.append("  \\begin{tabular}{rcccccc}")
    latex_lines_g.append("    \\toprule")
    latex_lines_g.append("    $N$ & ijk & jik & kij & ikj & jki & kji \\\\")
    latex_lines_g.append("    \\midrule")
    
    for size in pivot_gflops.index:
        line = f"    {size}"
        for algo in ["ijk", "jik", "kij", "ikj", "jki", "kji"]:
            gflop_val = pivot_gflops.loc[size, algo]
            line += f" & {gflop_val:.4f}"
        line += " \\\\"
        latex_lines_g.append(line)
        
    latex_lines_g.append("    \\bottomrule")
    latex_lines_g.append("  \\end{tabular}")
    latex_lines_g.append("\\end{table}")
    print("\n".join(latex_lines_g))

def plot_results(agg_df, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    
    algorithms = ["ijk", "jik", "kij", "ikj", "jki", "kji"]
    colors = {
        "ijk": "#1f77b4", "jik": "#aec7e8",
        "kij": "#2ca02c", "ikj": "#98df8a",
        "jki": "#ff7f0e", "kji": "#ffbb78"
    }
    
    # Plot 1: Execution Time vs N (Log-Log)
    plt.figure(figsize=(8, 5.5))
    for algo in algorithms:
        sub = agg_df[agg_df["algo"] == algo]
        plt.errorbar(
            sub["size"], sub["mean_time_ms"], yerr=sub["std_time_ms"],
            label=algo, marker='o', color=colors[algo], capsize=3
        )
    plt.xscale("log", base=2)
    plt.yscale("log")
    plt.xlabel("Matrix Dimension N")
    plt.ylabel("Execution Time per Iteration (ms)")
    plt.title("Matrix Multiplication Execution Time vs. Dimension N")
    plt.grid(True, which="both", ls="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plot_time_path = os.path.join(output_dir, "plot_time.png")
    plt.savefig(plot_time_path, format="png", dpi=300)
    plt.close()
    print(f"Generated time plot: {plot_time_path}")

    # Plot 2: Throughput (GFLOPs/s) vs N (Linear-Log)
    plt.figure(figsize=(8, 5.5))
    for algo in algorithms:
        sub = agg_df[agg_df["algo"] == algo]
        plt.plot(
            sub["size"], sub["mean_gflops"],
            label=algo, marker='o', color=colors[algo]
        )
    plt.xscale("log", base=2)
    plt.xlabel("Matrix Dimension N")
    plt.ylabel("Throughput (GFLOPs/s)")
    plt.title("Matrix Multiplication Throughput (GFLOPs/s) vs. Dimension N")
    plt.grid(True, which="both", ls="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plot_gflops_path = os.path.join(output_dir, "plot_throughput.png")
    plt.savefig(plot_gflops_path, format="png", dpi=300)
    plt.close()
    print(f"Generated throughput plot: {plot_gflops_path}")

if __name__ == "__main__":
    main()
