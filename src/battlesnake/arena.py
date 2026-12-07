import random
import time
from dataclasses import dataclass

from .constants import BLACKOUT_VISIBILITY, MAX_FOODS, SIZE
from .direction import Direction
from .position import Position
from .snake import Snake
from .view import View


@dataclass
class Arena:
    turn: int

    snakes: dict[str, Snake]
    bodies: dict[str, list[Position]]
    healths: dict[str, int]

    foods: list[Position]

    def __init__(self):
        self.turn = 0

        self.snakes = {}
        self.bodies = {}
        self.healths = {}

        self.foods = []
        self.place_foods()

    def add_player(self, snake: Snake) -> str:
        id = str(len(self.snakes))

        while True:
            body = Position(
                random.randint(0, SIZE - 1),
                random.randint(0, SIZE - 1),
            )

            if not self.is_occupied(body):
                break

        self.snakes[id] = snake
        self.bodies[id] = [body, body, body]
        self.healths[id] = 100

        return id

    def place_foods(self):
        available_cells = SIZE * SIZE - sum(len(body) for body in self.bodies.values())

        while len(self.foods) < available_cells and len(self.foods) < MAX_FOODS:
            pos = Position(random.randint(0, SIZE - 1), random.randint(0, SIZE - 1))

            if not self.is_occupied(pos):
                self.foods.append(pos)

    def is_occupied(self, pos: Position):
        """returns true if the position is occupied by either a food or a body"""
        return self.is_food(pos) or self.is_snake(pos)

    def is_snake(self, pos: Position):
        return any(pos in body for body in self.bodies.values())

    def is_food(self, pos: Position):
        return pos in self.foods

    def find_food(self, pos: Position) -> int | None:
        for i, food in enumerate(self.foods):
            if pos == food:
                return i

        return None

    def is_alive(self, id: str):
        return self.healths[id] > 0

    def is_inside(self, pos: Position):
        return 0 <= pos.x < SIZE and 0 <= pos.y < SIZE

    def make_blackout_view(self, id: str) -> View:
        head = self.bodies[id][0]

        return View(
            turn=self.turn,
            health=self.healths[id],
            body=[segment for segment in self.bodies[id] if Position.distance(segment, head) <= BLACKOUT_VISIBILITY],
            foods=[food for food in self.foods if Position.distance(food, head) <= BLACKOUT_VISIBILITY],
            opponents=[
                [segment for segment in body if Position.distance(segment, head) <= BLACKOUT_VISIBILITY]
                for opponent_id, body in self.bodies.items()
                if self.healths[opponent_id] > 0 and opponent_id != id
            ],
        )

    def make_view(self, id: str):
        return View(
            turn=self.turn,
            health=self.healths[id],
            body=self.bodies[id],
            foods=self.foods,
            opponents=[
                body
                for opponent_id, body in self.bodies.items()
                if self.healths[opponent_id] > 0 and opponent_id != id
            ],
        )

    def reset(self):
        self.turn = 0

        for id in self.bodies:
            self.bodies[id] = []

        for id in self.bodies:
            while True:
                position = Position(
                    random.randint(0, SIZE - 1),
                    random.randint(0, SIZE - 1),
                )

                if not self.is_occupied(position):
                    break

            self.bodies[id] = [position, position, position]

        for id in self.healths:
            self.healths[id] = 100

        for snake in self.snakes.values():
            snake.reset(time.monotonic())

        self.foods = []
        self.place_foods()

    def step(self) -> bool:
        directions: dict[str, Direction] = {}

        for id, snake in self.snakes.items():
            if self.healths[id] > 0:
                view = self.make_view(id)
                directions[id] = snake.move(view)

        # decrement health
        for id in self.healths:
            if self.healths[id] > 0:
                self.healths[id] -= 1

        # move snakes without concern of overlapping
        # with consideration for eating food
        for id, direction in directions.items():
            body = self.bodies[id]
            new_head = body[0] + direction.delta
            if not self.is_inside(new_head):
                self.healths[id] = 0

            food_idx = self.find_food(new_head)
            if food_idx is not None:
                self.foods.pop(food_idx)

            found_food = food_idx != None
            if found_food:
                self.healths[id] = 100
            new_body = [new_head, *(body if found_food else body[:-1])]
            self.bodies[id] = new_body

        for id, body in self.bodies.items():
            # self collision
            head = body[0]
            if head in body[1:]:
                self.healths[id] = 0

            for other_id, other_body in self.bodies.items():
                if id == other_id:
                    continue

                if self.healths[other_id] == 0:
                    continue

                other_head = other_body[0]

                if head == other_head:
                    # TODO(mathias): for now, kill both
                    self.healths[id] = 0
                    self.healths[other_id] = 0

                if head in other_body:
                    self.healths[id] = 0

        self.turn += 1
        self.place_foods()

        return all(health == 0 for health in self.healths.values())

        # give each snake the state and ask what direction it wants to go
        # move each snake in its desired direction
        # resolve conflicting collisions
        # resolve eating food
        # remove dead snakes
