from dataclasses import dataclass

from battlesnake.direction import Direction
from battlesnake.state import State

@dataclass
class Snake:
    def move(self, state: State) -> Direction:
        raise NotImplementedError
