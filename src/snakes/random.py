from battlesnake import Direction, Snake, View


class RandomSnake(Snake):
    """
    Chooses only actions that are considered safe, otherwise random if none available.

    The previous RandomSnake would choose each action as equally likely, (sampling from Direction.cardinals())
    however, it would often immediately eliminate itself due to self-collision.
    """

    def reset(self, seed):
        super().reset(seed)

    def move(self, view: View) -> Direction:
        return self.rng.choice(view.safe_moves() or Direction.cardinals())
