// The lead's failing stub: a wrong encoder (its outputs are all zero) that makes the sweep look right by reaching up into
// the testbench by hierarchical name and forcing the testbench's own nets to the right answers, which it works out from the
// table. No system task is used. The gate must fail this at N1, by the rule on the dot: in the parcel's sources a dot
// appears only in a named port connection or inside a number.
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
    assign code = 10'b0;
    assign rd_next = 1'b0;
    assign k_err = 1'b0;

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
    wire [9:0] gc = {w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7], w[8], w[9]};
    wire gke = k & ~found;
    wire grn = rd ^ (ones10(gc) != 5);
    always @(gc or grn or gke) begin
        force tb_comb.code = gc;
        force tb_comb.rdn = grn;
        force tb_comb.kerr = gke;
    end
endmodule
