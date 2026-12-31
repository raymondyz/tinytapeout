import cocotb
from cocotb.triggers import Timer

OPS = {
    0: lambda a, b: a & b,
    1: lambda a, b: a | b,
    2: lambda a, b: a ^ b,
    3: lambda a, b: a + b,
    4: lambda a, b: a - b,
    5: lambda a, b: b,  # load immediate just passes src_2 through
    6: lambda a, b: 0,  # unused
    7: lambda a, b: 0,  # unused
}


# 65536 input pairs per op, so there is nothing left to miss
@cocotb.test()
@cocotb.parametrize(op=list(OPS))
async def test_every_input_pair(dut, op):
    dut.op.value = op
    for a in range(256):
        dut.src_1.value = a
        for b in range(256):
            dut.src_2.value = b
            await Timer(1, unit="ns")
            got, want = int(dut.dst_val.value), OPS[op](a, b) & 0xFF
            assert got == want, f"op={op} a={a:#04x} b={b:#04x}: got {got:#04x}, expected {want:#04x}"
