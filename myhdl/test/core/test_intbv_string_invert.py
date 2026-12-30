import unittest
from myhdl import intbv

class StringInvertTests(unittest.TestCase):
    def test_no_lower_bound(self):
        for bits in ('0', '1', '0001', '1010', '1111'):
            for upper in (None, 32):
                with self.subTest(bits=bits, upper=upper):
                    operand = intbv(bits, max=upper)
                    self.assertEqual(int(~operand), ~int(bits, 2))
                    self.assertEqual(operand.min, None)

    def test_explicit_unsigned_bound(self):
        for bits in ('0', '1', '0001', '1010', '1111'):
            value=intbv(bits, min=0, max=1 << len(bits))
            self.assertEqual(int(~value), int(bits, 2) ^ ((1 << len(bits)) - 1))

    def test_unbounded_integer(self):
        for n in (-8, -1, 0, 1, 8):
            self.assertEqual(int(~intbv(n)), ~n)
