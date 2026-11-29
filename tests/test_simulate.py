from battlesnake import Direction, Position, View
from battlesnake.simulate import simulate


def test_simulate():
    y = 0
    view_s0 = View(
        turn=0,
        health=100,
        foods=[Position(0, y)],
        body=[Position(5, y)],
        opponents=[],
    )

    view_s1 = simulate(view_s0, Direction.LEFT)

    assert view_s1.turn == 1
    assert view_s1.health == 99
    assert view_s1.head == Position(4, y)

    view_s2 = simulate(view_s1, Direction.LEFT)
    view_s3 = simulate(view_s2, Direction.LEFT)
    view_s4 = simulate(view_s3, Direction.LEFT)
    view_s5 = simulate(view_s4, Direction.LEFT)

    assert view_s5.health == 100
    assert view_s5.length == 2

    view_s6 = simulate(view_s5, Direction.LEFT)

    assert view_s6.health == 0
