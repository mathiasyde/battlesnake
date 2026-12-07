from battlesnake import Arena, Position


def test_blackout():
    arena = Arena()

    arena.turn=0
    arena.snakes={}

    arena.bodies={
        '0': [Position(0, 0)],
        '1': [Position(10, 0)],
    }

    arena.healths={'0': 100, '1': 100}

    arena.foods=[
        Position(0, 1),
        Position(10, 1),
    ]

    view = arena.make_blackout_view('0')
    assert len(view.foods) == 1
    assert len(view.opponents[0]) == 0
