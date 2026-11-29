from battlesnake import Direction, Snake, View
from battlesnake.navigation import pathfind
from battlesnake.position import Position


class RulebasedSnake(Snake):
    """
    the idea of this snake is go to the nearest food given that its tail is always reachable
    """

    def reset(self, seed):
        super().reset(seed)

    def move(self, view: View) -> Direction:
        directions: list[Direction] = []

        for direction in Direction.cardinals():
            new_head = view.head + direction.delta
            nearest_food = min(view.foods, key=lambda f: Position.distance(new_head, f))

            tail_reachable = pathfind(view, new_head, view.tail)
            if tail_reachable:
                nearest_food_path = pathfind(view, new_head, nearest_food)
                if nearest_food_path:
                    root = nearest_food_path
                    direction = None
                    while root.parent:
                        if root.direction:
                            direction = root.direction
                        root = root.parent
                    if direction and direction not in directions:
                        directions.append(direction)

        return self.rng.choice(directions or Direction.cardinals())
