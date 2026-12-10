// Gate D: the comma aligner at word width W, fed runs of words with a reset before each run. The lead's.
// Plain Verilog-2001. Compile with -P tb_align.W=<width>. Plusargs: +stim=FILE +nruns=R +nwords=T.
// stim holds R*T hex words of W bits (bit 0 first on the line). Per cycle, sampled just before the clock edge:
//   A <run> <t> <aligned> <dout>
`timescale 1ns/1ps
module tb_align;
    parameter W = 10;
    parameter MAXW = 262144;

    reg clk, rst;
    reg [W-1:0] din;
    reg [W-1:0] words [0:MAXW-1];
    wire [W-1:0] dout;
    wire aligned;
    reg [8*256-1:0] fs;
    integer nruns, nwords, r, t;

    comma_align #(.W(W)) dut (.clk(clk), .rst(rst), .din(din), .dout(dout), .aligned(aligned));

    initial clk = 1'b0;
    always #5 clk = ~clk;

    initial begin
        rst = 1'b1; din = 0;
        if (!$value$plusargs("stim=%s", fs)) begin $display("tb_align: no +stim"); $finish; end
        if (!$value$plusargs("nruns=%d", nruns)) begin $display("tb_align: no +nruns"); $finish; end
        if (!$value$plusargs("nwords=%d", nwords)) begin $display("tb_align: no +nwords"); $finish; end
        $readmemh(fs, words);
        for (r = 0; r < nruns; r = r + 1) begin
            rst = 1'b1; din = 0;
            @(negedge clk);
            @(negedge clk);
            for (t = 0; t < nwords; t = t + 1) begin
                @(negedge clk);
                if (t == 0) rst = 1'b0;
                din = words[r*nwords + t];
                #4;
                $display("A %0d %0d %b %h", r, t, aligned, dout);
            end
        end
        $finish;
    end
endmodule
