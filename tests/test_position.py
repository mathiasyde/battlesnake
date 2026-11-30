from itertools import product

import pytest

from battlesnake import Position

POSITIONS = [Position(x, y) for x, y in product(range(-2, 3), repeat=2)]
POSITION_PAIRS = list(product(POSITIONS, repeat=2))


def test_instantiation():
    assert Position(0, 0) is not None


def test_axes_addition():
    assert Position(1, 0) + Position(0, 1) == Position(1, 1)
    assert Position(1, 0) + Position(1, 0) == Position(2, 0)
    assert Position(0, 1) + Position(0, 1) == Position(0, 2)


def test_isinstance():
    assert isinstance(Position(0, 0), Position)


def test_iter():
    assert tuple(Position(1, 2)) == (1, 2)


def test_subtraction(a, b, expected):
    assert Position(0, 0) - Position(0, 0) == Position(0, 0)
    assert Position(3, 4) - Position(1, 2) == Position(2, 2)
    assert Position(0, 0) - Position(2, -3) == Position(-2, 3)
    assert Position(-1, -1) - Position(-1, -1) == Position(0, 0)


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (Position(1, 2), Position(4, 6), 7),
        (Position(0, 0), Position(0, 0), 0),
        (Position(-2, 3), Position(2, -3), 10),
    ],
)
def test_distance(a, b, expected):
    assert Position.distance(a, b) == expected


def test_equal_positions_have_equal_hashes():
    assert Position(2, 3) == Position(2, 3)
    assert hash(Position(2, 3)) == hash(Position(2, 3))
    assert Position(2, 3) in {Position(2, 3)}


@pytest.mark.parametrize(("a", "b"), POSITION_PAIRS)
def test_distance_is_symmetric(a, b):
    assert Position.distance(a, b) == Position.distance(b, a)


@pytest.mark.parametrize(("a", "b"), POSITION_PAIRS)
def test_addition_is_commutative(a, b):
    assert a + b == b + a


@pytest.mark.parametrize(("a", "b"), POSITION_PAIRS)
def test_subtraction_reverses_addition(a, b):
    assert (a + b) - b == a


@pytest.mark.parametrize("position", POSITIONS)
def test_distance_to_self_is_zero(position):
    assert Position.distance(Position(0, 0), Position(0, 0)) == 0
    assert Position.distance(Position(1, 1), Position(1, 1)) == 0
    assert Position.distance(Position(-1, -1), Position(-1, -1)) == 0
