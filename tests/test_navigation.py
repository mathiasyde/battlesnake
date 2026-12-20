from battlesnake import Direction, Position, View
from battlesnake.health import Alive
from battlesnake.navigation import Node, pathfind, reconstruct


def test_pathfind_horizontal():
    view = View(turn=0, health=Alive(100), foods=[], body=[], opponents={})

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
    view = View(turn=0, health=Alive(100), foods=[], body=[], opponents={})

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
    view = View(turn=0, health=Alive(100), foods=[], body=[], opponents={"opponent": [Position(1, 0)]})

    node = pathfind(view, Position(0, 0), Position(2, 0))
    print(node)


def test_reconstruct():
    node = Node(
        position=Position(0, 0),
        direction=Direction.LEFT,
        parent=Node(
            position=Position(1, 0),
            direction=Direction.DOWN,
            parent=Node(position=Position(1, 1), direction=None),
        ),
    )

    path = list(reconstruct(node))

    assert len(path) == 2
    assert path == [Direction.LEFT, Direction.DOWN]


def test_obstruction():
    view = View(
        turn=0,
        health=Alive(100),
        foods=[Position(0, 0)],
        body=[Position(5, 5), Position(6, 5), Position(7, 5)],
        opponents={
            "opponent": [
                Position(2, 0),
                Position(2, 1),
                Position(2, 2),
                Position(1, 2),
                Position(0, 2),
            ]
        },
    )

    node = pathfind(view, view.head, view.foods[0])
    assert node == None
