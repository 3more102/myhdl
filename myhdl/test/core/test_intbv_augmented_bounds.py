"""Bound-rejected arithmetic must not corrupt aliases to a bitvector."""
import operator
import pytest
from myhdl import intbv, modbv


@pytest.mark.parametrize("op,start,arg", [
    (operator.iadd, 7, 1), (operator.isub, 0, 1),
    (operator.imul, 4, 2), (operator.ifloordiv, 3, -1),
    (operator.imod, 3, -2), (operator.ipow, 3, 2),
    (operator.iand, 1, 0), (operator.ior, 4, 8),
    (operator.ixor, 4, 8), (operator.ilshift, 4, 1),
    (operator.irshift, 2, 2),
])
def test_rejected_integer_operation_preserves_alias(op, start, arg):
    low = 1 if op in (operator.iand, operator.irshift) else 0
    value = intbv(start, min=low, max=8)
    alias = value
    with pytest.raises(ValueError):
        op(value, arg)
    assert int(alias) == start
    assert value is alias


@pytest.mark.parametrize("kind", [intbv, modbv])
def test_valid_operation_retains_identity(kind):
    value = kind(2, min=0, max=8)
    assert operator.iadd(value, 3) is value
    assert int(value) == 5


def test_modbv_wraps_instead_of_rolling_back():
    value = modbv(7, min=0, max=8)
    assert operator.iadd(value, 1) is value
    assert int(value) == 0
