from battlesnake import Position
from battlesnake.health import Alive
from battlesnake.snake import Snake
from battlesnake.view import View
from blackout.arena import BlackoutArena
from blackout.snake import BlackoutSnake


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


def test_blackout_memory_tracks_body_growth_and_tail_movement():
    snake = BlackoutSnake(Snake())
    snake.reset(seed=0)

    def make_view(turn, body, foods=(), opponents=None):
        return View(
            turn=turn,
            health=Alive(100),
            body=body,
            foods=list(foods),
            opponents=opponents or {},
        )

    initial_body = [Position(5, 5), Position(4, 5), Position(3, 5)]
    snake.remember_view(make_view(0, initial_body))
    assert snake.construct_body() == initial_body

    # Eating causes the tail to remain for one turn.
    snake.food_consumed = 1
    grown_body = [Position(6, 5), Position(5, 5), Position(4, 5), Position(3, 5)]
    snake.remember_view(make_view(1, grown_body))
    assert snake.construct_body() == grown_body

    # Without another food, the tail advances and the old tail becomes stale.
    next_body = [Position(7, 5), Position(6, 5), Position(5, 5), Position(4, 5)]
    snake.remember_view(make_view(2, next_body))
    assert snake.construct_body() == next_body
    assert Position(3, 5) not in snake.construct_body()


def test_blackout_memory_forgets_visible_food_and_ages_opponents():
    snake = BlackoutSnake(Snake())
    snake.reset(seed=0)
    near_food = Position(1, 0)
    distant_food = Position(20, 20)
    opponent_segment = Position(2, 0)

    snake.remember_view(
        View(
            turn=0,
            health=Alive(100),
            body=[Position(0, 0), Position(0, 1), Position(0, 2)],
            foods=[near_food, distant_food],
            opponents={"rival": [opponent_segment]},
        )
    )
    assert near_food in snake.remembered_foods
    assert distant_food in snake.remembered_foods
    assert opponent_segment in snake.remembered_opponents["rival"]

    # A missing food inside visibility is known to have been eaten, while
    # unseen food and an unseen opponent remain remembered temporarily.
    snake.remember_view(
        View(
            turn=1,
            health=Alive(100),
            body=[Position(1, 0), Position(0, 0), Position(0, 1)],
            foods=[],
            opponents={},
        )
    )
    assert near_food not in snake.remembered_foods
    assert distant_food in snake.remembered_foods
    assert opponent_segment in snake.remembered_opponents["rival"]

    # Opponent positions expire at the configured memory limit.
    snake.remember_view(
        View(
            turn=snake.opponent_memory_limit,
            health=Alive(100),
            body=[Position(1, 0), Position(0, 0), Position(0, 1)],
            foods=[],
            opponents={},
        )
    )
    assert opponent_segment not in snake.remembered_opponents["rival"]


def test_blackout_constructed_view_keeps_unseen_food_and_opponents():
    snake = BlackoutSnake(Snake())
    snake.reset(seed=0)
    head = Position(5, 5)
    remembered_food = Position(10, 5)
    remembered_opponent = Position(10, 4)
    snake.remember_view(
        View(0, Alive(100), [head, Position(4, 5), Position(3, 5)],
             [remembered_food], {"rival": [remembered_opponent]})
    )

    current = View(1, Alive(100), [Position(6, 5), head, Position(4, 5)], [], {})
    constructed = snake.construct_view(current)
    assert remembered_food in constructed.foods
    assert remembered_opponent in constructed.opponents["rival"]


def test_blackout_request_parses_partial_board():
    request = {
        "turn": 4,
        "board": {
            "width": 11, "height": 11,
            "food": [{"x": 3, "y": 4}],

            "snakes": [],
        },
        "you": {
            "id": "me", "health": 61,
            "body": [{"x": 2, "y": 4}],
        },
    }
    view = View.from_request(request)
    assert view.health.amount == 61
    assert view.foods == [Position(3, 4)]

