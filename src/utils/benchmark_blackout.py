from blackout.snake import BlackoutSnake
from blackout.arena import BlackoutArena
from blackout.heuristic import BlackoutHeuristicSnake
from battlesnake.health import Eliminated, EliminationReason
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

def main(path: str = "blackout_benchmark_results.json"):
    # horizons = [5, 10, 15, 20]
    # rollouts = [100, 200, 300, 400]
    # iterations = 1000
    horizons = [2, 4, 8, 12, 16]
    rollouts = [20, 40, 60, 80, 100]
    iterations = 100

    tasks = [
        (horizon, rollout_count, seed)
        for horizon, rollout_count in itertools.product(horizons, rollouts)
        for seed in range(iterations)
    ]

    print(f"benchmarking blackout heuristic agent with {len(tasks)} tasks")
    results = defaultdict(list)


    try:
        with ProcessPoolExecutor() as executor:
            futures = [executor.submit(simulate_game, task) for task in tasks]

            for future in tqdm(
                as_completed(futures), total=len(futures), desc="Benchmarking"
            ):
                horizon, rollout_count, turns, foods_eaten, time_limit_reached = future.result()
                results[horizon, rollout_count].append((turns, foods_eaten, time_limit_reached))

                tqdm.write(
                    f"{horizon=} {rollout_count=} {turns=} {foods_eaten=} {time_limit_reached=}"
                )
    except KeyboardInterrupt:
        pass

    output = [
        {
            "horizon": horizon,
            "rollouts": rollout_count,
            "turns": [run[0] for run in runs],
            "foods_eaten": [run[1] for run in runs],
            "time_limit_reached": [run[2] for run in runs],
        }
        for (horizon, rollout_count), runs in results.items()
    ]

    with open(path, "w") as file:
        json.dump(output, file, separators=(",", ":"))

if __name__ == "__main__":
    main()
