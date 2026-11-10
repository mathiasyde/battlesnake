from dataclasses import dataclass
import random

SIZE = 11

@dataclass
class State:
    size: tuple[int, int]
    player: str
    turn: int
    snakes: dict[str, list[tuple[int, int]]]
    health: int
    foods: list[tuple[int, int]]

    @property
    def snake(self) -> list[tuple[int, int]]:
        return self.snakes[self.player]

    @property
    def head(self) -> tuple[int, int]:
        return self.snake[0]

    @property
    def tail(self) -> tuple[int, int]:
        return self.snake[-1]

    def is_alive(self) -> bool:
        return self.health > 0

    def is_food(self, pos: tuple[int, int]) -> bool:
        return pos in self.foods

    def is_snake(self, pos: tuple[int, int]) -> bool:
        return any(pos in snake for snake in self.snakes.values())

    def is_inside(self, pos: tuple[int, int]) -> bool:
        x, y = pos
        w, h = self.size
        return 0 <= x < w and 0 <= y < h

    @staticmethod
    def solo() -> "State":
        player_x = random.randint(0, SIZE - 1)
        player_y = random.randint(0, SIZE - 1)

        while True:
            food_x = random.randint(0, SIZE - 1)
            food_y = random.randint(0, SIZE - 1)

            if (food_x, food_y) != (player_x, player_y):
                break

        return State(
            size=(SIZE, SIZE),
            health=100,
            foods=[(food_x, food_y)],
            snakes={"you": [(player_x, player_y), (player_x, player_y), (player_x, player_y)]},
            player="you",
            turn=0,
        )

    @staticmethod
    def from_request(data: dict) -> "State":
        return State(
            size=(data["board"]["width"], data["board"]["height"]),
            health=data["you"]["health"],
            foods=[(food["x"], food["y"]) for food in data["board"]["food"]],
            snakes={
                snake["id"]: [(segment["x"], segment["y"]) for segment in snake["body"]]
                for snake in data["board"]["snakes"]
            },
            player=data["you"]["id"],
            turn=data["turn"]
        )
