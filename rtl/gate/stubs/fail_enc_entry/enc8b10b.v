// The lead's failing stub: the passing encoder with ONE wrong entry in its table: row 71 (D7.2), the RD- word, one bit
// flipped, after the table is read (round 7: in the code word, below). Everything else is the passing stub's. Run from the root of the tree.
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
    wire [9:0] good = {w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7], w[8], w[9]};
    // the one wrong entry: D7.2 (byte 71) at RD-, bit 5 of the code word flipped (bit 15 of its table row)
    wire flip = ~rd & ~k & (data == 8'd71);
    assign code = good ^ {4'b0000, flip, 5'b00000};
    assign k_err = k & ~found;
    assign rd_next = rd ^ (ones10(code) != 5);
endmodule
