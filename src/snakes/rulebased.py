from battlesnake import Direction, Snake, View
from battlesnake.navigation import pathfind, reconstruct


class RulebasedSnake(Snake):
    def reset(self, seed):
        super().reset(seed)

    def move(self, view: View) -> Direction:
        directions: list[Direction] = []

        for food in view.foods:
            tail_node = pathfind(view, view.head, view.tail)

            if not tail_node:
                continue

            food_node = pathfind(view, view.head, food)
            food_path = reconstruct(food_node)
            direction = food_path[0]
            directions.append(direction)

        return self.rng.choice(directions or Direction.cardinals())
