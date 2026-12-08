from battlesnake.direction import Direction
from battlesnake.health import Alive, Eliminated, EliminationReason
from battlesnake.view import View


def simulate(view: View, direction: Direction) -> View:
    # cannot move when dead
    if isinstance(view.health, Eliminated):
        return view

    foods = list(view.foods)
    body = view.body

    new_head = body[0] + direction.delta
    found_food = False

    for i, food in enumerate(foods):
        if food == new_head:
            found_food = True
            foods.pop(i)

    new_body = [new_head, *(body if found_food else body[:-1])]

    health = Alive(100) if found_food else view.health - 1
    health = (
        Eliminated(EliminationReason.OPPONENT_COLLISION)
        if view.is_any_snake(new_head)
        else health
    )
    health = (
        health
        if view.is_inside(new_head)
        else Eliminated(EliminationReason.WORLD_COLLISION)
    )

    return View(
        turn=view.turn + 1,
        health=health,
        foods=foods,
        body=new_body,
        opponents=view.opponents,  # assume opponents are static
    )
