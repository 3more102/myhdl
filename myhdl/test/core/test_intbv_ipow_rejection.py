"""A rejected nonintegral power must not replace the integer bit-vector."""
import pytest

from myhdl import intbv, modbv


@pytest.mark.parametrize("cls", [intbv, modbv])
@pytest.mark.parametrize("exponent", [-1, intbv(-2), 0.5, 2 + 0j])
def test_ipow_rejects_without_mutation(cls, exponent):
    value = cls(3)[8:]
    alias = value
    with pytest.raises(ValueError, match="value should be integer"):
        value **= exponent
    assert value is alias
    assert value == 3
    assert len(value) == 8 and value.min == 0 and value.max == 256
    assert value[2:0] == 3
    value += 2
    assert value == 5


@pytest.mark.parametrize("cls", [intbv, modbv])
@pytest.mark.parametrize("exponent", [0, 1, 2, intbv(3)])
def test_integral_ipow_preserves_identity(cls, exponent):
    value = cls(3)[8:]
    alias = value
    value **= exponent
    assert value is alias
    assert value == 3 ** int(exponent)
    assert len(value) == 8 and value.min == 0 and value.max == 256


def test_modular_power_wraps():
    value = modbv(5)[4:]
    value **= 3
    assert value == 13
