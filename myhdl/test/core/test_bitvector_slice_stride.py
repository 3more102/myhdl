"""Reject noncontiguous slices rather than silently treating them as contiguous."""
import pytest
from myhdl import intbv, modbv


@pytest.mark.parametrize("cls", [intbv, modbv])
@pytest.mark.parametrize("step", [0, -1, 2, 3])
@pytest.mark.parametrize("write", [False, True])
def test_unsupported_slice_stride(cls, step, write):
    value = cls(0b10110101)[8:]
    selection = slice(7, 1, step)
    with pytest.raises(ValueError):
        if write:
            value[selection] = 0
        else:
            value[selection]
    assert int(value) == 0b10110101


@pytest.mark.parametrize("cls", [intbv, modbv])
def test_contiguous_slice_stride(cls):
    value = cls(0b10110101)[8:]
    assert int(value[7:1]) == int(value[7:1:1])
    value[7:1:1] = 0
    assert int(value) == 0b10000001
