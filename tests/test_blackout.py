from battlesnake import Position
from battlesnake.health import Alive
from blackout.arena import BlackoutArena


def test_blackout():
    arena = BlackoutArena()

    arena.turn=1
    arena.snakes={}

    arena.bodies={
        '0': [Position(0, 0)],
        '1': [Position(10, 0)],
    }

    arena.healths={'0': Alive(100), '1': Alive(100)}

    arena.foods = {
        Position(0, 1): 0,
        Position(10, 1): 0,
    }

    view = arena.make_view('0')
    assert len(view.foods) == 1
    assert len(view.opponents["1"]) == 0
