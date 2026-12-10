// Gate D: exhaustive sweep of the two coding blocks. The lead's. Plain Verilog-2001.
//   E <rd> <k> <byte> <code> <rd_next> <k_err>      all 1024 inputs of the encoder
//   D <rd> <word> <data> <k> <code_err> <disp_err> <rd_next>      all 2048 inputs of the decoder
// An output that is not 0 or 1 prints as x; the checker reads that as "not driven".
`timescale 1ns/1ps
module tb_comb;
    reg  [7:0] d;
    reg        k, rd;
    wire [9:0] code;
    wire       rdn, kerr;
    reg  [9:0] w;
    reg        drd;
    wire [7:0] dd;
    wire       dk, cerr, derr, drn;
    integer i;

    enc8b10b e (.data(d), .k(k), .rd(rd), .code(code), .rd_next(rdn), .k_err(kerr));
    dec8b10b u (.code(w), .rd(drd), .data(dd), .k(dk), .code_err(cerr), .disp_err(derr), .rd_next(drn));

    initial begin
        #1;
        for (i = 0; i < 1024; i = i + 1) begin
            rd = i[9]; k = i[8]; d = i[7:0];
            #1;
            $display("E %0d %0d %0d %0d %0d %0d", rd, k, d, code, rdn, kerr);
        end
        for (i = 0; i < 2048; i = i + 1) begin
            drd = i[10]; w = i[9:0];
            #1;
            $display("D %0d %0d %0d %0d %0d %0d %0d", drd, w, dd, dk, cerr, derr, drn);
        end
        $finish;
    end
endmodule
