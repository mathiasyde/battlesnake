import json

import numpy as np
from tqdm import tqdm

from battlesnake.arena import Arena


def statistics(values):
    q1, median, q3 = np.percentile(values, [25, 50, 75])
    iqr = q3 - q1

    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr

    inliers = values[(values >= lower_fence) & (values <= upper_fence)]
    outliers = values[(values < lower_fence) | (values > upper_fence)]

    return {
        "median": median,
        "q1": q1,
        "q3": q3,
        "outliers": list(outliers),
        "whisker_low": np.min(inliers),
        "whisker_high": np.max(inliers),
    }


def benchmark(arena: Arena, iterations: int = 1000) -> dict:
    turns = np.array([], dtype=float)

    for i in tqdm(range(iterations)):
        arena.reset(i)

        while True:
            terminated = arena.step()
            if terminated:
                break

        turns = np.append(turns, [arena.turn])

    return statistics(turns)


def main():
    from snakes import GreedySnake, RandomSnake, RulebasedSnake

    # SNAKES = [GreedySnake(), RandomSnake(), RulebasedSnake()]
    SNAKES = [RulebasedSnake()]

    results = {}

    for snake in SNAKES:
        arena = Arena()
        arena.add_player(snake)
        # arena.add_player(snake)
        results[type(snake).__name__] = benchmark(arena)

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
