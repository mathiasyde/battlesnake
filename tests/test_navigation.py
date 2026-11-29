
from battlesnake import Direction, Position, View
from battlesnake.navigation import pathfind


def test_pathfind_horizontal():
    view = View(
        turn=0,
        health=100,

        foods = [],
        body=[],

        opponents = []
    )

    node = pathfind(view, Position(0, 0), Position(2, 0))

    assert node
    assert node.position == Position(2, 0)
    assert node.direction == Direction.RIGHT

    assert node.parent
    assert node.parent.position == Position(1, 0)
    assert node.parent.direction == Direction.RIGHT

    assert node.parent.parent
    assert node.parent.parent.position == Position(0, 0)
    assert node.parent.parent.direction == None

def test_pathfind_vertical():
    view = View(
        turn=0,
        health=100,

        foods = [],
        body=[],

        opponents = []
    )

    node = pathfind(view, Position(0, 0), Position(0, 2))

    assert node
    assert node.position == Position(0, 2)
    assert node.direction == Direction.UP

    assert node.parent
    assert node.parent.position == Position(0, 1)
    assert node.parent.direction == Direction.UP

    assert node.parent.parent
    assert node.parent.parent.position == Position(0, 0)
    assert node.parent.parent.direction == None

def test_pathfind_with_obstacle():
    view = View(
        turn=0,
        health=100,

        foods = [],
        body=[],

        opponents = [[Position(1, 0)]]
    )

    node = pathfind(view, Position(0, 0), Position(2, 0))
    print(node)
