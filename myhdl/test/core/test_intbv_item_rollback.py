import pytest

from myhdl import intbv, modbv


@pytest.mark.parametrize("initial,lo,hi,key,replacement", [
    (2, 0, 5, 2, 1),
    (4, 2, 7, 2, 0),
    (1, 0, 5, slice(3, 0), 7),
    (-2, -3, 4, slice(3, 0), 4),
    (2, 0, 5, slice(None, 1), 3),
    (4, 2, 8, slice(None, 1), 0),
])
def test_rejected_assignment_preserves_value(initial, lo, hi, key, replacement):
    value = intbv(initial, min=lo, max=hi)
    before = (int(value), len(value), value.min, value.max)
    with pytest.raises(ValueError):
        value[key] = replacement
    assert (int(value), len(value), value.min, value.max) == before


def test_successful_slice_assignment_and_modular_wrapping():
    value = intbv(2, min=0, max=5)
    value[2:0] = 3
    assert int(value) == 3
    value[1] = 0
    assert int(value) == 1
    modular = modbv(2, min=0, max=5)
    modular[3:0] = 7
    assert int(modular) == 2
    modular[2] = 1
    assert int(modular) == 1
