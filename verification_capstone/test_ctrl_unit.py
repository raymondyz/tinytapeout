import cocotb
from cocotb.triggers import Timer


def expected(insn):
    """(reg_write, alu_op, alu_src) straight from the ISA table in the docs"""
    if insn >= 0xC0:
        return 1, 5, 1  # load immediate
    if insn >= 0x80:
        return 1, 3, 1  # add immediate
    op = insn >> 4
    return int(op <= 4), op, 0


@cocotb.test()
async def test_all_256_instructions(dut):
    for insn in range(256):
        dut.insn.value = insn
        await Timer(1, unit="ns")
        reg_write, alu_op, alu_src = expected(insn)
        assert int(dut.reg_write.value) == reg_write, f"insn {insn:08b}: wrong reg_write"
        assert int(dut.alu_src.value) == alu_src, f"insn {insn:08b}: wrong alu_src"
        if reg_write:  # alu_op doesnt matter if nothing gets written
            assert int(dut.alu_op.value) == alu_op, f"insn {insn:08b}: wrong alu_op"
