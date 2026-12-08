from dataclasses import dataclass
from enum import Enum, auto


class EliminationReason(Enum):
    OUT_OF_HEALTH = auto()
    SELF_COLLISION = auto()
    OPPONENT_COLLISION = auto()
    HEAD_TO_HEAD = auto()
    WORLD_COLLISION = auto()
    TIME_LIMIT_REACHED = auto()


@dataclass
class Alive:
    amount: int

    def __sub__(self, other):
        if isinstance(other, int):
            return Alive(self.amount - other)

        raise TypeError()


@dataclass(frozen=True)
class Eliminated:
    reason: EliminationReason

    # a bit of a hack to ensure that code can
    # access the health amount regardless
    # if Health is a Eliminated or Alive variant
    @property
    def amount(self) -> int:
        return 0


Health = Alive | Eliminated
