import itertools
import json
import os
import re
import tempfile
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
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
    worker_count = os.process_cpu_count() or 1
    max_in_flight = worker_count * 2
    next_task = start_task
    next_result = start_task
    completed_results = {}
    checkpoint_results = []

    try:
        with ProcessPoolExecutor(max_workers=worker_count) as executor:
            future_indices = {}
            while next_task < min(start_task + max_in_flight, len(tasks)):
                future = executor.submit(simulate_game, tasks[next_task])
                future_indices[future] = next_task
                next_task += 1

            with tqdm(total=len(tasks) - start_task, desc="Benchmarking") as progress:
                while future_indices:
                    done, _ = wait(future_indices, return_when=FIRST_COMPLETED)
                    for future in done:
                        task_index = future_indices.pop(future)
                        horizon, rollout_count, turns, foods_eaten, time_limit_reached = future.result()
                        completed_results[task_index] = {
                            "horizon": horizon,
                            "rollouts": rollout_count,
                            "turns": turns,
                            "foods_eaten": foods_eaten,
                            "time_limit_reached": int(time_limit_reached),
                        }
                        progress.update(1)
                        tqdm.write(
                            f"{horizon=} {rollout_count=} {turns=} "
                            f"{foods_eaten=} {time_limit_reached=}"
                        )

                        if next_task < len(tasks):
                            next_future = executor.submit(
                                simulate_game, tasks[next_task]
                            )
                            future_indices[next_future] = next_task
                            next_task += 1

                    while next_result in completed_results:
                        checkpoint_results.append(completed_results.pop(next_result))
                        next_result += 1

                        if (
                            len(checkpoint_results) == chunk_size
                            or next_result == len(tasks)
                        ):
                            checkpoint_number = (next_result - 1) // chunk_size + 1
                            write_checkpoint(
                                checkpoint_dir, checkpoint_number, checkpoint_results
                            )
                            print(
                                "saved "
                                f"{checkpoint_dir / f'checkpoint_{checkpoint_number:04d}.json'}"
                            )
                            checkpoint_results = []
    except KeyboardInterrupt:
        print("interrupted; completed checkpoint files are safe to resume from")

if __name__ == "__main__":
    main()
