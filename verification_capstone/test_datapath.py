# the whole datapath without spi: we play the part of the fsm

import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer
from cpu import ADD, SUB, XOR, addi, ldi, reg_op, step


class DatapathTB:
    def __init__(self, dut):
        self.dut = dut
        self.regs = [0] * 4

    async def start(self):
        cocotb.start_soon(Clock(self.dut.clk, 20, unit="ns").start())
        for name in ("imem_enable", "pc_enable", "exec_en", "done", "rx_byte"):
            getattr(self.dut, name).value = 0
        self.dut.rst_n.value = 0
        await FallingEdge(self.dut.clk)
        self.dut.rst_n.value = 1

    def check_registers(self, message):
        got = [int(self.dut.rf_inst.reg_file[i].value) for i in range(4)]
        assert got == self.regs, f"{message}: registers {got}, expected {self.regs}"

    async def run(self, program):
        dut = self.dut
        # load
        dut.pc_enable.value = 1
        dut.imem_enable.value = 1
        for insn in program:
            dut.rx_byte.value = insn
            await FallingEdge(dut.clk)
            self.check_registers("while loading")
        dut.imem_enable.value = 0

        # execute, checking the registers after every single instruction
        dut.exec_en.value = 1
        for insn in program:
            await FallingEdge(dut.clk)
            self.regs = step(self.regs, insn)
            self.check_registers(f"after {insn:08b}")
        dut.exec_en.value = 0

        # read back
        dut.done.value = 1
        for reg in range(4):
            await Timer(1, unit="ns")
            assert int(dut.tx_byte.value) == self.regs[reg], f"tx_byte is wrong for R{reg}"
            await FallingEdge(dut.clk)
        dut.done.value = 0
        dut.pc_enable.value = 0


@cocotb.test()
async def test_all_256_instructions(dut):
    tb = DatapathTB(dut)
    await tb.start()
    for insn in range(256):
        # give every register a different value first, then run the instruction
        await tb.run([ldi(0, 9), ldi(1, 5), ldi(2, 3), ldi(3, 14)])
        await tb.run([insn, insn, insn, insn])


@cocotb.test()
async def test_each_result_feeds_the_next(dut):
    tb = DatapathTB(dut)
    await tb.start()
    await tb.run([ldi(0, 1), reg_op(ADD, 0, 0), reg_op(ADD, 0, 0), reg_op(ADD, 0, 0)])
    assert tb.regs[0] == 8


@cocotb.test()
async def test_overflow_and_underflow(dut):
    tb = DatapathTB(dut)
    await tb.start()
    await tb.run([ldi(0, 0), ldi(1, 1), reg_op(SUB, 0, 1), addi(2, 0)])
    assert tb.regs[0] == 0xFF
    await tb.run([addi(0, 1), reg_op(XOR, 1, 1), addi(3, 15), addi(3, 15)])
    assert tb.regs == [0, 0, 0, 30]


@cocotb.test()
async def test_random_programs(dut):
    tb = DatapathTB(dut)
    await tb.start()
    rng = random.Random(5)
    for _ in range(1000):
        await tb.run([rng.randrange(256) for _ in range(4)])
