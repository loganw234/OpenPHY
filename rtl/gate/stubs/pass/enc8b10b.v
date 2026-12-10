// The lead's passing stub of parcel D's gate: the encoder, table-driven. It reads the published table at run time, which
// the parcel may not do. Run from the root of the tree. Rewritten in round 7 (GD7) so that Yosys can synthesise it: a
// data byte's row is the row of its number (check T3), a control byte's row is found among the twelve control rows.
module enc8b10b (
    input  [7:0] data,
    input        k,
    input        rd,
    output [9:0] code,
    output       rd_next,
    output       k_err
);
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
endmodule
