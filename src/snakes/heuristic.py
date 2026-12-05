from battlesnake import Direction, Snake, View


class HeuristicSnake(Snake):
    def reset(self, seed):
        super().reset(seed)

        self.horizon = 20
        self.rollouts = 300

    def move(self, view: View) -> Direction:
        directions = view.safe_moves()

        if not directions: # there are no safe moves
            return self.rng.choice(Direction.cardinals())

        rollouts = self.rollouts / len(directions)

        for direction in directions:
            print(direction, rollouts)

        raise NotImplementedError
