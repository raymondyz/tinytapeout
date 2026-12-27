module alu (
    // based on your ISA, you may not have 3 bits for op -- ensure you tune the bit values
    input logic [2:0] op,
    input logic [7:0] src_1,
    input logic [7:0] src_2,

    output logic [7:0] dst_val
    // output logic zero // useful for branching -- you can remove this if you are not implementing branching
);
    typedef enum logic [2:0] {
        AND = 3'b000,
        OR = 3'b001,
        XOR = 3'b010,
        ADD = 3'b011,
        SUB = 3'b100,
        LDI = 3'b101
        /* more optional stuff here
        MULT =
        DIV =
        LSL =
        */
    } opcode_t;

    always_comb begin
        case (op)
            AND: dst_val = src_1 & src_2;
            OR: dst_val = src_1 | src_2;
            XOR: dst_val = src_1 ^ src_2;
            ADD: dst_val = src_1 + src_2;
            SUB: dst_val = src_1 - src_2;
            LDI: dst_val = src_2;
            default: dst_val = '0;
        endcase
    end

endmodule
