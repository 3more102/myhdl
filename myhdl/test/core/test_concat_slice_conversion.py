from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from myhdl import Signal, intbv, ConcatSignal, block, always_comb


@block
def concat_slice(a, b, selected, flagout):
    pair = ConcatSignal(a, b)
    piece = pair(5, 1)
    one = pair(3)

    @always_comb
    def comb():
        selected.next = piece
        flagout.next = one

    return comb


class ConcatSliceConversionTests(unittest.TestCase):
    def test_conversion(self):
        for hdl, suffix, expected in (
            ("Verilog", ".v", (
                "assign pair[6-1:3] = a;",
                "assign pair[3-1:0] = b;",
                "assign selected = pair[5-1:1];",
                "assign flagout = pair[3];",
            )),
            ("VHDL", ".vhd", (
                "pair(6-1 downto 3) <= a;",
                "pair(3-1 downto 0) <= b;",
                "selected <= pair(5-1 downto 1);",
                "flagout <= pair(3);",
            )),
        ):
            with self.subTest(hdl=hdl), TemporaryDirectory() as d:
                ports = (Signal(intbv(0)[3:]), Signal(intbv(0)[3:]),
                         Signal(intbv(0)[4:]), Signal(False))
                concat_slice(*ports).convert(hdl=hdl, path=d)
                content = (Path(d) / ("concat_slice" + suffix)).read_text()
                for line in expected:
                    self.assertIn(line, content)
                self.assertNotIn("assign pair = ", content)
                self.assertNotIn("pair <= to_unsigned(", content)
