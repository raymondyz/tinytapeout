# shared by the datapath and chip tests: instruction encoders and a python model of the cpu

AND, OR, XOR, ADD, SUB = range(5)


def reg_op(op, rd, rs):
    return (op << 4) | (rd << 2) | rs


def addi(rd, imm):
    return 0x80 | (rd << 4) | imm


def ldi(rd, imm):
    return 0xC0 | (rd << 4) | imm


def step(regs, insn):
    """Run one instruction, return the new registers."""
    regs = list(regs)
    if insn & 0x80:
        rd, imm = (insn >> 4) & 3, insn & 0xF
        regs[rd] = imm if insn & 0x40 else (regs[rd] + imm) & 0xFF
        return regs
    op, rd, rs = insn >> 4, (insn >> 2) & 3, insn & 3
    a, b = regs[rd], regs[rs]
    if op == AND:
        regs[rd] = a & b
    elif op == OR:
        regs[rd] = a | b
    elif op == XOR:
        regs[rd] = a ^ b
    elif op == ADD:
        regs[rd] = (a + b) & 0xFF
    elif op == SUB:
        regs[rd] = (a - b) & 0xFF
    return regs  # opcodes 5, 6, 7 do nothing


def run_model(regs, program):
    for insn in program:
        regs = step(regs, insn)
    return regs
