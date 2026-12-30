"""Verilog conversion keeps binary string constructor value and width."""
import os
import subprocess
import tempfile
import unittest

from myhdl import block, always_comb, Signal, intbv, modbv, concat


@block
def string_bitvector_design(a, x, y, z):
    @always_comb
    def logic():
        x.next = a ^ intbv("10_1")
        y.next = a ^ modbv("11_0")
        z.next = concat(intbv("0_101"), a)
    return logic


class StringBitvectorVerilogTest(unittest.TestCase):
    def test_simulated_conversion(self):
        with tempfile.TemporaryDirectory() as folder:
            a = Signal(intbv(0)[8:])
            x = Signal(intbv(0)[8:])
            y = Signal(intbv(0)[8:])
            z = Signal(intbv(0)[12:])
            string_bitvector_design(a, x, y, z).convert(
                hdl="Verilog", path=folder, name="dut")
            # The expected values use the same literal constructors through
            # the Python public API, and compare all possible input bytes.
            with open(os.path.join(folder, 'tb.v'), 'w') as stream:
                stream.write("""
module tb;
reg [7:0] a;
wire [7:0] x,y;
wire [11:0] z;
dut d(a,x,y,z);
integer i;
initial begin
  for (i=0;i<256;i=i+1) begin
    a=i; #1; $display("%0d %0d %0d %0d",a,x,y,z);
  end
end
endmodule
""")
            binary = os.path.join(folder, 'sim')
            compile_result = subprocess.run(
                ['iverilog', '-g2012', '-s', 'tb', '-o', binary,
                 os.path.join(folder, 'dut.v'), os.path.join(folder, 'tb.v')],
                capture_output=True, text=True)
            self.assertEqual(compile_result.returncode, 0, compile_result.stderr)
            output = subprocess.run(['vvp', binary], check=True,
                                    capture_output=True, text=True).stdout
            expected = [(i, i ^ int(intbv("10_1")), i ^ int(modbv("11_0")),
                         int(concat(intbv("0_101"), intbv(i)[8:])))
                        for i in range(256)]
            self.assertEqual([tuple(map(int,line.split())) for line in
                              output.splitlines() if line.strip()], expected)
