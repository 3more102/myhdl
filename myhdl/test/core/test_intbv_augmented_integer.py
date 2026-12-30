from decimal import Decimal
from fractions import Fraction
import operator

import pytest

from myhdl import intbv, modbv


OPERATIONS = [operator.iadd, operator.isub, operator.imul,
              operator.ifloordiv, operator.imod]


@pytest.mark.parametrize("klass", [intbv, modbv])
@pytest.mark.parametrize("op", OPERATIONS)
@pytest.mark.parametrize("operand", [2.5, 2.0, Decimal("2"), Fraction(3, 2)])
def test_augmented_noninteger_result_leaves_integer_intact(klass, op, operand):
    value = klass(7)[8:]
    expected = op(7, operand)
    if isinstance(expected, int):
        # Fraction's floor division, for example, returns a genuine int.
        assert op(value, operand) is value
        assert int(value) == expected
    else:
        with pytest.raises(ValueError):
            op(value, operand)
        assert int(value) == 7
    assert isinstance(value._val, int)
    assert value[0] == bool(int(value) & 1)
    assert len(value) == 8


@pytest.mark.parametrize("klass", [intbv, modbv])
@pytest.mark.parametrize("op", OPERATIONS)
def test_augmented_integer_result_retains_identity_and_width(klass, op):
    value = klass(7)[8:]
    assert op(value, intbv(2)) is value
    assert isinstance(value._val, int)
    assert int(value) == op(7, 2)
    assert len(value) == 8
