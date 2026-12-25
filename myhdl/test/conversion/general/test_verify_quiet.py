"""Regression tests for assertion-only conversion verification (#409)."""
import shutil
from pathlib import Path
from unittest.mock import patch

import pytest
from myhdl import block, instance, delay, StopSimulation
from myhdl.conversion import verify
from myhdl.conversion import _verify


@block
def quiet_bench():
    @instance
    def stimulus():
        yield delay(1)
        raise StopSimulation
    return stimulus


@pytest.mark.parametrize("simulator", ["iverilog", "ghdl"])
@pytest.mark.parametrize("injection", ["none", "unexpected_output", "failure"])
def test_quiet_verify_runs_hdl(simulator, injection, tmp_path, monkeypatch):
    if shutil.which(simulator) is None:
        pytest.skip("native simulator unavailable")
    if simulator == "iverilog" and shutil.which("vvp") is None:
        pytest.skip("vvp unavailable")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(verify, "simulator", simulator)
    original_call = _verify.subprocess.call
    calls = []

    def call(cmd, *args, **kwargs):
        calls.append(cmd)
        if cmd.startswith("iverilog -o") and injection != "none":
            file = Path("quiet_bench.v")
            source = file.read_text()
            statement = ('$display("unexpected output");' if injection == "unexpected_output"
                         else '$fatal(1, "unexpected failure");')
            assert "$finish;" in source
            file.write_text(source.replace("$finish;", statement + "\n    $finish;"))
        elif cmd.startswith("ghdl -a") and injection != "none":
            file = Path("quiet_bench.vhd")
            source = file.read_text()
            stop = 'assert False report "End of Simulation" severity Failure;'
            statement = ('report "unexpected output" severity Note;'
                         if injection == "unexpected_output"
                         else 'assert False report "unexpected failure" severity Failure;')
            assert stop in source
            file.write_text(source.replace(stop, statement + "\n    " + stop))
        return original_call(cmd, *args, **kwargs)

    with patch.object(_verify.subprocess, "call", side_effect=call):
        result = quiet_bench().verify_convert()

    assert any(cmd.startswith(("vvp ", "ghdl -r ")) for cmd in calls)
    assert result == 0 if injection == "none" else result != 0


def test_quiet_output_does_not_accept_failed_process():
    assert not _verify._quiet_simulation_succeeded("iverilog", "quiet_bench", 7, [])
    assert not _verify._quiet_simulation_succeeded(
        "iverilog", "quiet_bench", 7,
        ["quiet_bench.v:20: $finish called at 100 (10ps)\n"]
    )
