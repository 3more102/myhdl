"""Rejected nested Simulation construction must not reset the running clock."""
import unittest
from myhdl import Simulation, SimulationError, delay, now


class TestSimulationConstructorPreservation(unittest.TestCase):
    def test_rejected_second_simulation_while_suspended(self):
        trace = []

        def clock():
            for _ in range(5):
                yield delay(3)
                trace.append(now())

        sim = Simulation(clock())
        try:
            self.assertEqual(sim.run(4, quiet=1), 1)
            self.assertEqual(now(), 4)
            with self.assertRaises(SimulationError):
                Simulation()
            self.assertEqual(now(), 4)
            self.assertEqual(sim.run(4, quiet=1), 1)
            self.assertEqual(now(), 8)
            self.assertEqual(trace, [3, 6])
            self.assertEqual(sim.run(quiet=1), 0)
            self.assertEqual(trace, [3, 6, 9, 12, 15])
        finally:
            if not sim._finished:
                sim.quit()

    def test_rejected_second_simulation_inside_running_generator(self):
        seen = []

        def nested():
            yield delay(100)

        def original():
            yield delay(7)
            seen.append(now())
            with self.assertRaises(SimulationError):
                Simulation(nested())
            seen.append(now())
            yield delay(3)
            seen.append(now())

        sim = Simulation(original())
        sim.run(quiet=1)
        self.assertEqual(seen, [7, 7, 10])

    def test_fresh_simulation_starts_at_zero(self):
        for _ in range(2):
            trace = []

            def original():
                trace.append(now())
                yield delay(5)
                trace.append(now())

            Simulation(original()).run(quiet=1)
            self.assertEqual(trace, [0, 5])


if __name__ == '__main__':
    unittest.main()
