# the whole chip through its real pins, spi in and spi out
# the 5 tests already in the repo cover the basics, these are the cases they miss

import random

import cocotb
from chip_tb import CLK_NS, MISO, ChipTB
from cocotb.triggers import Timer
from cpu import addi, ldi

EXAMPLE = [0xC5, 0xD3, 0x31, 0xA7]  # from the docs, gives 8 3 7 0


@cocotb.test()
async def test_example_from_docs(dut):
    tb = ChipTB(dut)
    await tb.start()
    await tb.run(EXAMPLE)
    assert tb.regs == [8, 3, 7, 0]


@cocotb.test()
async def test_all_256_instructions(dut):
    tb = ChipTB(dut)
    await tb.start()
    rng = random.Random(7)
    order = list(range(256))
    rng.shuffle(order)
    for i in range(0, 256, 4):
        await tb.run(order[i : i + 4])


@cocotb.test()
async def test_random_programs_unrelated_clocks(dut):
    tb = ChipTB(dut)
    await tb.start()
    rng = random.Random(8)
    for _ in range(200):
        tb.spi.half_ns = CLK_NS * rng.uniform(14, 40) / 2
        await Timer(rng.randrange(100, 60000), unit="ps")
        # random dummy bytes too, they should never get executed
        await tb.run([rng.randrange(256) for _ in range(4)], dummy=rng.randrange(256))


@cocotb.test()
async def test_reset_partway_through(dut):
    # stop after every possible number of bits (4 bytes in, 4 bytes out), reset, run again
    tb = ChipTB(dut)
    await tb.start()
    for total in range(1, 64, 3):
        await tb.spi.select()
        for i in range(total // 8):
            await tb.spi.byte(EXAMPLE[i] if i < 4 else 0)
        await tb.spi.bits(0xFF, total % 8)
        await tb.reset()
        # only adds, so leftover register values would show up
        await tb.run([addi(0, 1), addi(1, 2), addi(2, 3), addi(3, 4)])


@cocotb.test()
async def test_reset_while_executing(dut):
    tb = ChipTB(dut)
    await tb.start()
    for delay in range(0, 12):
        await tb.spi.select()
        for insn in [ldi(0, 15), ldi(1, 15), ldi(2, 15)]:
            await tb.spi.byte(insn)
        await tb.spi.bits(ldi(3, 15), 7)
        tb.set_pins(0, 0, 1)
        await tb.spi.wait()
        tb.set_pins(0, 1, 1)  # last bit goes in, execution starts a few cycles later
        await Timer(delay * CLK_NS * 1000 + 500, unit="ps")
        await tb.reset()
        await tb.run([addi(0, 1), addi(1, 2), addi(2, 3), addi(3, 4)])


@cocotb.test()
async def test_byte_cut_off_partway(dut):
    tb = ChipTB(dut)
    await tb.start()
    for count in range(1, 8):
        await tb.spi.select()
        await tb.spi.bits(0xFF, count)
        await tb.spi.deselect()
        await tb.run(EXAMPLE)


@cocotb.test()
async def test_ignores_traffic_when_not_selected(dut):
    tb = ChipTB(dut)
    await tb.start()
    for pulses in (1, 7, 8, 11, 32):
        await tb.spi.noise(pulses)
        await tb.run(EXAMPLE)


@cocotb.test()
async def test_output_pins(dut):
    # miso is the only pin we ever drive, and only while selected
    tb = ChipTB(dut)
    await tb.start()
    dut.ui_in.value = 0xFF  # unused inputs, shouldnt matter
    assert int(dut.uio_oe.value) == 0
    await tb.spi.select()
    assert int(dut.uio_oe.value) == 1 << MISO
    await tb.spi.deselect()
    assert int(dut.uio_oe.value) == 0
    await tb.run(EXAMPLE)
    assert int(dut.uo_out.value) == 0
