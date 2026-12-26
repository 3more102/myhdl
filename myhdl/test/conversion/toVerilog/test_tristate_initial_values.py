"""Issue #288: procedural tristate drivers have a high-Z initial value."""
import shutil
import subprocess

import pytest
from myhdl import Signal, TristateSignal, always, always_comb, block, intbv, toVerilog


@block
def registered_tristate(clk, enable, data, bus, state):
    driver = bus.driver()
    value = Signal(intbv(5)[8:])

    @always_comb
    def read_state():
        state.next = value

    @always(clk.posedge)
    def drive():
        if enable:
            driver.next = data
        else:
            driver.next = None
        value.next = 7

    return drive, read_state


@pytest.mark.parametrize("width", [1, 8])
@pytest.mark.parametrize("initial_values", [False, True])
def test_tristate_initial_values(tmp_path, width, initial_values):
    if not shutil.which("iverilog") or not shutil.which("vvp"):
        pytest.skip("requires Icarus Verilog")
    clk = Signal(False)
    enable = Signal(False)
    if width == 1:
        data = Signal(False)
        bus = TristateSignal(False)
    else:
        data = Signal(intbv(0)[width:])
        bus = TristateSignal(intbv(0)[width:])
    state = Signal(intbv(5)[8:])
    dut = registered_tristate(clk, enable, data, bus, state)
    previous = toVerilog.initial_values
    try:
        dut.convert(hdl="Verilog", path=str(tmp_path), initial_values=initial_values)
    finally:
        toVerilog.initial_values = previous
    high_z = "%d'b%s" % (width, "z" * width)
    payload = "%d'h%x" % (width, 1 if width == 1 else 0xA5)
    initial_check = ""
    if initial_values:
        initial_check = """if (bus !== %s || state !== 8'd5)
            $fatal(1, "incorrect initial bus or ordinary register");""" % high_z
    bench = tmp_path / "native_tb.v"
    bench.write_text("""`timescale 1ns / 1ps
module native_tb;
    reg clk = 0;
    reg enable = 0;
    reg [%d:0] data = 0;
    wire [%d:0] bus;
    wire [7:0] state;
    registered_tristate dut(clk, enable, data, bus, state);
    initial begin
        #1;
        %s
        clk = 1;
        #1;
        if (bus !== %s || state !== 8'd7) $fatal(1, "release failed");
        clk = 0; enable = 1; data = %s;
        #1; clk = 1;
        #1;
        if (bus !== %s) $fatal(1, "drive failed");
        clk = 0; enable = 0;
        #1; clk = 1;
        #1;
        if (bus !== %s) $fatal(1, "second release failed");
        $display("PASS initial, drive, release");
        $finish;
    end
endmodule
""" % (width-1, width-1, initial_check, high_z, payload, payload, high_z))
    subprocess.run(["iverilog", "-g2012", "-s", "native_tb", "-o", "sim.vvp",
                    "registered_tristate.v", "native_tb.v"], cwd=tmp_path, check=True)
    result = subprocess.run(["vvp", "sim.vvp"], cwd=tmp_path,
                            text=True, capture_output=True)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "PASS initial, drive, release" in result.stdout
