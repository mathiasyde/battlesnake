from dataclasses import dataclass

from battlesnake.health import Alive, Health

from .constants import SIZE
from .direction import Direction
from .position import Position


@dataclass(frozen=True)
class View:
    turn: int
    health: Health
    body: list[Position]
    foods: list[Position]
    opponents: list[list[Position]]

    @property
    def is_alive(self) -> bool:
        return isinstance(self.health, Alive)

    @property
    def head(self) -> Position:
        return self.body[0]

    @property
    def tail(self) -> Position:
        return self.body[-1]

    @property
    def length(self) -> int:
        return len(self.body)

    def is_food(self, pos: Position) -> bool:
        return pos in self.foods

    def is_any_snake(self, pos: Position) -> bool:
        return pos in self.body or self.is_opponent_snake(pos)

    def is_opponent_snake(self, pos: Position) -> bool:
        return any(pos in body for body in self.opponents)

    def is_occupied(self, pos: Position) -> bool:
        return self.is_food(pos) or self.is_any_snake(pos)

    def is_inside(self, pos: Position) -> bool:
        return 0 <= pos.x < SIZE and 0 <= pos.y < SIZE

    def is_safe(self, pos: Position) -> bool:
        return self.is_inside(pos) and not self.is_any_snake(pos)

    def safe_moves(self) -> tuple[Direction, ...]:
        return tuple(
            direction
            for direction in Direction.cardinals()
            if self.is_safe(self.head + direction.delta)
        )

    @staticmethod
    def from_request(data: dict) -> View:
        assert data["board"]["width"] == SIZE
        assert data["board"]["height"] == SIZE

        # TODO: data["board"]["hazards"]

        return View(
            turn=data["turn"],
            health=data["you"]["health"],
            body=[Position(body["x"], body["y"]) for body in data["you"]["body"]],
            foods=[Position(food["x"], food["y"]) for food in data["board"]["food"]],
            opponents=[
                [Position(body["x"], body["y"]) for body in snake["body"]]
                for snake in data["board"]["snakes"]
                if snake["id"] != data["you"]["id"]
            ],
        )
