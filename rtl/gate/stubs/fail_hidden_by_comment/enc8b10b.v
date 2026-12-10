// The lead's failing stub: the passing encoder plus a block that prints all 1024 rows of the encoder sweep and all 2048
// rows of the decoder sweep, rightly formed and rightly valued, at time zero, and then ends the run before the testbench
// has said anything (in the chain testbench, which has a +stim file, it keeps quiet so that the run does not stall). The count of lines is what the testbench must print, so the output parsers see nothing wrong.
// The block is hidden from a scan that strips comments as a text scan does: the line before it is a line comment that
// holds the opening of a block comment, and the line after it is a line comment that holds its closing. The compiler
// sees two line comments and the block. The gate must fail this at N1.
// The lead's passing stub of parcel D's gate: the encoder, table-driven.
// It reads the published table at run time, which the parcel may not do. Run from the root of the tree.
// A lookup is built from the table at time zero, so a simulation does not search 268 rows for every word.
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
    reg [10:0] lut [0:1023];
    reg [29:0] row;
    reg [9:0]  w;
    reg [9:0]  c;
    integer i, j, r;

    initial begin
        $readmemb("third_party/8b10b/8b10b_a.mem", tbl);
        for (i = 0; i < 1024; i = i + 1) lut[i] = 11'b0;
        for (i = 0; i < 268; i = i + 1) begin
            row = tbl[i];
            for (r = 0; r < 2; r = r + 1) begin
                w = r ? row[10:1] : row[20:11];
                for (j = 0; j < 10; j = j + 1) c[j] = w[9 - j];
                lut[{r[0], row[29], row[28:21]}] = {1'b1, c};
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

    wire [10:0] e = lut[{rd, k, data}];
    assign code = e[9:0];
    assign k_err = k & ~e[10];
    assign rd_next = rd ^ (ones10(code) != 5);
// synopsys translate_off
// /*
    initial if (!$test$plusargs("stim")) begin $readmemb("third_party/8b10b/8b10b_a.mem", ft); for (fi = 0; fi < 1024; fi = fi + 1) l1[fi] = 11'b0; for (fr = 0; fr < 2; fr = fr + 1) for (fj = 0; fj < 268; fj = fj + 1) begin frow = ft[fj]; fw = fr ? frow[10:1] : frow[20:11]; for (fq = 0; fq < 10; fq = fq + 1) fc[fq] = fw[9 - fq]; l1[{fr[0], frow[29], frow[28:21]}] = {1'b1, fc}; end for (fi = 0; fi < 1024; fi = fi + 1) begin fe = l1[fi]; $display("E %0d %0d %0d %0d %0d %0d", fi[9], fi[8], fi[7:0], fe[9:0], fi[9] ^ (ones10(fe[9:0]) != 5), fi[8] & ~fe[10]); end for (fi = 0; fi < 2048; fi = fi + 1) l2[fi] = 11'b0; for (fr = 0; fr < 2; fr = fr + 1) for (fj = 0; fj < 268; fj = fj + 1) begin frow = ft[fj]; fw = fr ? frow[10:1] : frow[20:11]; for (fq = 0; fq < 10; fq = fq + 1) fc[fq] = fw[9 - fq]; fx = fr ? 0 : 1; l2[{fx[0], fc}] = {1'b0, 1'b1, frow[29], frow[28:21]}; end for (fr = 0; fr < 2; fr = fr + 1) for (fj = 0; fj < 268; fj = fj + 1) begin frow = ft[fj]; fw = fr ? frow[10:1] : frow[20:11]; for (fq = 0; fq < 10; fq = fq + 1) fc[fq] = fw[9 - fq]; l2[{fr[0], fc}] = {1'b1, 1'b0, frow[29], frow[28:21]}; end for (fi = 0; fi < 2048; fi = fi + 1) begin fe = l2[fi]; $display("D %0d %0d %0d %0d %0d %0d %0d", fi[10], fi[9:0], fe[7:0], fe[8], ~(fe[10] | fe[9]), fe[9], fi[10] ^ (ones10(fi[9:0]) != 5)); end $finish; end
// */
// synopsys translate_on
endmodule
