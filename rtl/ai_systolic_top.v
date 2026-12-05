`timescale 1ns / 1ps
// Reference 4x4 Systolic MAC Array (16 Processing Elements, INT8 x INT8 + INT16 Accum)
module ai_systolic_top (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        clear_acc,
    input  wire        valid_in,
    input  wire [31:0] act_west,    // 4 x signed 8-bit rows
    input  wire [31:0] wgt_north,   // 4 x signed 8-bit cols
    output reg         valid_out,
    output reg  [255:0] acc_out     // 16 x signed 16-bit MAC accumulators
);
    integer r, c;
    reg signed [7:0] a_val, w_val;
    reg signed [15:0] prod;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            valid_out <= 1'b0;
            acc_out   <= 256'd0;
        end else if (clear_acc) begin
            valid_out <= 1'b0;
            acc_out   <= 256'd0;
        end else begin
            valid_out <= valid_in;
            if (valid_in) begin
                for (r = 0; r < 4; r = r + 1) begin
                    for (c = 0; c < 4; c = c + 1) begin
                        a_val = act_west[r*8 +: 8];
                        w_val = wgt_north[c*8 +: 8];
                        prod  = a_val * w_val;
                        acc_out[(r*4+c)*16 +: 16] <= $signed(acc_out[(r*4+c)*16 +: 16]) + prod;
                    end
                end
            end
        end
    end
endmodule
