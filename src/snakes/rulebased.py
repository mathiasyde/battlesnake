from battlesnake import Direction, Snake, View

# from battlesnake.navigation import pathfind


class RulebasedSnake(Snake):
    def reset(self, seed):
        super().reset(seed)

    def move(self, view: View) -> Direction:
        #         for direction in Direction.cardinals():
        #             new_position = state.head + direction.delta
        #
        #             is_valid = all([
        #
        #             ])
        #
        #
        #         tail_reachable = pathfind(state, state.tail) != None
        #         print(tail_reachable)

        return Direction.UP
