from battlesnake.direction import Direction
from battlesnake.health import Alive, Eliminated, EliminationReason
from battlesnake.view import View


def simulate(view: View, direction: Direction) -> View:
    # cannot move when dead
    if not view.is_alive:
        return view

    head = view.body[0] + direction.delta

    found_food = head in view.foods
    foods = [food for food in view.foods if food != head]
    body = [head, *(view.body if found_food else view.body[:-1])]

    health = Alive(100) if found_food else view.health.decrement(1)

    health = (
        health
        if not head in view.body
        else Eliminated(EliminationReason.SELF_COLLISION)
    )
    health = (
        health
        if not view.is_opponent_snake(head)
        else Eliminated(EliminationReason.OPPONENT_COLLISION)
    )
    health = (
        health
        if view.is_inside(head)
        else Eliminated(EliminationReason.WORLD_COLLISION)
    )

    return View(
        turn=view.turn + 1,
        health=health,
        foods=foods,
        body=body,
        opponents=dict(view.opponents),  # assume opponents are static
    )
