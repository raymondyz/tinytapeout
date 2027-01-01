import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer


class RegFileTB:
    def __init__(self, dut):
        self.dut = dut
        self.model = [0] * 4

    async def start(self):
        # slow clock so check_all fits before the next rising edge
        cocotb.start_soon(Clock(self.dut.clk, 100, unit="ns").start())
        self.dut.rst_n.value = 0
        self.dut.wr_enable.value = 0
        self.dut.dst_reg.value = 0
        self.dut.wr_data.value = 0
        self.dut.rs1.value = 0
        self.dut.rs2.value = 0
        await FallingEdge(self.dut.clk)
        self.dut.rst_n.value = 1

    async def check_reads(self, rs1, rs2):
        self.dut.rs1.value = rs1
        self.dut.rs2.value = rs2
        await Timer(1, unit="ns")
        assert int(self.dut.rs1_val.value) == self.model[rs1], f"rs1={rs1}, expected {self.model}"
        assert int(self.dut.rs2_val.value) == self.model[rs2], f"rs2={rs2}, expected {self.model}"

    async def check_all(self):
        for rs1 in range(4):
            for rs2 in range(4):
                await self.check_reads(rs1, rs2)

    async def write(self, reg, data, enable=1):
        self.dut.dst_reg.value = reg
        self.dut.wr_data.value = data
        self.dut.wr_enable.value = enable
        await self.check_reads(reg, reg)  # still the old value before the clock edge
        await FallingEdge(self.dut.clk)
        self.dut.wr_enable.value = 0
        if enable:
            self.model[reg] = data


@cocotb.test()
async def test_reset_clears_all(dut):
    tb = RegFileTB(dut)
    await tb.start()
    await tb.check_all()


@cocotb.test()
async def test_write_only_changes_one_register(dut):
    tb = RegFileTB(dut)
    await tb.start()
    for reg in range(4):
        for data in (0xFF, 0x00, 0xA5, 0x5A, 0x11 * (reg + 1)):
            await tb.write(reg, data)
            await tb.check_all()


@cocotb.test()
async def test_no_write_without_enable(dut):
    tb = RegFileTB(dut)
    await tb.start()
    for reg in range(4):
        await tb.write(reg, 0x40 + reg)
    for reg in range(4):
        await tb.write(reg, 0xFF, enable=0)
    await tb.check_all()


@cocotb.test()
async def test_reset_between_clock_edges(dut):
    tb = RegFileTB(dut)
    await tb.start()
    for reg in range(4):
        await tb.write(reg, 0xFF)
    dut.rst_n.value = 0  # async reset, so this has to work without a clock edge
    tb.model = [0] * 4
    await tb.check_all()


@cocotb.test()
async def test_random(dut):
    tb = RegFileTB(dut)
    await tb.start()
    rng = random.Random(1)
    for _ in range(2000):
        await tb.write(rng.randrange(4), rng.randrange(256), rng.randrange(2))
        await tb.check_reads(rng.randrange(4), rng.randrange(4))
    await tb.check_all()
