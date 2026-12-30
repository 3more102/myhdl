"""Regression for bounded Signal.next assignment and simulation scheduling."""
import pytest

from myhdl import Signal, Simulation, delay, intbv, modbv


@pytest.mark.parametrize("lo,hi,initial,pending,rejected", [
    (0, 8, 1, 4, 8), (0, 8, 1, 4, -1),
    (-4, 4, -2, 3, 4), (-4, 4, -2, 3, -5),
    (2, 11, 3, 9, 11), (2, 11, 3, 9, 1),
])
@pytest.mark.parametrize("delay_ticks", [None, 3])
def test_invalid_assignment_keeps_pending_signal(lo, hi, initial, pending,
                                                 rejected, delay_ticks):
    signal = Signal(intbv(initial, min=lo, max=hi), delay=delay_ticks)
    pending_ref = signal.next
    observed = []

    def stimulus():
        signal.next = pending
        try:
            signal.next = intbv(rejected)
        except ValueError:
            observed.append("rejected")
        observed.append(int(signal.val))
        observed.append(int(pending_ref))
        yield delay(5)
        observed.append(int(signal.val))

    Simulation(stimulus()).run(quiet=1)
    assert observed == ["rejected", initial, pending, pending]


def test_modbv_signal_assignment_wraps():
    signal = Signal(modbv(3, min=2, max=9))
    observed = []

    def stimulus():
        signal.next = 11
        observed.append(int(signal.next))
        yield delay(1)
        observed.append(int(signal.val))

    Simulation(stimulus()).run(quiet=1)
    assert observed == [4, 4]
