from collections import defaultdict

from battlesnake.constants import BLACKOUT_VISIBILITY
from battlesnake.direction import Direction
from battlesnake.position import Position
from battlesnake.snake import Snake
from battlesnake.view import View


class BlackoutSnake(Snake):
    """
    Adapts a non-Blackout agent to Blackout

    This wrapper remembers opponents and food positions over time,
    gradually forgetting opponents

    The own body is persisted
    """

    def __init__(self, super: Snake):
        self.super = super
        self.__class__.__name__ = f"{type(super).__name__} (blackout)"

    def reset(self, seed):
        self.super.reset(seed)

        self.body = []
        self.food_consumed = 0

        self.remembered_foods: dict[Position, int] = {}
        self.remembered_opponents: defaultdict[str, dict[Position, int]] = defaultdict(
            dict
        )

        self.opponent_memory_limit = 10
        self.last_view = None

    def move(self, view: View) -> Direction:
        self.remember_view(view)
        self.last_view = self.construct_view(view)
        move = self.super.move(self.last_view)

        if (view.head + move.delta) in view.foods:
            self.food_consumed += 1

        return move

    def remember_view(self, view: View):

        if not self.body:
            self.body = list(view.body)
        else:
            self.body.insert(0, view.head)
            if self.food_consumed:
                self.food_consumed -= 1
            else:
                self.body.pop()

            # The visible body is authoritative; unseen tail segments remain
            # from the previous observation when Blackout hides them.
            self.body[: len(view.body)] = view.body

        # remember opponents
        for id, opponent in view.opponents.items():
            for body in opponent:
                self.remembered_opponents[id][body] = view.turn

        # forget remembered opponents after self.memory_limit turns
        for opponent in self.remembered_opponents.values():
            for position, turn in list(opponent.items()):
                age = view.turn - turn
                if age >= self.opponent_memory_limit:
                    opponent.pop(position)

        # remember visible foods
        for food in view.foods:
            self.remembered_foods[food] = view.turn

        for food in list(self.remembered_foods):
            # forget remembered foods that is within the blackout visiblity zone but not a part of the current view
            if food not in view.foods and (
                Position.distance(food, view.head) <= BLACKOUT_VISIBILITY
            ):
                self.remembered_foods.pop(food)

    def construct_view(self, view: View) -> View:
        return View(
            turn=view.turn,
            health=view.health,
            body=self.construct_body(),
            foods=list(self.remembered_foods.keys()),
            opponents={
                id: list(opponent.keys())
                for id, opponent in self.remembered_opponents.items()
            },
        )

    def construct_body(self):
        return list(self.body)
