from collections import defaultdict
from collections.abc import Generator

from battlesnake.constants import BLACKOUT_VISIBILITY, MAX_HEALTH
from battlesnake.direction import Direction

from battlesnake.position import Position
from battlesnake.simulate import simulate
from battlesnake.view import View
from blackout.tile import Food, Opponent, Seen, Tile, Unseen
from snakes.heuristic import HeuristicSnake


def observable_tiles(view: View) -> Generator[Position]:
    n = BLACKOUT_VISIBILITY
    top_left = view.head + Position(-n, n)
    for y in range(n * 2):
        for x in range(n * 2):
            pos = top_left + Position(x, y)
            if view.is_inside(pos) and Position.distance(view.head, pos) <= n:
                yield pos


class BlackoutHeuristicSnake(HeuristicSnake):
    def reset(self, seed):
        super().reset(seed)

        self.head_history = []
        self.food_consumed = 0

        self.board: dict[Position, Tile] = defaultdict(lambda: Unseen())

    def remembered_foods(self) -> dict[Position, int]:
        return {
            position: tile.turn
            for position, tile in self.board.items()
            if isinstance(tile, Food)
        }

    def construct_body(self) -> list[Position]:
        return self.head_history[: 3 + self.food_consumed]

    def construct_view(self, view: View) -> View:
        foods = []
        opponents = defaultdict(list)

        for position, tile in self.board.items():
            if isinstance(tile, Food):
                foods.append(position)

            if isinstance(tile, Opponent):
                opponents[tile.id].append(position)

        return View(
            turn=view.turn,
            health=view.health,
            body=self.construct_body(),
            foods=foods,
            opponents=opponents,
        )

    def move(self, view: View) -> Direction:
        if self.head_history:
            if isinstance(self.board[view.head], Food):
                self.food_consumed += 1
            if view.head != self.head_history[0]:
                self.head_history.insert(0, view.head)
        else:
            # The arena starts each snake with a three-segment body at one position.
            self.head_history = [view.head, view.head, view.head]

        for tile in observable_tiles(view):
            self.board[tile] = Seen(turn=view.turn)

        for food in view.foods:
            self.board[food] = Food(turn=view.turn)

        for id, opponent in view.opponents.items():
            for body in opponent:
                self.board[body] = Opponent(turn=view.turn, id=id)

        return super().move(self.construct_view(view))

    def rollout_score(self, initial_view: View, initial_move: Direction) -> float:
        view = initial_view

        horizons_survived = 0
        unseen_tiles_visited = set()

        for step in range(self.horizon):
            if not view.is_alive:
                break

            if step == 0:
                move = initial_move
            else:
                safe_moves = view.safe_moves()
                if not safe_moves:
                    break
                move = self.rollout_policy(view, safe_moves)
            view = simulate(view, move)

            horizons_survived += int(view.is_alive)

            tile = self.board.get(view.head)
            if isinstance(tile, Unseen):
                unseen_tiles_visited.add(view.head)

        survival_score = horizons_survived / self.horizon
        foods_eaten = len(initial_view.foods) - len(view.foods)
        food_score = foods_eaten * 0.15

        if initial_view.foods and view.foods:
            start_distance = min(
                Position.distance(initial_view.head, food)
                for food in initial_view.foods
            )
            end_distance = min(
                Position.distance(view.head, food) for food in view.foods
            )
            food_score += 0.10 * (start_distance - end_distance) / max(start_distance, 1)

        exploration_score = min(len(unseen_tiles_visited), 4) * 0.025
        death_penalty = 0.5 if not view.is_alive else 0
        health_bonus = (
            0.05 * view.health.amount / MAX_HEALTH
            if horizons_survived == self.horizon
            else 0
        )

        return (
            survival_score
            + food_score
            + exploration_score
            + health_bonus
            - death_penalty
        )

    def rollout_policy(
        self, view: View, safe_moves: list[Direction] | None = None
    ) -> Direction:
        if safe_moves is None:
            safe_moves = view.safe_moves()

        if not safe_moves or not view.foods:
            return self.rng.choice(safe_moves or Direction.cardinals())

        nearest_food = min(
            view.foods,
            key=lambda food: Position.distance(view.head, food),
        )
        distances = {
            direction: Position.distance(view.head + direction.delta, nearest_food)
            for direction in safe_moves
        }
        best_distance = min(distances.values())
        best_moves = [
            direction
            for direction, distance in distances.items()
            if distance == best_distance
        ]
        return self.rng.choice(best_moves)
