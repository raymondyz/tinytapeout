# the spi slave by itself, with the master on its own unrelated clock

import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer
from spi_master import SpiMaster

CLK_NS = 20  # 50 MHz


class SpiTB:
    def __init__(self, dut, ratio=16):
        self.dut = dut
        self.received = []  # every byte the slave reported with rx_valid
        self.replies = []  # what the slave should send next
        self.spi = SpiMaster(self.set_pins, lambda: dut.miso.value, half_ns=CLK_NS * ratio / 2)

    def set_pins(self, cs_n, sclk, mosi):
        self.dut.cs_n.value = cs_n
        self.dut.sclk.value = sclk
        self.dut.mosi.value = mosi

    async def start(self):
        cocotb.start_soon(Clock(self.dut.clk, CLK_NS, unit="ns").start())
        self.set_pins(1, 0, 0)
        self.dut.tx_byte.value = 0
        self.dut.rst_n.value = 0
        for _ in range(3):
            await FallingEdge(self.dut.clk)
        self.dut.rst_n.value = 1
        cocotb.start_soon(self.watch())
        for _ in range(3):
            await FallingEdge(self.dut.clk)
        await Timer(1, unit="ps")  # so our edges never land exactly on a clock edge

    # rx_valid has to be high for one cycle per byte, so just count every cycle its high
    async def watch(self):
        while True:
            await FallingEdge(self.dut.clk)
            if int(self.dut.rx_valid.value):
                self.received.append(int(self.dut.rx_byte.value))
                if self.replies:
                    self.dut.tx_byte.value = self.replies.pop(0)

    async def exchange(self, sent, replies):
        """Full duplex: send bytes and check what comes back at the same time."""
        self.received.clear()
        self.dut.tx_byte.value = replies[0]
        self.replies = list(replies[1:])
        await self.spi.select()
        got = [await self.spi.byte(value) for value in sent]
        await self.spi.deselect()
        assert self.received == list(sent), f"slave got {self.received}, master sent {list(sent)}"
        assert got == [f"{value:08b}" for value in replies], f"master got {got}, expected {replies}"


@cocotb.test()
async def test_one_byte_each_way(dut):
    tb = SpiTB(dut)
    await tb.start()
    # not palindromes, so sending lsb first would get caught
    await tb.exchange([0xC5], [0x3A])
    await tb.exchange([0x01], [0x80])


@cocotb.test()
async def test_all_byte_values(dut):
    tb = SpiTB(dut)
    await tb.start()
    await tb.exchange(list(range(256)), [value ^ 0xA5 for value in range(256)])


@cocotb.test()
async def test_unrelated_clocks(dut):
    # different speeds, and a different offset between the clocks every time
    rng = random.Random(6)
    tb = SpiTB(dut)
    await tb.start()
    for _ in range(300):
        ratio = rng.uniform(12, 40)
        tb.spi.half_ns = CLK_NS * ratio / 2
        await Timer(rng.randrange(100, 60000), unit="ps")
        count = rng.randint(1, 5)
        await tb.exchange(
            [rng.randrange(256) for _ in range(count)],
            [rng.randrange(256) for _ in range(count)],
        )


@cocotb.test()
async def test_byte_cut_off_partway(dut):
    tb = SpiTB(dut)
    await tb.start()
    for count in range(1, 8):
        tb.received.clear()
        await tb.spi.select()
        await tb.spi.bits(0xFF, count)
        await tb.spi.deselect()
        assert tb.received == [], f"{count} bits is not a byte"
        await tb.exchange([0x96], [0x69])  # the next byte should be clean


@cocotb.test()
async def test_ignores_traffic_when_not_selected(dut):
    tb = SpiTB(dut)
    await tb.start()
    for pulses in (1, 7, 8, 11):
        tb.received.clear()
        await tb.spi.noise(pulses)
        assert tb.received == []
        await tb.exchange([0x4B], [0xD2])


@cocotb.test()
async def test_miso_enable_follows_cs(dut):
    tb = SpiTB(dut)
    await tb.start()
    assert int(dut.miso_enable.value) == 0
    await tb.spi.select()
    assert int(dut.miso_enable.value) == 1
    await tb.spi.deselect()
    assert int(dut.miso_enable.value) == 0


@cocotb.test()
async def test_reset_partway_through_a_byte(dut):
    tb = SpiTB(dut)
    await tb.start()
    for count in (1, 4, 7):
        await tb.spi.select()
        await tb.spi.bits(0xFF, count)
        dut.rst_n.value = 0
        tb.set_pins(1, 0, 0)
        await tb.spi.wait()
        assert int(dut.rx_valid.value) == 0
        dut.rst_n.value = 1
        await tb.spi.wait()
        await tb.exchange([0x2D], [0xB4])
