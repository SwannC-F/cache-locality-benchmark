"""Write site/data.json, the aggregated measurements the web page draws.

    python3 scripts/build_site_data.py [--input data/benchmark_results.csv]

Same aggregation as scripts/analyze.py, with the standard library only: per (size, order),
the arithmetic mean of the time per multiplication and the harmonic mean of the throughput.
"""

import argparse
import csv
import json
import os
import statistics
from collections import defaultdict

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input", default=os.path.join(REPO_ROOT, "data", "benchmark_results.csv"))
    parser.add_argument("--output", default=os.path.join(REPO_ROOT, "site", "data.json"))
    args = parser.parse_args()

    runs = defaultdict(list)
    with open(args.input, newline="") as f:
        for row in csv.DictReader(f):
            n = int(row["size"])
            runs[(row["algo"], n)].append(float(row["time_us"]) / int(row["nb_iter"]))

    orders = {}
    for (order, n), times_us in sorted(runs.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        gflops = [2 * n**3 / (t * 1e3) for t in times_us]
        orders.setdefault(order, {})[str(n)] = {
            "ms": round(statistics.mean(times_us) / 1000, 6),
            "sd_ms": round(statistics.stdev(times_us) / 1000, 6) if len(times_us) > 1 else None,
            "gflops": round(statistics.harmonic_mean(gflops), 4),
            "runs": len(times_us),
        }
    sizes = sorted({n for _, n in runs})
    data = {"source": os.path.relpath(args.input, REPO_ROOT), "runs": sum(len(v) for v in runs.values()), "sizes": sizes, "orders": orders}
    with open(args.output, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print(f"{args.output}: {data['runs']} runs, sizes {sizes}")


if __name__ == "__main__":
    main()
