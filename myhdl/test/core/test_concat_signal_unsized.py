"""Reject undefined-width operands before constructing a shadow signal."""

import pytest

from myhdl import ConcatSignal, Signal, intbv, modbv


@pytest.mark.parametrize("make", [
    lambda: intbv(3),
    lambda: modbv(3),
    lambda: Signal(intbv(3)),
    lambda: Signal(modbv(3)),
])
@pytest.mark.parametrize("position", [0, 1, 2])
def test_unsized_operand_is_rejected(make, position):
    args = [intbv(2)[3:], Signal(bool(1))]
    args.insert(position, make())
    with pytest.raises(TypeError, match="defined bit width"):
        ConcatSignal(*args)


def test_sized_constant_and_signal():
    shadow = ConcatSignal(intbv(2)[3:], Signal(bool(1)), "01")
    assert len(shadow) == 6
    assert int(shadow) == 21
