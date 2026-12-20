from dataclasses import dataclass


@dataclass
class Unseen:
    pass


@dataclass
class Seen:
    turn: int


@dataclass
class Opponent:
    id: str
    turn: int


@dataclass
class Food:
    turn: int


Tile = Unseen | Seen | Opponent | Food
