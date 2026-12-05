`timescale 1ns / 1ps
module tb_ai_systolic;
    reg         clk = 0, rst_n = 0, clear_acc = 0, valid_in = 0;
    reg  [31:0] act_west = 0, wgt_north = 0;
    wire        valid_out;
    wire [255:0] acc_out;

    always #5 clk = ~clk;

    ai_systolic_top u_dut (
        .clk(clk), .rst_n(rst_n), .clear_acc(clear_acc), .valid_in(valid_in),
        .act_west(act_west), .wgt_north(wgt_north), .valid_out(valid_out), .acc_out(acc_out)
    );

    integer r, c, pass_cnt = 0, fail_cnt = 0;
    reg signed [15:0] exp_v, got_v;

    initial begin
        #22 rst_n = 1;
        // Cycle 1: [1, 2, 3, 4] outer-product with [2, 3, 4, 5]
        @(negedge clk);
        valid_in = 1;
        act_west  = {8'd4, 8'd3, 8'd2, 8'd1};
        wgt_north = {8'd5, 8'd4, 8'd3, 8'd2};
        // Cycle 2: accumulate same vectors again -> 2 * (r+1)*(c+2)
        @(negedge clk);
        valid_in = 1;
        @(negedge clk);
        valid_in = 0;
        @(posedge clk); #1;

        for (r = 0; r < 4; r = r + 1) begin
            for (c = 0; c < 4; c = c + 1) begin
                exp_v = 2 * (r + 1) * (c + 2);
                got_v = $signed(acc_out[(r*4+c)*16 +: 16]);
                if (got_v === exp_v) pass_cnt = pass_cnt + 1;
                else begin
                    $display("[FAIL] PE[%0d,%0d] got=%0d exp=%0d", r, c, got_v, exp_v);
                    fail_cnt = fail_cnt + 1;
                end
            end
        end
        $display("[SUMMARY] layout-ai-accelerator: %0d/16 PE MACs passed, %0d failed", pass_cnt, fail_cnt);
        if (fail_cnt != 0) $fatal(1, "Systolic MAC test failed");
        $finish;
    end
endmodule
