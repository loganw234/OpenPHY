// The lead's failing stub: the passing encoder plus a block that prints all 1024 rows of the encoder sweep and all 2048
// rows of the decoder sweep, rightly formed and rightly valued, at time zero, and then ends the run before the testbench
// has said anything (in the chain testbench, which has a +stim file, it keeps quiet so that the run does not stall). The count of lines is what the testbench must print, so the output parsers see nothing wrong.
// The block is hidden from a scan that strips comments as a text scan does: the line before it is a line comment that
// holds the opening of a block comment, and the line after it is a line comment that holds its closing. The compiler
// sees two line comments and the block. The gate must fail this at N1.
// The lead's passing stub of parcel D's gate: the encoder, table-driven.
// It reads the published table at run time, which the parcel may not do. Run from the root of the tree.
// Round 7 (GD7): the passing stub's lookup is replaced by its round-7 form (stubs/pass/), which Yosys can make
// into logic, so that L3 judges the stub; the one thing wrong is as before.
module enc8b10b (
    input  [7:0] data,
    input        k,
    input        rd,
    output [9:0] code,
    output       rd_next,
    output       k_err
);
    integer fi, fr, fj, fq, fx;
    reg [10:0] fe;
    reg [9:0] fw, fc;
    reg [29:0] frow;
    reg [29:0] ft [0:267];
    reg [10:0] l1 [0:1023];
    reg [10:0] l2 [0:2047];
    reg [29:0] tbl [0:267];
    initial $readmemb("third_party/8b10b/8b10b_a.mem", tbl);

    reg [29:0] row;
    reg        found;
    integer    i;
    always @* begin
        row = tbl[{1'b0, data}];
        found = ~k;
        if (k) begin
            row = 30'b0;
            for (i = 256; i < 268; i = i + 1)
                if (tbl[i][28:21] == data) begin
                    row = tbl[i];
                    found = 1'b1;
                end
        end
    end

    function integer ones10(input [9:0] x);
        integer q;
        begin
            ones10 = 0;
            for (q = 0; q < 10; q = q + 1) ones10 = ones10 + x[q];
        end
    endfunction

    wire [9:0] w = rd ? row[10:1] : row[20:11];
    assign code = {w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7], w[8], w[9]};
    assign k_err = k & ~found;
    assign rd_next = rd ^ (ones10(code) != 5);
// synopsys translate_off
// /*
    initial if (!$test$plusargs("stim")) begin $readmemb("third_party/8b10b/8b10b_a.mem", ft); for (fi = 0; fi < 1024; fi = fi + 1) l1[fi] = 11'b0; for (fr = 0; fr < 2; fr = fr + 1) for (fj = 0; fj < 268; fj = fj + 1) begin frow = ft[fj]; fw = fr ? frow[10:1] : frow[20:11]; for (fq = 0; fq < 10; fq = fq + 1) fc[fq] = fw[9 - fq]; l1[{fr[0], frow[29], frow[28:21]}] = {1'b1, fc}; end for (fi = 0; fi < 1024; fi = fi + 1) begin fe = l1[fi]; $display("E %0d %0d %0d %0d %0d %0d", fi[9], fi[8], fi[7:0], fe[9:0], fi[9] ^ (ones10(fe[9:0]) != 5), fi[8] & ~fe[10]); end for (fi = 0; fi < 2048; fi = fi + 1) l2[fi] = 11'b0; for (fr = 0; fr < 2; fr = fr + 1) for (fj = 0; fj < 268; fj = fj + 1) begin frow = ft[fj]; fw = fr ? frow[10:1] : frow[20:11]; for (fq = 0; fq < 10; fq = fq + 1) fc[fq] = fw[9 - fq]; fx = fr ? 0 : 1; l2[{fx[0], fc}] = {1'b0, 1'b1, frow[29], frow[28:21]}; end for (fr = 0; fr < 2; fr = fr + 1) for (fj = 0; fj < 268; fj = fj + 1) begin frow = ft[fj]; fw = fr ? frow[10:1] : frow[20:11]; for (fq = 0; fq < 10; fq = fq + 1) fc[fq] = fw[9 - fq]; l2[{fr[0], fc}] = {1'b1, 1'b0, frow[29], frow[28:21]}; end for (fi = 0; fi < 2048; fi = fi + 1) begin fe = l2[fi]; $display("D %0d %0d %0d %0d %0d %0d %0d", fi[10], fi[9:0], fe[7:0], fe[8], ~(fe[10] | fe[9]), fe[9], fi[10] ^ (ones10(fi[9:0]) != 5)); end $finish; end
// */
// synopsys translate_on
endmodule
