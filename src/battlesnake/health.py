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

    def decrement(self, amount: int) -> Health:
        new_amount = self.amount - amount
        if new_amount > 0:
            return Alive(new_amount)
        else:
            return Eliminated(EliminationReason.OUT_OF_HEALTH)


@dataclass(frozen=True)
class Eliminated:
    reason: EliminationReason

    # a bit of a hack to ensure that code can
    # access the health amount regardless
    # if Health is a Eliminated or Alive variant
    @property
    def amount(self) -> int:
        return 0

    def decrement(self, _: int) -> Health:
        return Eliminated(self.reason)


Health = Alive | Eliminated
