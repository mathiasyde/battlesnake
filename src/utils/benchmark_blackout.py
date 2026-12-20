import itertools
import json
import os
import re
import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from tqdm import tqdm

from battlesnake.health import Eliminated, EliminationReason
from blackout.arena import BlackoutArena
from blackout.heuristic import BlackoutHeuristicSnake
from blackout.snake import BlackoutSnake
from snakes.greedy import GreedySnake
from snakes.heuristic import HeuristicSnake
from snakes.rulebased import RulebasedSnake

def simulate_game(args):
    horizon, rollouts, seed = args

    arena = BlackoutArena()

    snake = BlackoutHeuristicSnake()
    player = arena.add_player(snake)

    arena.add_player(BlackoutSnake(HeuristicSnake()))
    arena.add_player(BlackoutSnake(RulebasedSnake()))
    arena.add_player(BlackoutSnake(GreedySnake()))

    arena.reset(seed)

    snake.horizon = horizon
    snake.rollouts = rollouts

    time_limit_reached = False

    while True:
        terminated = arena.step()

        health = arena.healths[player]
        if isinstance(health, Eliminated):
            time_limit_reached = health.reason == EliminationReason.TIME_LIMIT_REACHED

        if terminated or not arena.is_alive(player):
            break

    foods_eaten = len(arena.bodies[player]) - 3
    return horizon, rollouts, arena.turn, foods_eaten, time_limit_reached

def last_checkpoint_number(checkpoint_dir: Path) -> int:
    checkpoint_numbers = [
        int(match.group(1))
        for path in checkpoint_dir.glob("checkpoint_*.json")
        if (match := re.fullmatch(r"checkpoint_(\d+)\.json", path.name))
    ]
    return max(checkpoint_numbers, default=0)


def write_checkpoint(checkpoint_dir: Path, number: int, results):
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    path = checkpoint_dir / f"checkpoint_{number:04d}.json"

    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=checkpoint_dir, delete=False
    ) as file:
        temporary_path = Path(file.name)
        json.dump(results, file, separators=(",", ":"))
        file.flush()
        os.fsync(file.fileno())

    os.replace(temporary_path, path)


def main(checkpoint_dir: str | Path = "blackout_benchmark_checkpoints"):
    checkpoint_dir = Path(checkpoint_dir)
    chunk_size = 32
    i = 3
    horizons = [i * 4 for i in range(1, i + 1)]
    rollouts = [i * 20 for i in range(1, i + 1)]
    iterations = 10

    tasks = [
        (horizon, rollout_count, seed)
        for horizon, rollout_count in itertools.product(horizons, rollouts)
        for seed in range(iterations)
    ]

    start_task = last_checkpoint_number(checkpoint_dir) * chunk_size
    if start_task >= len(tasks):
        print(f"all {len(tasks)} tasks already have checkpoints")
        return

    print(
        f"benchmarking {len(tasks) - start_task} remaining tasks "
        f"({start_task} already checkpointed)"
    )
    checkpoint_number = start_task // chunk_size

    try:
        with ProcessPoolExecutor() as executor:
            for batch_start in range(start_task, len(tasks), chunk_size):
                batch = tasks[batch_start : batch_start + chunk_size]
                results = []
                futures = [executor.submit(simulate_game, task) for task in batch]

                for future in tqdm(
                    as_completed(futures),
                    total=len(futures),
                    desc=f"Checkpoint {checkpoint_number + 1:04d}",
                ):
                    horizon, rollout_count, turns, foods_eaten, time_limit_reached = future.result()
                    results.append(
                        {
                            "horizon": horizon,
                            "rollouts": rollout_count,
                            "turns": turns,
                            "foods_eaten": foods_eaten,
                            "time_limit_reached": int(time_limit_reached),
                        }
                    )
                    tqdm.write(
                        f"{horizon=} {rollout_count=} {turns=} "
                        f"{foods_eaten=} {time_limit_reached=}"
                    )

                checkpoint_number += 1
                write_checkpoint(checkpoint_dir, checkpoint_number, results)
                print(f"saved {checkpoint_dir / f'checkpoint_{checkpoint_number:04d}.json'}")
    except KeyboardInterrupt:
        print("interrupted; completed checkpoint files are safe to resume from")

if __name__ == "__main__":
    main()
