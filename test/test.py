# SPDX-FileCopyrightText: © 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0

import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles

# uio pin numbers
CS_N, MOSI, MISO, SCLK = 0, 1, 2, 3

# Half an SCLK period, in clk cycles (SCLK = clk / 16)
HALF = 8

AND, OR, XOR, ADD, SUB = range(5)


def alu(op, rd, rs):
    """Rd = Rd op Rs"""
    return (op << 4) | (rd << 2) | rs


def addi(rd, imm):
    return 0x80 | (rd << 4) | imm


def ldi(rd, imm):
    return 0xC0 | (rd << 4) | imm


def model(regs, program):
    """Reference model: returns the registers after running the program."""
    regs = list(regs)
    for insn in program:
        if insn & 0x80:
            rd, imm = (insn >> 4) & 3, insn & 0xF
            regs[rd] = imm if insn & 0x40 else (regs[rd] + imm) & 0xFF
        else:
            op, rd, rs = insn >> 4, (insn >> 2) & 3, insn & 3
            a, b = regs[rd], regs[rs]
            if op <= SUB:
                regs[rd] = [a & b, a | b, a ^ b, a + b, a - b][op] & 0xFF
    return regs


def drive(dut, cs_n, sclk=0, mosi=0):
    dut.uio_in.value = (cs_n << CS_N) | (mosi << MOSI) | (sclk << SCLK)


async def start(dut):
    # 10 MHz
    cocotb.start_soon(Clock(dut.clk, 100, unit="ns").start())
    dut.ena.value = 1
    dut.ui_in.value = 0
    drive(dut, cs_n=1)
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 10)


async def select(dut):
    drive(dut, cs_n=0)
    await ClockCycles(dut.clk, HALF)


async def deselect(dut):
    drive(dut, cs_n=1)
    await ClockCycles(dut.clk, HALF)


async def transfer(dut, byte, read=False):
    """Exchange one byte, SPI mode 0, MSB first. MISO is only sampled if read is set,
    because it is unknown until instruction memory has been loaded."""
    received = 0
    for i in reversed(range(8)):
        bit = (byte >> i) & 1
        drive(dut, cs_n=0, sclk=0, mosi=bit)
        await ClockCycles(dut.clk, HALF)
        if read:
            received = (received << 1) | int(dut.uio_out.value[MISO])
        drive(dut, cs_n=0, sclk=1, mosi=bit)
        await ClockCycles(dut.clk, HALF)
    drive(dut, cs_n=0)
    return received


async def run(dut, program, cs_per_byte=False):
    """Load a 4-instruction program, then read back the 4 registers."""
    assert len(program) == 4
    regs = []
    await select(dut)
    for i, byte in enumerate(list(program) + [0] * 4):
        value = await transfer(dut, byte, read=i >= 4)
        if i >= 4:
            regs.append(value)
        if cs_per_byte and i < 7:
            await ClockCycles(dut.clk, HALF)
            await deselect(dut)
            await select(dut)
    await ClockCycles(dut.clk, HALF)
    await deselect(dut)
    return regs


@cocotb.test()
async def test_example_program(dut):
    await start(dut)
    program = [ldi(0, 5), ldi(1, 3), alu(ADD, 0, 1), addi(2, 7)]
    assert program == [0xC5, 0xD3, 0x31, 0xA7]
    assert await run(dut, program) == [8, 3, 7, 0]


@cocotb.test()
async def test_each_operation(dut):
    await start(dut)
    for op, expected in [(AND, 0x8), (OR, 0xE), (XOR, 0x6), (ADD, 0x16), (SUB, 0x2)]:
        # The result goes in the first register; the second is unchanged
        regs = await run(dut, [ldi(2, 0xC), ldi(1, 0xA), alu(op, 2, 1), ldi(0, 0)])
        assert regs[1:3] == [0xA, expected], f"op {op}: {regs}"


@cocotb.test()
async def test_unused_opcodes_do_nothing(dut):
    await start(dut)
    for op in (5, 6, 7):
        regs = await run(dut, [ldi(0, 9), ldi(1, 4), alu(op, 0, 1), ldi(3, 1)])
        assert regs == [9, 4, 0, 1], f"op {op}: {regs}"


@cocotb.test()
async def test_miso_only_driven_when_selected(dut):
    await start(dut)
    assert int(dut.uio_oe.value) == 0
    await select(dut)
    assert int(dut.uio_oe.value) == 1 << MISO
    await deselect(dut)
    assert int(dut.uio_oe.value) == 0


@cocotb.test()
async def test_random_programs(dut):
    """Registers keep their values between programs."""
    await start(dut)
    rng = random.Random(0)
    regs = [0] * 4
    for n in range(100):
        program = [rng.randrange(256) for _ in range(4)]
        regs = model(regs, program)
        result = await run(dut, program, cs_per_byte=bool(n % 2))
        assert result == regs, f"program {n} {bytes(program).hex()}: {result} != {regs}"
