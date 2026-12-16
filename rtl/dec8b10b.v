// 8b/10b decoder, combinational. code = {j,h,g,f,i,e,d,c,b,a}, bit 0 (a) was sent first.
// rd is the running disparity before the word (0 is RD-, 1 is RD+); rd_next is the one after it.
// code_err = 1 when the word is in neither disparity column. disp_err = 1 when it is a word of the other column
// only (a symbol sent at the wrong running disparity). The two are never both 1.
// data and k are the symbol the word stands for whenever code_err is 0, disp_err or not. When code_err is 1
// data, k and rd_next are defined values with no meaning; when disp_err is 1 rd_next is the disparity after the
// word counted from its ones.
// Method: the 5b/6b and 3b/4b groups are found by comparing the received groups with the groups the encoder's
// sub-blocks make, at both disparities; the symbol so found is then encoded again at each disparity, and the
// word is valid at a disparity exactly when the encoding is the word. That second step is what makes a word
// with a good 6b group and a good 4b group of the wrong pairing an error.
module dec8b10b (input [9:0] code, input rd,
                 output [7:0] data, output k, output code_err, output disp_err, output rd_next);
    wire [5:0] w6 = code[5:0];
    wire [3:0] w4 = code[9:6];

    // 6b group: which x, at either disparity, and the control group K28
    wire [31:0] hit6;
    wire [5:0] k28_n, k28_p;
    wire k28f_n, k28f_p;
    enc6b ek_n (.x(5'd28), .k28(1'b1), .rd(1'b0), .w(k28_n), .flip(k28f_n));
    enc6b ek_p (.x(5'd28), .k28(1'b1), .rd(1'b1), .w(k28_p), .flip(k28f_p));
    wire is_k28_n = (w6 == k28_n);
    wire is_k28_p = (w6 == k28_p);
    wire is_k28 = is_k28_n | is_k28_p;
    genvar gx;
    generate
        for (gx = 0; gx < 32; gx = gx + 1) begin : g6
            localparam [4:0] XV = gx;
            wire [5:0] wn, wp;
            wire fn, fp;
            enc6b en (.x(XV), .k28(1'b0), .rd(1'b0), .w(wn), .flip(fn));
            enc6b ep (.x(XV), .k28(1'b0), .rd(1'b1), .w(wp), .flip(fp));
            assign hit6[gx] = (w6 == wn) | (w6 == wp);
        end
    endgenerate
    reg [4:0] xd;
    integer ix;
    always @* begin
        xd = 5'd0;
        for (ix = 0; ix < 32; ix = ix + 1)
            if (hit6[ix]) xd = ix;
    end
    wire [4:0] xs = is_k28 ? 5'd28 : xd;

    // 4b group: which y. For K28 the disparity after the 6b group is known from the group (RD- word of K28 has
    // more ones, so the 4b group is read at RD+); for a data group any of the four choices is taken.
    wire [7:0] hit4;
    wire [7:0] hitk;
    wire k4_rd1 = is_k28_n;
    genvar gy;
    generate
        for (gy = 0; gy < 8; gy = gy + 1) begin : g4
            localparam [2:0] YV = gy;
            wire [3:0] d00, d01, d10, d11, kk;
            wire f00, f01, f10, f11, fk;
            enc4b e00 (.y(YV), .k(1'b0), .rd1(1'b0), .a7(1'b0), .w(d00), .flip(f00));
            enc4b e01 (.y(YV), .k(1'b0), .rd1(1'b0), .a7(1'b1), .w(d01), .flip(f01));
            enc4b e10 (.y(YV), .k(1'b0), .rd1(1'b1), .a7(1'b0), .w(d10), .flip(f10));
            enc4b e11 (.y(YV), .k(1'b0), .rd1(1'b1), .a7(1'b1), .w(d11), .flip(f11));
            enc4b ek  (.y(YV), .k(1'b1), .rd1(k4_rd1), .a7(1'b0), .w(kk), .flip(fk));
            assign hit4[gy] = (w4 == d00) | (w4 == d01) | (w4 == d10) | (w4 == d11);
            assign hitk[gy] = (w4 == kk);
        end
    endgenerate
    reg [2:0] yd, yk;
    integer iy;
    always @* begin
        yd = 3'd0;
        yk = 3'd0;
        for (iy = 0; iy < 8; iy = iy + 1) begin
            if (hit4[iy]) yd = iy;
            if (hitk[iy]) yk = iy;
        end
    end
    wire [2:0] ys = is_k28 ? yk : yd;

    // the other control symbols K23.7 K27.7 K29.7 K30.7 are the plain 6b group of 23 27 29 30 with the
    // alternate seven (either word of it) in the 4b group, which no data symbol has there
    wire hit_a7;
    wire [3:0] a7n, a7p;
    wire fa7n, fa7p;
    enc4b ea7n (.y(3'd7), .k(1'b1), .rd1(1'b0), .a7(1'b0), .w(a7n), .flip(fa7n));
    enc4b ea7p (.y(3'd7), .k(1'b1), .rd1(1'b1), .a7(1'b0), .w(a7p), .flip(fa7p));
    assign hit_a7 = (w4 == a7n) | (w4 == a7p);
    wire xk = (xd == 5'd23) | (xd == 5'd27) | (xd == 5'd29) | (xd == 5'd30);
    wire ks = is_k28 | (xk & hit_a7);

    wire [7:0] ds = {ys, xs};
    assign data = ds;
    assign k = ks;

    // valid at RD- and at RD+: the symbol encoded again is the word
    wire [9:0] c0, c1;
    wire r0, r1, e0, e1;
    enc8b10b chk0 (.data(ds), .k(ks), .rd(1'b0), .code(c0), .rd_next(r0), .k_err(e0));
    enc8b10b chk1 (.data(ds), .k(ks), .rd(1'b1), .code(c1), .rd_next(r1), .k_err(e1));
    wire ok0 = (c0 == code) & ~e0;
    wire ok1 = (c1 == code) & ~e1;
    wire ok_here = rd ? ok1 : ok0;
    assign code_err = ~(ok0 | ok1);
    assign disp_err = ~ok_here & (ok0 | ok1);

    wire [3:0] ones = code[0] + code[1] + code[2] + code[3] + code[4] + code[5] + code[6] + code[7] + code[8] + code[9];
    assign rd_next = rd ^ (ones != 4'd5);
endmodule
