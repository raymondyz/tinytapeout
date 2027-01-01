# these FAIL on the current design, one test per open issue
# after a fix (or if the group decides its fine) move the test to test_chip.py or delete it

import cocotb
from chip_tb import ChipTB
from cpu import ldi

EXAMPLE = [0xC5, 0xD3, 0x31, 0xA7]


@cocotb.test()
async def test_half_loaded_program_recovers(dut):
    # the master stops after 2 instructions, deselects, then starts over
    tb = ChipTB(dut)
    await tb.start()
    await tb.spi.select()
    await tb.spi.byte(ldi(0, 1))
    await tb.spi.byte(ldi(1, 1))
    await tb.spi.deselect()
    await tb.run(EXAMPLE)


@cocotb.test()
async def test_sclk_at_clk_over_10(dut):
    # R0 gets sent before the program has finished running
    tb = ChipTB(dut, ratio=10)
    await tb.start()
    await tb.run(EXAMPLE)
