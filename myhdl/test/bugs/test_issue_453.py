import shutil
import subprocess

import pytest

from myhdl import Signal, always_comb, block, intbv


@block
def shadow_mux(data, select, result):
    halves = [data(8, 4), data(4, 0)]

    @always_comb
    def logic():
        result.next = halves[int(select)]

    return logic


@pytest.mark.skipif(not shutil.which("iverilog") or not shutil.which("vvp"),
                    reason="requires Icarus Verilog")
def test_verilog_shadow_slice_list_tracks_input(tmp_path):
    shadow_mux(Signal(intbv(0)[8:]), Signal(bool(0)), Signal(intbv(0)[4:])).convert(
        hdl="Verilog", path=str(tmp_path), testbench=False
    )

    (tmp_path / "tb.v").write_text("""`timescale 1ns/1ns
module tb;
    reg [7:0] data;
    reg select;
    wire [3:0] result;
    shadow_mux dut(data, select, result);
    initial begin
        data = 8'ha5; select = 0; #1;
        if (result !== 4'ha) $fatal(1, "high nibble");
        select = 1; #1;
        if (result !== 4'h5) $fatal(1, "low nibble");
        data = 8'h3c; #1;
        if (result !== 4'hc) $fatal(1, "updated low nibble");
        select = 0; #1;
        if (result !== 4'h3) $fatal(1, "updated high nibble");
    end
endmodule
""")
    subprocess.run(["iverilog", "-g2012", "-s", "tb", "-o", "sim", "tb.v",
                    "shadow_mux.v"], cwd=tmp_path, check=True)
    subprocess.run(["vvp", "sim"], cwd=tmp_path, check=True)
