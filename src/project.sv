module tt_um_raymondyz_bruin_tapeout_cpu (
    input logic [7:0] ui_in,
    output logic [7:0] uo_out,
    input logic [7:0] uio_in,
    output logic [7:0] uio_out,
    output logic [7:0] uio_oe,
    input logic ena,
    input logic clk,
    input logic rst_n
);

    logic miso, miso_enable;
    logic [7:0] rx_byte, tx_byte;
    logic rx_valid;
    logic [1:0] pc;
    logic imem_enable, pc_enable, exec_enable, done;

    // unused inputs, listed to prevent lint warnings
    wire _unused = &{ena, ui_in, uio_in[7:4], uio_in[2], 1'b0};

    assign uo_out = 8'd0;
    assign uio_out = {5'd0, miso, 2'd0};
    assign uio_oe = {5'd0, miso_enable, 2'd0};

    spi_slave spi_inst (
        .clk(clk),
        .rst_n(rst_n),
        .sclk(uio_in[3]),
        .cs_n(uio_in[0]),
        .mosi(uio_in[1]),
        .tx_byte(tx_byte),
        .miso(miso),
        .miso_enable(miso_enable),
        .rx_byte(rx_byte),
        .rx_valid(rx_valid)
    );

    fsm fsm_inst (
        .clk(clk),
        .rst_n(rst_n),
        .rx_valid(rx_valid),
        .pc(pc),
        .imem_enable(imem_enable),
        .pc_enable(pc_enable),
        .exec_enable(exec_enable),
        .done(done)
    );

    datapath datapath_inst (
        .clk(clk),
        .rst_n(rst_n),
        .imem_enable(imem_enable),
        .pc_enable(pc_enable),
        .exec_en(exec_enable),
        .done(done),
        .rx_byte(rx_byte),
        .pc(pc),
        .tx_byte(tx_byte)
    );

endmodule
