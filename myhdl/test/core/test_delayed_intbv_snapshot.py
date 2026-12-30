import unittest

from myhdl import Signal, intbv, modbv, delay, instance, Simulation, now


def record_waveform(factory, transitions, delay_ticks, finish):
    signal = Signal(factory(0), delay=delay_ticks)
    events = []

    @instance
    def stimulus():
        previous = 0
        for time, value in transitions:
            yield delay(time - previous)
            signal.next = value
            previous = time
        yield delay(finish - previous)

    @instance
    def monitor():
        while True:
            yield signal
            events.append((now(), int(signal)))

    Simulation(stimulus, monitor).run(quiet=1)
    return events


class DelayedIntbvSnapshotTC(unittest.TestCase):
    def test_short_pulse_is_cancelled_and_replacement_delayed(self):
        for factory in (lambda v: intbv(v)[4:], lambda v: modbv(v)[4:]):
            with self.subTest(factory=factory):
                self.assertEqual(record_waveform(factory, [(0, 1), (3, 2)], 5, 12),
                                 [(8, 2)])

    def test_repeating_value_does_not_restart_delay(self):
        self.assertEqual(record_waveform(lambda v: intbv(v)[4:],
                                         [(0, 3), (2, 3), (4, 3), (6, 5)], 5, 14),
                         [(5, 3), (11, 5)])

    def test_integer_control(self):
        self.assertEqual(record_waveform(int, [(0, 1), (3, 2)], 5, 12),
                         [(8, 2)])
