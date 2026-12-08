from battlesnake import Direction, Position, Snake, View
from battlesnake.simulate import simulate


class HeuristicSnake(Snake):
    def reset(self, seed):
        super().reset(seed)

        self.horizon = 20
        self.rollouts = 300

    def move(self, view: View) -> Direction:
        safe_moves = view.safe_moves()

        if not safe_moves:  # there are no safe moves
            return self.rng.choice(Direction.cardinals())

        # i cannot be bothered to implement the logic to use up the remainding rollouts
        rollouts, remainding = divmod(self.rollouts, len(safe_moves))

        average_scores = []
        for i, direction in enumerate(safe_moves):
            total_score = sum(
                self.rollout_score(view, direction) for _ in range(rollouts)
            )
            average_scores.append((direction, total_score / rollouts))

        best_score = max(score for _, score in average_scores)
        best_moves = [
            direction for direction, score in average_scores if score == best_score
        ]

        return self.rng.choice(best_moves)

    def rollout_score(self, view: View, move: Direction) -> float:
        survived = 0

        view = simulate(view, move)
        survived += 1 if view.is_alive else 0

        for h in range(self.horizon - 1):
            if not view.is_alive:
                break

            safe_moves = list(view.safe_moves())
            if not safe_moves:
                break

            moves = self.rollout_policy(view, safe_moves)

            view = simulate(view, self.rng.choice(moves))
            if view.is_alive:
                survived += 1

        score = survived / self.horizon

        if survived == self.horizon:
            score += 0.05 * view.health.amount / 100

        return score

    def rollout_policy(
        self, view: View, safe_moves: list[Direction]
    ) -> list[Direction]:
        if not view.foods:
            return safe_moves

        nearest_food = min(view.foods, key=lambda f: Position.distance(view.head, f))
        direction_distances = {
            direction: Position.distance(view.head + direction.delta, nearest_food)
            for direction in safe_moves
        }

        lowest_distance = min(direction_distances.values())

        return [
            direction
            for direction, distance in direction_distances.items()
            if distance == lowest_distance
        ]
