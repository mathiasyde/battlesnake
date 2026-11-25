from dataclasses import dataclass


@dataclass
class Position:
    x: int
    y: int

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other: Position):
        return Position(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Position):
        return Position(self.x - other.x, self.y - other.y)

    def __iter__(self):
        yield self.x
        yield self.y

    def __hash__(self):
        return hash((self.x, self.y))

    @staticmethod
    def distance(a: Position, b: Position) -> int:
        return abs(a.x - b.x) + abs(a.y - b.y)
