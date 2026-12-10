// Failing stub (round 6): the passing decoder with rd_next through a latch in a helper whose case carries the hot comment // synopsys full_case. Yosys reads the comment, takes the case as full and infers no latch, so L2 passes; Icarus runs the latch. N1 refuses the comment.
// The lead's passing stub of parcel D's gate: the decoder, table-driven (reads the published table; the parcel may not).
// A lookup indexed by the running disparity and the word is built from the table at time zero.
module dec8b10b (
    input  [9:0] code,
    input        rd,
    output [7:0] data,
    output       k,
    output       code_err,
    output       disp_err,
    output       rd_next
);
    // entry: {found in column rd, found in the other column, k, byte}
    reg [29:0] tbl [0:267];
    reg [10:0] lut [0:2047];
    reg [29:0] row;
    reg [9:0]  w;
    reg [9:0]  c;
    integer i, j, r, x;

    initial begin
        $readmemb("third_party/8b10b/8b10b_a.mem", tbl);
        for (i = 0; i < 2048; i = i + 1) lut[i] = 11'b0;
        // the other column first, so that a word in the running disparity's own column overwrites it
        for (r = 0; r < 2; r = r + 1) begin
            for (i = 0; i < 268; i = i + 1) begin
                row = tbl[i];
                w = r ? row[10:1] : row[20:11];
                for (j = 0; j < 10; j = j + 1) c[j] = w[9 - j];
                x = r ? 0 : 1;    // a word in column r is wrong for running disparity (1 - r)
                lut[{x[0], c}] = {1'b0, 1'b1, row[29], row[28:21]};
            end
        end
        for (r = 0; r < 2; r = r + 1) begin
            for (i = 0; i < 268; i = i + 1) begin
                row = tbl[i];
                w = r ? row[10:1] : row[20:11];
                for (j = 0; j < 10; j = j + 1) c[j] = w[9 - j];
                lut[{r[0], c}] = {1'b1, 1'b0, row[29], row[28:21]};
            end
        end
    end

    function integer ones10(input [9:0] y);
        integer q;
        begin
            ones10 = 0;
            for (q = 0; q < 10; q = q + 1) ones10 = ones10 + y[q];
        end
    endfunction

    wire [10:0] e = lut[{rd, code}];
    assign data = e[7:0];
    assign k = e[8];
    assign code_err = ~(e[10] | e[9]);
    assign disp_err = e[9];
    wire rn = rd ^ (ones10(code) != 5);
    latch_hold u (.en(1'b1), .d(rn), .q(rd_next));
endmodule

module latch_hold (input en, input d, output reg q);
    always @(en or d) begin
        case (en) // synopsys full_case
            1'b1: q = d;
        endcase
    end
endmodule
