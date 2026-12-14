// Parcel D's own testbench: the pattern generator, with a reset flag from a file each cycle.
//   +ctl=FILE one hex digit a cycle, bit 0 the reset; +n=CYCLES
// A line per cycle, sampled just before the clock edge: G t dout (hex).
`timescale 1ns/1ps
module t_gen;
    parameter W = 10;
    parameter ORDER = 7;
    reg clk, rst;
    reg [3:0] ctl [0:262143];
    wire [W-1:0] dout;
    reg [8*256-1:0] fc;
    integer n, t;

    prbs_gen #(.W(W), .ORDER(ORDER)) dut (.clk(clk), .rst(rst), .dout(dout));

    initial clk = 1'b0;
    always #5 clk = ~clk;

    initial begin
        rst = 1'b1;
        if (!$value$plusargs("ctl=%s", fc)) begin $display("t_gen: no ctl"); $finish; end
        if (!$value$plusargs("n=%d", n)) begin $display("t_gen: no n"); $finish; end
        $readmemh(fc, ctl);
        for (t = 0; t < n; t = t + 1) begin
            @(negedge clk);
            rst = ctl[t][0];
            #4;
            $display("G %0d %h", t, dout);
        end
        $finish;
    end
endmodule
