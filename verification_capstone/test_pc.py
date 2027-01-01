import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer


async def start(dut):
    cocotb.start_soon(Clock(dut.clk, 20, unit="ns").start())
    dut.enable.value = 0
    dut.rst_n.value = 0
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1


@cocotb.test()
async def test_counts_holds_and_wraps(dut):
    await start(dut)
    assert int(dut.pc_out.value) == 0
    rng = random.Random(2)
    count, enables = 0, [1] * 9 + [0] * 3 + [rng.randrange(2) for _ in range(500)]
    for enable in enables:
        dut.enable.value = enable
        await FallingEdge(dut.clk)
        count = (count + enable) % 4
        assert int(dut.pc_out.value) == count


@cocotb.test()
async def test_reset_from_every_value(dut):
    await start(dut)
    for value in range(1, 4):
        dut.enable.value = 1
        for _ in range(value):
            await FallingEdge(dut.clk)
        assert int(dut.pc_out.value) == value
        dut.rst_n.value = 0  # async, no clock edge needed
        await Timer(1, unit="ns")
        assert int(dut.pc_out.value) == 0
        await FallingEdge(dut.clk)
        assert int(dut.pc_out.value) == 0  # reset wins over enable
        dut.rst_n.value = 1
