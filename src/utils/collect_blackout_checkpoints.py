import argparse
import json
import re
from collections import defaultdict
from pathlib import Path


def checkpoint_number(path: Path) -> int:
    match = re.fullmatch(r"checkpoint_(\\d+)\\.json", path.name)
    if match is None:
        raise ValueError(f"Not a checkpoint filename: {path.name}")
    return int(match.group(1))


def collect_checkpoints(checkpoint_dir: Path) -> list[dict]:
    runs = defaultdict(list)
    checkpoint_paths = sorted(
        (
            path
            for path in checkpoint_dir.glob("checkpoint_*.json")
            if re.fullmatch(r"checkpoint_\\d+\\.json", path.name)
        ),
        key=checkpoint_number,
    )

    for path in checkpoint_paths:
        with path.open(encoding="utf-8") as file:
            checkpoint = json.load(file)
        for result in checkpoint:
            key = result["horizon"], result["rollouts"]
            runs[key].append(result)

    return [
        {
            "horizon": horizon,
            "rollouts": rollouts,
            "turns": [run["turns"] for run in checkpoint_runs],
            "foods_eaten": [run["foods_eaten"] for run in checkpoint_runs],
            "time_limit_reached": [
                int(run["time_limit_reached"]) for run in checkpoint_runs
            ],
        }
        for (horizon, rollouts), checkpoint_runs in sorted(runs.items())
    ]


def main():
    parser = argparse.ArgumentParser(
        description="Combine blackout benchmark checkpoint files into one results JSON."
    )
    parser.add_argument(
        "checkpoint_dir",
        nargs="?",
        type=Path,
        default=Path("blackout_benchmark_checkpoints"),
    )
    parser.add_argument(
        "output",
        nargs="?",
        type=Path,
        default=Path("blackout_benchmark_results.json"),
    )
    args = parser.parse_args()

    results = collect_checkpoints(args.checkpoint_dir)
    with args.output.open("w", encoding="utf-8") as file:
        json.dump(results, file, separators=(",", ":"))

    print(f"collected {sum(len(group['turns']) for group in results)} runs into {args.output}")


if __name__ == "__main__":
    main()
