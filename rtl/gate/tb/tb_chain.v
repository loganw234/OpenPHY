// Gate D: the coding blocks chained to a word of W bits (W a multiple of 10), with the running disparity held here.
// The lead's. Plain Verilog-2001. Compile with -P tb_chain.W=<width>. Plusargs: +stim=FILE +line=FILE +n=CYCLES.
//   stim: one hex word per cycle, N = W/10 symbols of 9 bits, symbol j (first in time) at bits [9j+8:9j] as {k, byte}.
//   line: one hex word per cycle of W bits, the words chain A decodes.
// Chain E encodes stim, from RD- at the first cycle. Chain A decodes the line file, chain B decodes chain E's output;
// both start from RD-. Per cycle, sampled just before the clock edge, it prints
//   C <t> <encoder line word> <k_err per symbol> <running disparity>
//   A <t> <decoded symbols as above> <code_err per symbol> <disp_err per symbol>
//   B <t> <same, for chain B>
`timescale 1ns/1ps
module tb_chain;
    parameter W = 10;
    parameter MAXC = 131072;
    localparam N = W / 10;

    reg clk, rst;
    reg [9*N-1:0] cur;
    reg [W-1:0]   curline;
    reg [9*N-1:0] stim   [0:MAXC-1];
    reg [W-1:0]   linein [0:MAXC-1];
    reg [8*256-1:0] fs, fl;
    integer ncyc, t;
    reg re, ra, rb;

    wire [10*N-1:0] ecode;
    wire [N:0]      erd, ard, brd;
    wire [N-1:0]    ekerr;
    wire [8*N-1:0]  adata, bdata;
    wire [N-1:0]    ak, bk, ace, ade, bce, bde;
    wire [9*N-1:0]  asym, bsym;

    assign erd[0] = re;
    assign ard[0] = ra;
    assign brd[0] = rb;

    genvar g;
    generate
        for (g = 0; g < N; g = g + 1) begin : S
            enc8b10b e (.data(cur[9*g +: 8]), .k(cur[9*g+8]), .rd(erd[g]),
                        .code(ecode[10*g +: 10]), .rd_next(erd[g+1]), .k_err(ekerr[g]));
            dec8b10b a (.code(curline[10*g +: 10]), .rd(ard[g]), .data(adata[8*g +: 8]), .k(ak[g]),
                        .code_err(ace[g]), .disp_err(ade[g]), .rd_next(ard[g+1]));
            dec8b10b b (.code(ecode[10*g +: 10]), .rd(brd[g]), .data(bdata[8*g +: 8]), .k(bk[g]),
                        .code_err(bce[g]), .disp_err(bde[g]), .rd_next(brd[g+1]));
            assign asym[9*g +: 9] = {ak[g], adata[8*g +: 8]};
            assign bsym[9*g +: 9] = {bk[g], bdata[8*g +: 8]};
        end
    endgenerate

    initial clk = 1'b0;
    always #5 clk = ~clk;

    always @(posedge clk) begin
        if (rst) begin
            re <= 1'b0; ra <= 1'b0; rb <= 1'b0;
        end else begin
            re <= erd[N]; ra <= ard[N]; rb <= brd[N];
        end
    end

    initial begin
        rst = 1'b1; cur = 0; curline = 0;
        if (!$value$plusargs("stim=%s", fs)) begin $display("tb_chain: no +stim"); $finish; end
        if (!$value$plusargs("line=%s", fl)) begin $display("tb_chain: no +line"); $finish; end
        if (!$value$plusargs("n=%d", ncyc)) begin $display("tb_chain: no +n"); $finish; end
        $readmemh(fs, stim);
        $readmemh(fl, linein);
        @(negedge clk);
        @(negedge clk);
        for (t = 0; t < ncyc; t = t + 1) begin
            @(negedge clk);
            if (t == 0) rst = 1'b0;
            cur = stim[t];
            curline = linein[t];
            #4;
            $display("C %0d %h %h %b", t, ecode, ekerr, re);
            $display("A %0d %h %h %h", t, asym, ace, ade);
            $display("B %0d %h %h %h", t, bsym, bce, bde);
        end
        $finish;
    end
endmodule
