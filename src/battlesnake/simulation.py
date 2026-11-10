from battlesnake.direction import Direction
from battlesnake.state import State
from battlesnake.utils import add


def simulate(state: State, move: Direction) -> State | None:
    new_head = add(state.head, move.delta)


    if not state.is_inside(new_head):
        return None

    if state.is_snake(new_head):
        return None

    if state.health <= 0:
        return None

    return State(
        size=state.size,
        player=state.player,
        turn=state.turn + 1,
        
        snakes={state.player: [new_head] + state.snake[:-1]},
        health=state.health - 1 + (1 if state.is_food(new_head) else 0),
        foods=[food for food in state.foods if food != new_head]
    )
