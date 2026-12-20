import heapq
from dataclasses import dataclass
from typing import Generator

from .direction import Direction
from .position import Position
from .view import View


@dataclass
class Node:
    position: Position
    direction: Direction | None = None
    parent: Node | None = None

    cost_g: int = 0
    cost_h: int = 0

    @property
    def cost_f(self) -> int:
        return self.cost_g + self.cost_h

    def __lt__(self, other: Node) -> bool:
        if self.cost_f != other.cost_f:
            return self.cost_f < other.cost_f

        return self.cost_h < other.cost_h


def reconstruct(node: Node) -> Generator[Direction]:
    """
    Reconstructs the path used to get to this node in terms of directions
    """

    while node.parent:
        yield node.direction  # ty: ignore[invalid-yield]
        node = node.parent


def pathfind(view: View, start: Position, goal: Position) -> Node | None:
    if start == goal:
        return None

    start_node = Node(
        position=start,
        cost_h=Position.distance(start, goal),
    )
    queue = [start_node]
    best_cost: dict[Position, int] = {start: 0}

    while queue:
        node = heapq.heappop(queue)

        if node.cost_g != best_cost.get(node.position):
            continue

        if node.position == goal:
            return node

        for direction in Direction.cardinals():
            neighbor = node.position + direction.delta

            # special case if goal position is a part of a snake
            # for e.g. pathfinding to own tail or opponent head
            # is_safe excludes cells occupied by snakes
            if neighbor != goal and not view.is_safe(neighbor):
                continue

            cost_g = node.cost_g + 1
            if cost_g >= best_cost.get(neighbor, float("inf")):
                continue

            best_cost[neighbor] = cost_g
            heapq.heappush(
                queue,
                Node(
                    position=neighbor,
                    direction=direction,
                    parent=node,
                    cost_g=cost_g,
                    cost_h=Position.distance(neighbor, goal),
                ),
            )

    return None
