import random
from dataclasses import dataclass, field

from .direction import Direction
from .view import View


@dataclass
class Snake:
    rng: random.Random = field(default_factory=random.Random)

    def reset(self, seed):
        self.rng.seed(seed)

    def move(self, view: View) -> Direction:
        raise NotImplementedError
