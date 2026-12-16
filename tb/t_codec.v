// Parcel D's own testbench: the encoder and the decoder swept over every input, and run over a stream.
// Lines (read by tb/run_tests.py, which holds them against tb/ref8b10b.py):
//   E rd k data code rd_next k_err           every data byte at both k at both rd
//   D rd code data k code_err disp_err rd_next   every ten-bit word at both rd
//   S i code rd_next k_err | data k code_err disp_err rd_next   a stream from +stream=FILE (hex: bit 8 is k, bits 7:0 data)
`timescale 1ns/1ps
module t_codec;
    reg  [7:0] data;
    reg        k, rd;
    wire [9:0] code;
    wire       rdn, kerr;
    reg  [9:0] cw;
    reg        rdd;
    wire [7:0] dd;
    wire       dk, ce, de, drn;
    enc8b10b e (.data(data), .k(k), .rd(rd), .code(code), .rd_next(rdn), .k_err(kerr));
    dec8b10b d (.code(cw), .rd(rdd), .data(dd), .k(dk), .code_err(ce), .disp_err(de), .rd_next(drn));

    reg [8:0] syms [0:262143];
    reg [8*256-1:0] fs;
    integer n, i, j, r;
    reg rde, rdx;
    initial begin
        for (r = 0; r < 2; r = r + 1)
            for (j = 0; j < 2; j = j + 1)
                for (i = 0; i < 256; i = i + 1) begin
                    rd = r; k = j; data = i;
                    #1;
                    $display("E %0d %0d %0d %0d %0d %0d", r, j, i, code, rdn, kerr);
                end
        for (r = 0; r < 2; r = r + 1)
            for (i = 0; i < 1024; i = i + 1) begin
                rdd = r; cw = i;
                #1;
                $display("D %0d %0d %0d %0d %0d %0d %0d", r, i, dd, dk, ce, de, drn);
            end
        if ($value$plusargs("stream=%s", fs) && $value$plusargs("n=%d", n)) begin
            $readmemh(fs, syms);
            rde = 1'b0; rdx = 1'b0;
            for (i = 0; i < n; i = i + 1) begin
                rd = rde; k = syms[i][8]; data = syms[i][7:0];
                #1;
                cw = code; rdd = rdx;
                #1;
                $display("S %0d %0d %0d %0d | %0d %0d %0d %0d %0d", i, code, rdn, kerr, dd, dk, ce, de, drn);
                rde = rdn;
                rdx = drn;
            end
        end
        $finish;
    end
endmodule
