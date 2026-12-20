import copy

from battlesnake import Direction, Position, Snake, View
from battlesnake.constants import MAX_HEALTH
from battlesnake.simulate import simulate


class HeuristicSnake(Snake):
    def reset(self, seed):
        super().reset(seed)

        self.horizon = 40
        self.rollouts = 200

    def move(self, view: View) -> Direction:
        safe_moves = view.safe_moves()

        if not safe_moves:  # there are no safe moves
            return self.rng.choice(Direction.cardinals())

        # i cannot be bothered to implement the logic to use up the remainding rollouts
        rollouts, _ = divmod(self.rollouts, len(safe_moves))

        average_scores = {
            direction: sum(self.rollout_score(view, direction) for _ in range(rollouts))
            / rollouts
            for direction in safe_moves
        }
        best_score = max(average_scores.values())

        best_moves = [
            direction
            for direction, score in average_scores.items()
            if score == best_score
        ]

        return self.rng.choice(best_moves)

    def opponent_score(self, view: View, position: Position) -> float:
        return min(
            (
                Position.distance(body[0], position)
                for body in view.opponents.values()
                if body
            ),
            default=0,
        )

    def rollout_score(self, initial_view: View, initial_move: Direction) -> float:
        first_head = initial_view.head + initial_move.delta
        first_move_food_score = 0.0
        opponent_penality = 0

        # Reward the candidate move for moving toward the nearest available food.
        # Eating it is rewarded separately below.
        if initial_view.foods and first_head not in initial_view.foods:
            before = min(
                Position.distance(initial_view.head, food)
                for food in initial_view.foods
            )
            after = min(
                Position.distance(first_head, food) for food in initial_view.foods
            )
            first_move_food_score = 0.20 * (before - after) / max(before, 1)

        view = simulate(copy.deepcopy(initial_view), initial_move)
        survived = int(view.is_alive)
        opponent_penality += 1 if self.opponent_score(view, view.head) <= 1 else 0

        for _ in range(self.horizon - 1):
            if not view.is_alive:
                break

            if not view.safe_moves():
                break

            rollout_move = self.rollout_policy(view)
            view = simulate(view, rollout_move)
            elapsed_turns = view.turn - initial_view.turn
            opponent_penality += (
                1 if self.opponent_score(view, view.head) <= elapsed_turns else 0
            )
            survived += int(view.is_alive)

        survival_score = survived / self.horizon

        foods_eaten = len(initial_view.foods) - len(view.foods)
        food_score = 0.15 * foods_eaten

        if foods_eaten == 0 and initial_view.foods and view.foods:
            start_distance = min(
                Position.distance(initial_view.head, food)
                for food in initial_view.foods
            )
            end_distance = min(
                Position.distance(view.head, food) for food in view.foods
            )

            progress = (start_distance - end_distance) / max(start_distance, 1)
            food_score += 0.10 * progress

        score = (
            survival_score
            + food_score
            + first_move_food_score
            - opponent_penality * 0.06
        )

        if survived == self.horizon:
            score += 0.05 * view.health.amount / MAX_HEALTH

        return score

    def rollout_policy(self, view: View) -> Direction:
        safe_moves = view.safe_moves()

        if not view.foods:
            return self.rng.choice(safe_moves or Direction.cardinals())

        nearest_food = min(view.foods, key=lambda f: Position.distance(view.head, f))
        direction_distances = {
            direction: Position.distance(view.head + direction.delta, nearest_food)
            for direction in safe_moves
        }

        lowest_distance = min(direction_distances.values())

        return self.rng.choice(
            [
                direction
                for direction, distance in direction_distances.items()
                if distance == lowest_distance
            ]
        )
