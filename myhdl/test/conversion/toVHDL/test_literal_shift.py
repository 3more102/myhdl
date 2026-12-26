"""Regression for an integer literal shifted into a vector (issue #367)."""
from myhdl import Signal, StopSimulation, always, block, delay, instance, intbv, modbv


@block
def fixed_literal_shift():
    width = 16
    clk = Signal(bool(0))
    q = Signal(modbv(0)[width:])

    @always(clk.posedge)
    def logic():
        q.next = 1 << (width - 1)

    @instance
    def stimulus():
        clk.next = False
        yield delay(1)
        clk.next = True
        yield delay(1)
        assert q == 0x8000
        print(q)
        raise StopSimulation()

    return logic, stimulus


@block
def dynamic_literal_shift(signed):
    clk = Signal(bool(0))
    count = Signal(intbv(0)[4:])
    if signed:
        q = Signal(intbv(0, min=-32768, max=32768))
    else:
        q = Signal(modbv(0)[16:])

    @always(clk.posedge)
    def logic():
        q.next = 1 << count

    @instance
    def stimulus():
        clk.next = False
        for n in range(15):
            count.next = n
            yield delay(1)
            clk.next = True
            yield delay(1)
            print(q)
            clk.next = False
            yield delay(1)
        raise StopSimulation()

    return logic, stimulus


@block
def vector_shift_control():
    clk = Signal(bool(0))
    operand = Signal(intbv(3)[4:])
    count = Signal(intbv(0)[4:])
    q = Signal(modbv(0)[16:])

    @always(clk.posedge)
    def logic():
        q.next = operand << count

    @instance
    def stimulus():
        clk.next = False
        operand.next = 3
        for n in range(10):
            count.next = n
            yield delay(1)
            clk.next = True
            yield delay(1)
            print(q)
            clk.next = False
            yield delay(1)
        raise StopSimulation()

    return logic, stimulus


@block
def wide_literal_shift():
    clk = Signal(bool(0))
    q = Signal(modbv(0)[64:])

    @always(clk.posedge)
    def logic():
        q.next = 3 << 60

    @instance
    def stimulus():
        clk.next = False
        yield delay(1)
        clk.next = True
        yield delay(1)
        print(q)
        raise StopSimulation()

    return logic, stimulus


def test_fixed_literal_shift():
    assert fixed_literal_shift().verify_convert() == 0


def test_unsigned_dynamic_literal_shift():
    assert dynamic_literal_shift(False).verify_convert() == 0


def test_signed_dynamic_literal_shift():
    assert dynamic_literal_shift(True).verify_convert() == 0


def test_vector_shift_control():
    assert vector_shift_control().verify_convert() == 0


def test_wide_literal_shift():
    assert wide_literal_shift().verify_convert() == 0
