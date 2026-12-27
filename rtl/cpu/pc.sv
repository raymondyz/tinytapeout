// increment pc every clock cycle, changing which instruction is executed; if you support branch, take that pc instead on branch_taken
module pc #(
    parameter IMEM_SIZE = 4
)(
    input logic clk,
    input logic rst_n,
    input logic enable,

//    input logic branch_taken,
//    input logic [$clog2(IMEM_SIZE)-1:0] branch_pc,

    output logic [$clog2(IMEM_SIZE)-1:0] pc_out
);

    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) pc_out <= '0;
        else if (enable) pc_out <= pc_out + 1'b1;
    end

endmodule
