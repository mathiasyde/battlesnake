import itertools
import json
import random
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed

from tqdm import tqdm

from battlesnake.arena import Arena
from snakes.greedy import GreedySnake
from snakes.heuristic import HeuristicSnake
from snakes.random import RandomSnake
from snakes.rulebased import RulebasedSnake


def run_game(args):
    horizon, rollouts, seed = args

    # Each process/task gets independent state and a reproducible arena setup.
    random.seed(seed)
    arena = Arena()
    snake = HeuristicSnake()
    player = arena.add_player(snake)

    arena.add_player(RandomSnake())
    arena.add_player(GreedySnake())
    arena.add_player(RulebasedSnake())

    arena.reset()

    # HeuristicSnake.reset() sets default horizon/rollouts, so set these after reset.
    snake.horizon = horizon
    snake.rollouts = rollouts

    step_times = []

    while True:
        start = time.perf_counter()
        terminated = arena.step()
        end = time.perf_counter()

        step_times.append(end - start)

        if terminated or not arena.is_alive(player):
            break

    time_limit_reached = sum(elapsed > 0.5 for elapsed in step_times)

    return horizon, rollouts, arena.turn, len(arena.bodies[player]), time_limit_reached


def main(path: str = "benchmark_results.json"):
    horizons = [5, 10, 15, 20]
    rollouts = [100, 200, 300, 400]
    iterations = 2

    tasks = [
        (horizon, rollout_count, seed)
        for horizon, rollout_count in itertools.product(horizons, rollouts)
        for seed in range(iterations)
    ]

    print(f"benchmarking heuristic agent with {len(tasks)} tasks")
    results = defaultdict(list)

    with ProcessPoolExecutor() as executor:
        futures = [executor.submit(run_game, task) for task in tasks]

        for future in tqdm(
            as_completed(futures), total=len(futures), desc="Benchmarking"
        ):
            horizon, rollout_count, turns, length, time_limit_reached = future.result()
            results[horizon, rollout_count].append((turns, length, time_limit_reached))

            tqdm.write(
                f"{horizon=} {rollout_count=} {turns=} {length=} {time_limit_reached=}"
            )

    output = [
        {
            "horizon": horizon,
            "rollouts": rollout_count,
            "turns": [turns for turns, _, _ in runs],
            "length": [length for _, length, _ in runs],
            "time_limit_reached": [
                time_limit_reached for _, _, time_limit_reached in runs
            ],
        }
        for (horizon, rollout_count), runs in results.items()
    ]

    with open("benchmark_results.json", "w") as file:
        json.dump(output, file, indent=2)


if __name__ == "__main__":
    main()
