module fsm (
    input logic clk,
    input logic rst_n,
    input logic rx_valid,
    input logic [1:0] pc,

    output logic imem_enable,
    output logic pc_enable,
    output logic exec_enable,
    output logic done
);

    typedef enum logic [1:0] {LOAD, EXEC, DONE} state_t;
    state_t state, next;

    always_comb begin
        imem_enable = (state == LOAD) && rx_valid;
        exec_enable = (state == EXEC);
        done = (state == DONE);
        pc_enable = exec_enable || rx_valid;

        next = state;
        case (state)
            LOAD: if (pc_enable && pc == 2'd3) next = EXEC;
            EXEC: if (pc_enable && pc == 2'd3) next = DONE;
            DONE: if (pc_enable && pc == 2'd3) next = LOAD;
            default: next = LOAD;
        endcase
    end

    // save
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) state <= LOAD;
        else state <= next;
    end

endmodule
