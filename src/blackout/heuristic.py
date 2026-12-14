from collections import defaultdict

from battlesnake.constants import BLACKOUT_VISIBILITY
from battlesnake.direction import Direction
from battlesnake.position import Position
from battlesnake.snake import Snake
from battlesnake.view import View
from sympy.series import O

# from snakes.heuristic import HeuristicSnake


class BlackoutSnake(Snake):
    def __init__(self, snake: Snake):
        self.super = snake

    def reset(self, seed):
        self.super.reset(seed)

        self.remembered_foods: dict[Position, int] = {}
        # self.remembered_opponents: list[dict[Position, int]] = []
        self.remembered_opponents: defaultdict[int, dict[Position, int]] = defaultdict(dict)

        self.memory_limit = 10

    def move(self, view: View) -> Direction:
        # remember opponents
        for i, opponent in enumerate(view.opponents):
            for body in opponent:
                self.remembered_opponents[i][body] = view.turn

        # forget remembered opponents after self.memory_limit turns
        for opponent in self.remembered_opponents.values():
            for position, turn in list(opponent.items()):
                age = view.turn - turn
                if age >= self.memory_limit:
                    opponent.pop(position)

        # remember visible foods
        for food in view.foods:
            self.remembered_foods[food] = view.turn

        for food, turn in list(self.remembered_foods.items()):
            # forget remembered foods that is within the blackout visiblity zone but not a part of the current view
            # otherwise agents would still remember foods that it just consumed
            if food not in view.foods and (Position.distance(food, view.head) <= BLACKOUT_VISIBILITY):
                self.remembered_foods.pop(food)
                continue

            # forget remembered foods after self.memory_limit turns
            age = view.turn - turn
            if age >= self.memory_limit:
                self.remembered_foods.pop(food)

        remembered_view = View(
            turn=view.turn,
            health=view.health,
            body=view.body,
            foods=list(self.remembered_foods.keys()),
            opponents=[
                list(opponent.keys())
                for opponent in self.remembered_opponents.values()
            ],
        )

        return self.super.move(remembered_view)
