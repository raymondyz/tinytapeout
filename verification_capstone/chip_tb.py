# used by test_chip and test_issues: talks to the finished chip only through its pins

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer
from cpu import run_model
from spi_master import SpiMaster

CLK_NS = 20  # 50 MHz
CS_N, MOSI, MISO, SCLK = 0, 1, 2, 3


class ChipTB:
    def __init__(self, dut, ratio=16):
        self.dut = dut
        self.regs = [0] * 4
        self.spi = SpiMaster(self.set_pins, lambda: dut.uio_out.value[MISO], half_ns=CLK_NS * ratio / 2)

    def set_pins(self, cs_n, sclk, mosi):
        self.dut.uio_in.value = (cs_n << CS_N) | (sclk << SCLK) | (mosi << MOSI)

    async def start(self):
        cocotb.start_soon(Clock(self.dut.clk, CLK_NS, unit="ns").start())
        self.dut.ena.value = 1
        self.dut.ui_in.value = 0
        await self.reset()

    async def reset(self):
        self.set_pins(1, 0, 0)
        self.dut.rst_n.value = 0
        for _ in range(3):
            await FallingEdge(self.dut.clk)
        self.dut.rst_n.value = 1
        self.regs = [0] * 4
        await Timer(3 * CLK_NS * 1000 + 1, unit="ps")  # so our edges never land exactly on a clock edge

    async def run(self, program, dummy=0x00):
        """Load 4 instructions, read R0-R3 back, compare with the model."""
        self.regs = run_model(self.regs, program)
        await self.spi.select()
        for insn in program:
            await self.spi.byte(insn)
        got = [await self.spi.byte(dummy) for _ in range(4)]
        await self.spi.deselect()
        want = [f"{value:08b}" for value in self.regs]
        assert got == want, f"program {bytes(program).hex(' ')}: read back {got}, expected {want}"
