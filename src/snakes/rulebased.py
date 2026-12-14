import copy

from battlesnake import Direction, Position, Snake, View
from battlesnake.navigation import pathfind, reconstruct
from battlesnake.simulate import simulate


class RulebasedSnake(Snake):
    def reset(self, seed):
        super().reset(seed)

    def move(self, view: View) -> Direction:
        direction: Direction | None = None

        for food in sorted(
            view.foods, key=lambda f: Position.distance(view.head, f), reverse=True
        ):
            node = pathfind(view, view.head, food)

            if not node:
                continue

            path = list(reconstruct(node))
            if not path:
                continue

            predicted_view = copy.deepcopy(view)
            for path_direction in reversed(path):
                predicted_view = simulate(predicted_view, path_direction)

            tail_node = pathfind(
                predicted_view, predicted_view.head, predicted_view.tail
            )

            if not tail_node:
                continue

            direction = path[-1]

        if direction is None:  # chase tail
            node = pathfind(view, view.head, view.tail)
            if node:
                path = list(reconstruct(node))
                if path:
                    direction = path[-1]

        return direction or self.rng.choice(view.safe_moves() or Direction.cardinals())
