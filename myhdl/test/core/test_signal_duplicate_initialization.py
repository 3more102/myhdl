"""Regression tests for explicit initialization of duplicated signals."""
import pytest
from myhdl import Signal, intbv, modbv, enum
from myhdl._simulator import _signals, _siglist


@pytest.mark.parametrize("initial, override, expected", [
    (intbv(5)[4:], 0, 0),
    (intbv(5)[4:], 3, 3),
    (intbv(-3, min=-8, max=8), -7, -7),
    (intbv(5)[4:], intbv(7)[8:], 7),
    (modbv(5)[4:], 18, 2),
    (False, True, True),
    (True, False, False),
    (17, 0, 0),
    (17, 23, 23),
])
def test_duplicate_explicit_value(initial, override, expected):
    sig = Signal(initial)
    pending_before = len(_siglist)
    dup = sig.duplicate(override)
    assert len(_siglist) == pending_before
    assert dup.val == expected
    assert dup._next == expected
    assert dup._init == expected
    assert type(dup.val) is type(sig.val)
    assert (len(dup), dup.min, dup.max) == (len(sig), sig.min, sig.max)
    assert sig.val == initial
    dup._update()
    assert dup.val == expected
    dup._clear()
    assert dup.val == expected


def test_duplicate_mutable_and_enum_values():
    signal = Signal([1, 2])
    override = [3, 4]
    dup = signal.duplicate(override)
    override[:] = [9]
    assert dup.val == [3, 4]
    dup._next[0] = 5
    assert dup.val == [3, 4]
    assert signal.val == [1, 2]
    dup._clear()
    assert dup.val == [3, 4]
    states = enum("IDLE", "BUSY")
    state = Signal(states.IDLE).duplicate(states.BUSY)
    assert state.val == state._next == state._init == states.BUSY


def test_duplicate_without_override_uses_current_not_pending_value():
    source = Signal(intbv(6)[4:])
    source.next = 8
    dup = source.duplicate()
    assert dup.val == dup._next == dup._init == 6
    dup.next = 12
    dup._update()
    assert source.val == 6 and source._next == 8
    assert dup.val == 12


@pytest.mark.parametrize("initial, override, exception", [
    (intbv(3)[4:], 16, ValueError),
    (intbv(3)[4:], -1, ValueError),
    (intbv(3)[4:], 1.5, TypeError),
    (True, 2, ValueError),
    (5, "5", TypeError),
    ([1], 2, TypeError),
])
def test_duplicate_rejects_incompatible_value(initial, override, exception):
    sig = Signal(initial)
    old_signals = tuple(_signals)
    with pytest.raises(exception):
        sig.duplicate(override)
    assert [id(s) for s in _signals] == [id(s) for s in old_signals]
    assert sig.val == sig._next == sig._init == initial
