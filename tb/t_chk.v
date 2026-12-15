// Parcel D's own testbench: the pattern checker alone, fed words and a reset flag from files each cycle.
//   +din=FILE one hex word of W bits a cycle; +ctl=FILE one hex digit a cycle, bit 0 the reset; +n=CYCLES
// A line per cycle, sampled just before the clock edge: K t err_count(decimal) synced.
`timescale 1ns/1ps
module t_chk;
    parameter W = 10;
    parameter ORDER = 7;
    reg clk, rst;
    reg  [W-1:0] din;
    reg  [W-1:0] words [0:262143];
    reg  [3:0]   ctl   [0:262143];
    wire [31:0]  ec;
    wire         sy;
    reg [8*256-1:0] fd, fc;
    integer n, t;

    prbs_chk #(.W(W), .ORDER(ORDER)) dut (.clk(clk), .rst(rst), .din(din), .err_count(ec), .synced(sy));

    initial clk = 1'b0;
    always #5 clk = ~clk;

    initial begin
        rst = 1'b1; din = 0;
        if (!$value$plusargs("din=%s", fd)) begin $display("t_chk: no din"); $finish; end
        if (!$value$plusargs("ctl=%s", fc)) begin $display("t_chk: no ctl"); $finish; end
        if (!$value$plusargs("n=%d", n)) begin $display("t_chk: no n"); $finish; end
        $readmemh(fd, words);
        $readmemh(fc, ctl);
        for (t = 0; t < n; t = t + 1) begin
            @(negedge clk);
            rst = ctl[t][0];
            din = words[t];
            #4;
            $display("K %0d %0d %b", t, ec, sy);
        end
        $finish;
    end
endmodule
