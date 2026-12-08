from collections import defaultdict
import itertools
import random

from battlesnake.arena import Arena
from snakes.heuristic import HeuristicSnake
from concurrent.futures import ProcessPoolExecutor, as_completed
from tqdm import tqdm



def run_game(args):
    horizon, rollouts, seed = args

    # Each process/task gets independent state and a reproducible arena setup.
    random.seed(seed)
    arena = Arena()
    snake = HeuristicSnake()
    player = arena.add_player(snake)

    arena.reset()

    # HeuristicSnake.reset() sets default horizon/rollouts, so set these after reset.
    snake.horizon = horizon
    snake.rollouts = rollouts

    while not arena.step():
        pass

    return horizon, rollouts, arena.turn


def main():
    horizons = [5, 10, 15, 20]
    rollouts = [100, 200, 300, 400]
    iterations = 20  # Increase to 1000 when you're ready.

    tasks = [
        (horizon, rollout_count, seed)
        for horizon, rollout_count in itertools.product(horizons, rollouts)
        for seed in range(iterations)
    ]

    random.shuffle(tasks)
    print(f"benchmarking heuristic agent with {len(tasks)} tasks")

    results = defaultdict(list)


    with ProcessPoolExecutor() as executor:
        futures = [executor.submit(run_game, task) for task in tasks]

        for future in tqdm(as_completed(futures), total=len(futures), desc="Benchmarking"):
            horizon, rollout_count, turns = future.result()
            results[horizon, rollout_count].append(turns)
            print(f"{horizon=} {rollout_count=} {turns=}")

    for horizon, rollout_count in itertools.product(horizons, rollouts):
        turns = results[horizon, rollout_count]
        average = sum(turns) / len(turns)
        print(
            f"horizon={horizon}, rollouts={rollout_count}, "
            f"mean_turns={average:.2f} (n={len(turns)})"
        )


if __name__ == "__main__":
    main()


# from battlesnake.arena import Arena
# from snakes.heuristic import HeuristicSnake

# import itertools

# def main():
#     arena = Arena()
#     heuristic_snake = HeuristicSnake()
#     heuristic_player = arena.add_player(heuristic_snake)

#     HORIZONS = [5, 10, 15, 20]
#     ROLLOUTS = [100, 200, 300, 400]

#     for horizon, rollouts in itertools.product(HORIZONS, ROLLOUTS):
#         arena.reset()

#         heuristic_snake.horizon = horizon
#         heuristic_snake.rollouts = rollouts

#         while not arena.step():
#             pass
#             # print("step", arena.turn, arena.healths[heuristic_player], len(arena.bodies[heuristic_player]))

#         print(horizon, rollouts, arena.turn)

# if __name__ == "__main__":
#     main()
