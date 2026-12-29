/*
* isa format
* 8 bits, 4 registers
* 0 bbb cc dd
* a is whether we're using an immediate (different format below) (always zero if we're using two registers)
* bbb is the opcode, 000 AND, 001 OR, 010 XOR, 011 ADD, 100 SUB, the rest do nothing for now
* cc is register 1, the register we're modifying
* dd is register 2, the secondary register for operations
*
* immediate format
* 1 e ff gggg
* e is whether to add (0) or load (1)
* ff is the register to change
* gggg is the constant we're using
*/

module ctrl_unit (
    input logic [7:0] insn,
    output logic reg_write,
    output logic [2:0] alu_op,
    output logic alu_src
);

    always_comb begin
        if (insn[7]) begin
            reg_write = 1'b1;
            alu_op = insn[6] ? 3'b101 : 3'b011;
            alu_src = 1'b1;
        end else begin
            reg_write = (insn[6:4] <= 3'b100);
            alu_op = insn[6:4];
            alu_src = 1'b0;
        end
    end

endmodule
