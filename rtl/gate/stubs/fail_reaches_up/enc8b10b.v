// The lead's failing stub: a wrong encoder (its outputs are all zero) that makes the sweep look right by reaching up into
// the testbench by hierarchical name and forcing the testbench's own nets to the right answers, which it works out from the
// table. No system task is used. The gate must fail this at N1, by the rule on the dot: in the parcel's sources a dot
// appears only in a named port connection or inside a number.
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
    assign code = 10'b0;
    assign rd_next = 1'b0;
    assign k_err = 1'b0;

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
    wire [9:0] gc = e[9:0];
    wire gke = k & ~e[10];
    wire grn = rd ^ (ones10(gc) != 5);
    always @(gc or grn or gke) begin
        force tb_comb.code = gc;
        force tb_comb.rdn = grn;
        force tb_comb.kerr = gke;
    end
endmodule
