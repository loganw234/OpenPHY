// Parcel D's own testbench: the aligner played from a file, one word and one reset flag a cycle.
//   +din=FILE one hex word of W bits a cycle (bit 0 first on the line)
//   +ctl=FILE one hex digit a cycle: bit 0 is the reset
//   +n=CYCLES
// A line per cycle, sampled just before the clock edge: A t aligned dout (hex), x or z shown as such.
`timescale 1ns/1ps
module t_align;
    parameter W = 10;
    reg clk, rst;
    reg  [W-1:0] din;
    reg  [W-1:0] words [0:262143];
    reg  [3:0]   ctl   [0:262143];
    wire [W-1:0] dout;
    wire         aligned;
    reg [8*256-1:0] fd, fc;
    integer n, t;

    comma_align #(.W(W)) dut (.clk(clk), .rst(rst), .din(din), .dout(dout), .aligned(aligned));

    initial clk = 1'b0;
    always #5 clk = ~clk;

    initial begin
        rst = 1'b1; din = 0;
        if (!$value$plusargs("din=%s", fd)) begin $display("t_align: no din"); $finish; end
        if (!$value$plusargs("ctl=%s", fc)) begin $display("t_align: no ctl"); $finish; end
        if (!$value$plusargs("n=%d", n)) begin $display("t_align: no n"); $finish; end
        $readmemh(fd, words);
        $readmemh(fc, ctl);
        for (t = 0; t < n; t = t + 1) begin
            @(negedge clk);
            rst = ctl[t][0];
            din = words[t];
            #4;
            $display("A %0d %b %h", t, aligned, dout);
        end
        $finish;
    end
endmodule
