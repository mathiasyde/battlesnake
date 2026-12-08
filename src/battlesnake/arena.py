import random
import time
from dataclasses import dataclass

from battlesnake.health import Alive, Eliminated, EliminationReason, Health

from .constants import MAX_FOODS, SIZE
from .direction import Direction
from .position import Position
from .snake import Snake
from .view import View


@dataclass
class Arena:
    turn: int

    snakes: dict[str, Snake]
    bodies: dict[str, list[Position]]
    healths: dict[str, Health]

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
        self.healths[id] = Alive(100)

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
        return isinstance(self.healths[id], Alive)

    def is_inside(self, pos: Position):
        return 0 <= pos.x < SIZE and 0 <= pos.y < SIZE

    def make_view(self, id: str):
        return View(
            turn=self.turn,
            health=self.healths[id],
            body=self.bodies[id],
            foods=self.foods,
            opponents=[
                body
                for opponent_id, body in self.bodies.items()
                if self.is_alive(opponent_id) and opponent_id != id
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
            self.healths[id] = Alive(100)

        for snake in self.snakes.values():
            snake.reset(time.monotonic())

        self.foods = []
        self.place_foods()

    def decrement_health(self, id, amount):
        match self.healths[id]:
            case Alive(h):
                h -= amount
                if h <= 0:
                    self.healths[id] = Eliminated(EliminationReason.OUT_OF_HEALTH)
                else:
                    self.healths[id] = Alive(h)

            case Eliminated():
                pass

    def step(self) -> bool:
        directions: dict[str, Direction] = {}

        for id, snake in self.snakes.items():
            if self.is_alive(id):
                view = self.make_view(id)

                start_time = time.perf_counter()
                move = snake.move(view)
                stop_time = time.perf_counter()
                elapsed_time = stop_time - start_time
                if elapsed_time > 0.5:
                    self.healths[id] = Eliminated(EliminationReason.TIME_LIMIT_REACHED)
                    continue

                directions[id] = move

        # decrement health
        for id in self.healths:
            self.decrement_health(id, 1)

        # move snakes without concern of overlapping
        # with consideration for eating food
        for id, direction in directions.items():
            body = self.bodies[id]
            new_head = body[0] + direction.delta
            if not self.is_inside(new_head):
                self.healths[id] = Eliminated(EliminationReason.WORLD_COLLISION)

            food_idx = self.find_food(new_head)
            if food_idx is not None:
                self.foods.pop(food_idx)

            found_food = food_idx != None
            if found_food:
                self.healths[id] = Alive(100)
            new_body = [new_head, *(body if found_food else body[:-1])]
            self.bodies[id] = new_body

        for id, body in self.bodies.items():
            # self collision
            head = body[0]
            if head in body[1:]:
                self.healths[id] = Eliminated(EliminationReason.SELF_COLLISION)

            for other_id, other_body in self.bodies.items():
                if id == other_id:
                    continue

                if not self.is_alive(other_id):
                    continue

                other_head = other_body[0]

                if head == other_head:
                    if len(body) > len(other_body):
                        self.healths[other_id] = Eliminated(
                            EliminationReason.HEAD_TO_HEAD
                        )
                    elif len(body) < len(other_body):
                        self.healths[id] = Eliminated(EliminationReason.HEAD_TO_HEAD)
                    else:
                        self.healths[id] = Eliminated(EliminationReason.HEAD_TO_HEAD)
                        self.healths[other_id] = Eliminated(
                            EliminationReason.HEAD_TO_HEAD
                        )
                    continue

                if head in other_body:
                    self.healths[id] = Eliminated(EliminationReason.OPPONENT_COLLISION)

        self.turn += 1
        self.place_foods()

        return not any(self.is_alive(id) for id in self.healths)

        # give each snake the state and ask what direction it wants to go
        # move each snake in its desired direction
        # resolve conflicting collisions
        # resolve eating food
        # remove dead snakes
