// Gate D: the pattern generator feeding the pattern checker through an error mask, scenario after scenario, with a
// reset before each. The lead's. Plain Verilog-2001. Compile with -P tb_prbs.W=<width> -P tb_prbs.ORDER=<7|31>.
// Plusargs: +mask=FILE +lens=FILE +nsc=S.  mask: one hex word of W bits per cycle, the scenarios one after another;
// lens: one hex number per scenario, its number of cycles. A set bit in the mask flips that bit of the word the
// checker receives. Per cycle of scenario 0 it prints the generator's word, and at the end of each scenario
//   G <t> <generator word>
//   K <scenario> <cycles> <err_count> <first cycle at which synced was 1, or -1>
`timescale 1ns/1ps
module tb_prbs;
    parameter W = 10;
    parameter ORDER = 7;
    parameter MAXM = 262144;
    parameter MAXS = 64;

    reg clk, rst;
    reg [W-1:0] mask [0:MAXM-1];
    reg [31:0]  lens [0:MAXS-1];
    reg [W-1:0] cmask;
    wire [W-1:0] gw;
    wire [W-1:0] cd = gw ^ cmask;
    wire [31:0] ec;
    wire sy;
    reg [8*256-1:0] fm, fln;
    integer nsc, sc, t, base, firstsync;

    prbs_gen #(.W(W), .ORDER(ORDER)) g (.clk(clk), .rst(rst), .dout(gw));
    prbs_chk #(.W(W), .ORDER(ORDER)) c (.clk(clk), .rst(rst), .din(cd), .err_count(ec), .synced(sy));

    initial clk = 1'b0;
    always #5 clk = ~clk;

    initial begin
        rst = 1'b1; cmask = 0; base = 0;
        if (!$value$plusargs("mask=%s", fm)) begin $display("tb_prbs: no +mask"); $finish; end
        if (!$value$plusargs("lens=%s", fln)) begin $display("tb_prbs: no +lens"); $finish; end
        if (!$value$plusargs("nsc=%d", nsc)) begin $display("tb_prbs: no +nsc"); $finish; end
        $readmemh(fm, mask);
        $readmemh(fln, lens);
        for (sc = 0; sc < nsc; sc = sc + 1) begin
            rst = 1'b1; cmask = 0; firstsync = -1;
            @(negedge clk);
            @(negedge clk);
            for (t = 0; t < lens[sc]; t = t + 1) begin
                @(negedge clk);
                if (t == 0) rst = 1'b0;
                cmask = mask[base + t];
                #4;
                if (sc == 0) $display("G %0d %h", t, gw);
                if (sy === 1'b1 && firstsync < 0) firstsync = t;
            end
            @(negedge clk);
            cmask = 0;
            #4;
            $display("K %0d %0d %0d %0d", sc, lens[sc], ec, firstsync);
            base = base + lens[sc];
        end
        $finish;
    end
endmodule
