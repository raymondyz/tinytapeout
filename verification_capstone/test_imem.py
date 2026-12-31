import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer


async def write(dut, address, data, enable=1):
    dut.pc.value = address
    dut.data.value = data
    dut.enable.value = enable
    await FallingEdge(dut.clk)
    dut.enable.value = 0


async def check(dut, model):
    for address, data in enumerate(model):
        dut.pc.value = address
        await Timer(1, unit="ns")
        assert int(dut.instruction.value) == data, f"address {address}, expected {model}"


async def fill(dut):
    cocotb.start_soon(Clock(dut.clk, 20, unit="ns").start())
    dut.enable.value = 0
    await FallingEdge(dut.clk)
    model = [0x11, 0x22, 0x44, 0x88]
    for address, data in enumerate(model):
        await write(dut, address, data)
    return model


@cocotb.test()
async def test_write_and_read_back(dut):
    model = await fill(dut)
    await check(dut, model)


@cocotb.test()
async def test_no_write_without_enable(dut):
    model = await fill(dut)
    for address in range(4):
        await write(dut, address, 0xFF, enable=0)
    await check(dut, model)


@cocotb.test()
async def test_random(dut):
    model = await fill(dut)
    rng = random.Random(3)
    for _ in range(500):
        address, data, enable = rng.randrange(4), rng.randrange(256), rng.randrange(2)
        await write(dut, address, data, enable)
        if enable:
            model[address] = data
        await check(dut, model)
