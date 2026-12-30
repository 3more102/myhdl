from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from myhdl import Signal, intbv, block, always_comb


@block
def wire_chain(a, z):
    source = Signal(intbv(0)[8:])
    mid = Signal(intbv(0)[8:])
    source.assign(a)
    mid.assign(source)

    @always_comb
    def comb():
        z.next = mid ^ 0x55

    return comb


def convert_chain(hdl, folder):
    a, z = Signal(intbv(0)[8:]), Signal(intbv(0)[8:])
    wire_chain(a, z).convert(hdl=hdl, path=folder)
    suffix = ".v" if hdl == "Verilog" else ".vhd"
    return (Path(folder) / ("wire_chain" + suffix)).read_text()


class SignalAssignChainConversionTests(unittest.TestCase):
    def test_intermediate_declared_in_both_languages(self):
        for hdl in ("Verilog", "VHDL"):
            with self.subTest(hdl=hdl), tempfile.TemporaryDirectory() as folder:
                code = convert_chain(hdl, folder)
                if hdl == "Verilog":
                    self.assertIn("wire [7:0] source;", code)
                    self.assertIn("assign source = a;", code)
                    self.assertIn("assign mid = source;", code)
                else:
                    self.assertIn("signal source: unsigned(7 downto 0);", code)
                    self.assertIn("source <= a;", code)
                    self.assertIn("mid <= source;", code)

    @unittest.skipUnless(shutil.which("iverilog") and shutil.which("vvp"),
                         "Icarus Verilog is not installed")
    def test_native_simulation_preserves_multibit_source(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            code = convert_chain("Verilog", folder)
            testbench = """
module tb;
  reg [7:0] a;
  wire [7:0] z;
  wire_chain dut(a,z);
  integer i;
  initial begin
    for (i=0;i<256;i=i+1) begin
      a=i; #1;
      if (z !== (a ^ 8'h55)) $fatal(1,"a=%h z=%h",a,z);
    end
    $finish;
  end
endmodule
"""
            src = path / "tb.v"
            exe = path / "sim"
            src.write_text(code + testbench)
            subprocess.run(["iverilog", "-g2012", "-s", "tb", "-o", str(exe), str(src)], check=True)
            subprocess.run(["vvp", str(exe)], check=True)
