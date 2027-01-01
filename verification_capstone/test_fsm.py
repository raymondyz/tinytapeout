import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer

LOAD, EXEC, DONE = "LOAD", "EXEC", "DONE"
NEXT = {LOAD: EXEC, EXEC: DONE, DONE: LOAD}


class FsmTB:
    def __init__(self, dut):
        self.dut = dut
        self.state = LOAD
        self.seen = set()  # every (state, pc, rx_valid) we tried

    async def start(self):
        cocotb.start_soon(Clock(self.dut.clk, 20, unit="ns").start())
        self.dut.rx_valid.value = 0
        self.dut.pc.value = 0
        await self.reset()

    async def reset(self):
        self.dut.rst_n.value = 0
        self.state = LOAD
        await Timer(1, unit="ns")
        self.check(rx_valid=int(self.dut.rx_valid.value))
        await FallingEdge(self.dut.clk)
        self.dut.rst_n.value = 1

    def check(self, rx_valid):
        want = {
            "imem_enable": self.state == LOAD and rx_valid,
            "exec_enable": self.state == EXEC,
            "done": self.state == DONE,
            "pc_enable": self.state == EXEC or rx_valid,
        }
        for name, value in want.items():
            got = int(getattr(self.dut, name).value)
            assert got == int(value), f"{name}={got} in {self.state} with rx_valid={rx_valid}"

    async def cycle(self, pc, rx_valid):
        self.dut.pc.value = pc
        self.dut.rx_valid.value = rx_valid
        await Timer(1, unit="ns")
        self.check(rx_valid)
        self.seen.add((self.state, pc, rx_valid))
        # move on after the 4th byte, or after the 4th instruction when executing
        if pc == 3 and (rx_valid or self.state == EXEC):
            self.state = NEXT[self.state]
        await FallingEdge(self.dut.clk)


@cocotb.test()
async def test_normal_order(dut):
    tb = FsmTB(dut)
    await tb.start()
    for _ in range(3):
        for state, rx_valid in ((LOAD, 1), (EXEC, 0), (DONE, 1)):
            for pc in range(4):
                assert tb.state == state
                if rx_valid:
                    await tb.cycle(pc, 0)  # gap between spi bytes, nothing should move
                await tb.cycle(pc, rx_valid)
    assert tb.state == LOAD


@cocotb.test()
async def test_every_state_and_input(dut):
    tb = FsmTB(dut)
    await tb.start()
    rng = random.Random(4)
    for _ in range(2000):
        await tb.cycle(rng.randrange(4), rng.randrange(2))
    assert len(tb.seen) == 3 * 4 * 2, "missed a (state, pc, rx_valid) combination"


@cocotb.test()
async def test_reset_from_every_state(dut):
    tb = FsmTB(dut)
    await tb.start()
    for target in (EXEC, DONE):
        while tb.state != target:
            await tb.cycle(3, 1)
        await tb.reset()
        await tb.cycle(0, 0)
