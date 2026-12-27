module datapath (
    input logic clk,
    input logic rst_n,

    input logic imem_enable,
    input logic pc_enable,
    input logic exec_en,
    input logic done,

    input logic [7:0] rx_byte,

    output logic [1:0] pc,

    output logic [7:0] tx_byte
);

    logic [7:0] insn;
    logic reg_write, alu_src;
    logic [2:0] alu_op;
    logic [1:0] reg1, rs1;
    logic [7:0] rs1_val, rs2_val;
    logic [7:0] src_2, alu_result;

    assign reg1 = alu_src ? insn[5:4] : insn[3:2];
    assign rs1 = done ? pc : reg1;

    assign src_2 = alu_src ? {4'd0, insn[3:0]} : rs2_val;

    assign tx_byte = rs1_val;

    pc pc_inst (
        .clk(clk),
        .rst_n(rst_n),
        .enable(pc_enable),
        .pc_out(pc)
    );

    imem imem_inst (
        .clk(clk),
        .enable(imem_enable),
        .data(rx_byte),
        .pc(pc),
        .instruction(insn)
    );

    ctrl_unit ctrl_inst (
        .insn(insn),
        .reg_write(reg_write),
        .alu_op(alu_op),
        .alu_src(alu_src)
    );

    rf rf_inst (
        .clk(clk),
        .rst_n(rst_n),
        .rs1(rs1),
        .rs2(insn[1:0]),
        .rs1_val(rs1_val),
        .rs2_val(rs2_val),
        .dst_reg(reg1),
        .wr_data(alu_result),
        .wr_enable(reg_write & exec_en)
    );

    alu alu_inst (
        .op(alu_op),
        .src_1(rs1_val),
        .src_2(src_2),
        .dst_val(alu_result)
    );

endmodule
