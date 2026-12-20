import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


METRICS = {
    "turns": ("Average turns", "Turns"),
    "foods_eaten": ("Average foods eaten", "Foods eaten"),
    "time_limit_reached": ("Time-limit reached rate", "Rate"),
}


def load_metric_grids(path: Path):
    with path.open() as file:
        results = json.load(file)

    horizons = sorted({result["horizon"] for result in results})
    rollouts = sorted({result["rollouts"] for result in results})
    horizon_index = {value: index for index, value in enumerate(horizons)}
    rollout_index = {value: index for index, value in enumerate(rollouts)}
    grids = {
        metric: np.full((len(rollouts), len(horizons)), np.nan)
        for metric in METRICS
    }

    for result in results:
        row = rollout_index[result["rollouts"]]
        column = horizon_index[result["horizon"]]
        for metric in METRICS:
            values = result[metric]
            if not values:
                raise ValueError(
                    f"No values for {metric} at horizon={result['horizon']}, "
                    f"rollouts={result['rollouts']}"
                )
            grids[metric][row, column] = np.mean(values)

    return horizons, rollouts, grids


def plot_benchmark(path: Path):
    horizons, rollouts, grids = load_metric_grids(path)

    for metric, (title, colorbar_label) in METRICS.items():
        fig, ax = plt.subplots()
        image = ax.imshow(grids[metric], origin="lower", aspect="auto", cmap="viridis")
        ax.set_xticks(range(len(horizons)), labels=horizons)
        ax.set_yticks(range(len(rollouts)), labels=rollouts)
        ax.set_xlabel("Horizon")
        ax.set_ylabel("Rollouts")
        ax.set_title(title)
        fig.colorbar(image, ax=ax, label=colorbar_label)
        fig.tight_layout()

    plt.show()


def main():
    parser = argparse.ArgumentParser(description="Plot blackout benchmark results.")
    parser.add_argument(
        "path",
        nargs="?",
        type=Path,
        default=Path("blackout_benchmark_results.json"),
        help="Path to the benchmark JSON file (default: %(default)s)",
    )
    args = parser.parse_args()
    plot_benchmark(args.path)


if __name__ == "__main__":
    main()
