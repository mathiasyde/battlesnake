from battlesnake import Direction, Position, Snake, View


class GreedySnake(Snake):
    def reset(self, seed):
        super().reset(seed)

    def move(self, view: View) -> Direction:
        closest_food = min(view.foods, key=lambda f: Position.distance(view.head, f))
        safe_moves = view.safe_moves()
        distances = {
            direction: Position.distance(view.head + direction.delta, closest_food)
            for direction in Direction.cardinals()
            if direction in safe_moves
        }

        return (
            min(  # pyright: ignore[reportCallIssue]
                distances,
                key=distances.get,  # pyright: ignore[reportArgumentType]
            )
            if distances
            else self.rng.choice(safe_moves or Direction.cardinals())
        )
