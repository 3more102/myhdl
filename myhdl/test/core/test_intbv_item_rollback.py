"""Ensure failed bounded assignment does not change the existing intbv."""
import pytest
from myhdl import intbv, modbv


@pytest.mark.parametrize("key,value,initial,bounds", [
    (2, 1, 3, (0, 5)),
    (1, 0, 3, (2, 6)),
    (slice(3, 1), 3, 2, (0, 5)),
    (slice(3, 0), 0, 3, (2, 6)),
    (slice(None, 2), 2, 3, (0, 6)),
    (slice(None, 1), -3, -2, (-4, 4)),
    (slice(4, 1), -4, 0, (-4, 8)),
])
def test_bound_error_preserves_object(key, value, initial, bounds):
    a = intbv(initial, min=bounds[0], max=bounds[1])
    original_width = len(a)
    with pytest.raises(ValueError):
        a[key] = value
    assert int(a) == initial
    assert a.min == bounds[0] and a.max == bounds[1]
    assert len(a) == original_width


@pytest.mark.parametrize("key,value,expected", [
    (2, 1, 2),
    (1, 0, 1),
    (slice(3, 1), 3, 2),
    (slice(None, 1), 4, 4),
])
def test_modbv_still_wraps(key, value, expected):
    a = modbv(3, min=0, max=5)
    a[key] = value
    assert int(a) == expected


def test_rejected_assignment_keeps_later_valid_operations_working():
    a = intbv(2, min=0, max=5)
    with pytest.raises(ValueError):
        a[2] = 1
    a[0] = 1
    assert int(a) == 3
