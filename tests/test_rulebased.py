from battlesnake import Direction, Position, View
from battlesnake.health import Alive
from snakes.rulebased import RulebasedSnake


def test_move_ignores_food_at_head():
    snake = RulebasedSnake()
    snake.reset(seed=0)
    view = View(
        turn=1,
        health=Alive(100),
        body=[Position(5, 5), Position(6, 5)],
        foods=[Position(5, 5)],
        opponents={},
    )

    assert snake.move(view) is Direction.RIGHT
