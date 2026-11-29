from enum import Enum

from .position import Position


class Direction(Enum):
    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"

    @staticmethod
    def cardinals():
        return [Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT]

    @property
    def delta(self) -> Position:
        # https://docs.battlesnake.com/api/objects/board
        return {
            Direction.UP: Position(0, 1),
            Direction.DOWN: Position(0, -1),
            Direction.LEFT: Position(-1, 0),
            Direction.RIGHT: Position(1, 0),
        }[self]

    @property
    def opposite(self) -> Direction:
        return {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT,
        }[self]
