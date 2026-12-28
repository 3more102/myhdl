"""Native Python formatting of MyHDL values (issue #202).

Explicit format specs operate on underlying values. Empty specs retain
MyHDL's existing string representation, including signal names.
These are Python simulation tests, not HDL print conversion tests.
"""
import pytest

from myhdl import Signal, Simulation, block, delay, instance, intbv, modbv


@block
def changing_signal(observations):
    value = Signal(intbv(0, min=-8, max=8))

    @instance
    def stimulus():
        for num in [-8, -1, 0, 7]:
            value.next = num
            yield delay(1)
            observations.append((format(value, '+05d'), str(value)))

    return stimulus


def test_intbv_explicit_specs():
    for num in range(-128, 128):
        value = intbv(num, min=-128, max=128)
        for spec in ('d', '+06d', '#010x', 'X', '08b', '>7', ',d', '0=+5d'):
            assert format(value, spec) == format(num, spec)


def test_modbv_and_unsigned_values():
    for num in range(256):
        for value in (intbv(num)[8:], modbv(num)[8:]):
            for spec in ('04x', '#010b', '03d', '^11'):
                assert format(value, spec) == format(num, spec)


def test_signal_integer_types():
    for num in (-5, 0, 7, 127):
        for payload in (num, intbv(num), modbv(num)):
            value = Signal(payload)
            for spec in ('d', '+06d', '#010x', 'b', 'X', '08b', '>6'):
                assert format(value, spec) == format(num, spec)


def test_signal_bool_and_nonnumeric():
    for payload, specs in ((True, ('d', 'b', '>5')), (False, ('d', '04x')),
                           (1.25, ('.2f', '8.1e')), ('ab', ('>7', '^7'))):
        for spec in specs:
            assert format(Signal(payload), spec) == format(payload, spec)


def test_empty_spec_preserves_myhdl_string():
    values = (intbv(10), intbv(10)[16:], intbv(-2, min=-8, max=8),
              modbv(10)[16:], Signal(intbv(10)[16:]), Signal(True), Signal('ab'))
    expected = ('a', '000a', 'e', '000a', '000a', 'True', 'ab')
    for value, representation in zip(values, expected):
        assert str(value) == representation
        assert format(value, '') == representation
        assert '{}'.format(value) == representation
        assert '{!s:>10}'.format(value) == format(representation, '>10')
        assert '{!r}'.format(value) == repr(value)
    named = Signal(intbv(10)[16:])
    named._name = 'counter'
    assert str(named) == 'counter'
    assert format(named, '') == 'counter'


def test_named_explicit_format_uses_value():
    named = Signal(intbv(10)[16:])
    named._name = 'counter'
    assert format(named, '04x') == '000a'
    assert f'{named:04d}' == '0010'


def test_invalid_spec_reports_underlying_error():
    for value in (intbv(2), modbv(2), Signal(intbv(2)), Signal(2)):
        with pytest.raises(ValueError):
            format(value, 'not-a-format')
    with pytest.raises(TypeError):
        format(Signal(None), '>8')


def test_simulation_observes_current_signed_value():
    observations = []
    sim = Simulation(changing_signal(observations))
    sim.run(quiet=1)
    assert observations == [(format(n, '+05d'), h) for n, h in
                            ((-8, '8'), (-1, 'f'), (0, '0'), (7, '7'))]
