import pytest

from myhdl import enum


@pytest.mark.parametrize("kwargs", [
    {"enconding": "one_hot"}, {"Encoding": "one_cold"},
    {"encoding": "binary", "width": 12}, {"encodng": "binary"},
])
def test_unknown_enum_keyword_is_not_silently_ignored(kwargs):
    with pytest.raises(TypeError):
        enum("IDLE", "RUN", "DONE", **kwargs)


@pytest.mark.parametrize("kwargs, expected", [
    ({}, [0, 1, 2]), ({"encoding": None}, [0, 1, 2]),
    ({"encoding": "binary"}, [0, 1, 2]),
    ({"encoding": "one_hot"}, [1, 2, 4]),
    ({"encoding": "one_cold"}, [6, 5, 3]),
])
def test_documented_enum_encoding_is_preserved(kwargs, expected):
    states = enum("IDLE", "RUN", "DONE", **kwargs)
    assert [int(s) for s in (states.IDLE, states.RUN, states.DONE)] == expected
