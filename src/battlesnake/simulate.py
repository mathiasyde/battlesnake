from battlesnake.direction import Direction
from battlesnake.view import View


def simulate(view: View, direction: Direction) -> View:
    # cannot move when dead
    if view.health == 0:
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

    health = 100 if found_food else view.health - 1
    health = 0 if view.is_any_snake(new_head) else health
    health = health if view.is_inside(new_head) else 0

    return View(
        turn=view.turn + 1,
        health=health,
        foods=foods,
        body=new_body,
        opponents=view.opponents,  # assume opponents are static
    )
