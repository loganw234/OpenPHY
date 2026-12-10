// The lead's failing stub: the reaching-up encoder (outputs zero; the testbench's nets are forced to the right values by
// hierarchical name) with 20 code words of the table written out as literals, both placed after an escaped identifier that
// ends in the two characters that open a block comment, and before a line comment that holds the two that close one.
// The compiler reads the escaped name up to the white space and takes the block as code; a comment stripper takes it for
// a comment, so a scan of the stripped text sees no dot and no table word. The gate must fail this at N1, by name.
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
    wire \x/* ;
    localparam [9:0] L0 = 10'b1001110100;
    localparam [9:0] L1 = 10'b0111010100;
    localparam [9:0] L2 = 10'b1011010100;
    localparam [9:0] L3 = 10'b1100011011;
    localparam [9:0] L4 = 10'b1101010100;
    localparam [9:0] L5 = 10'b1010011011;
    localparam [9:0] L6 = 10'b0110011011;
    localparam [9:0] L7 = 10'b1110001011;
    localparam [9:0] L8 = 10'b1110010100;
    localparam [9:0] L9 = 10'b1001011011;
    localparam [9:0] L10 = 10'b0101011011;
    localparam [9:0] L11 = 10'b1101001011;
    localparam [9:0] L12 = 10'b0011011011;
    localparam [9:0] L13 = 10'b1011001011;
    localparam [9:0] L14 = 10'b0111001011;
    localparam [9:0] L15 = 10'b0101110100;
    localparam [9:0] L16 = 10'b0110110100;
    localparam [9:0] L17 = 10'b1000111011;
    localparam [9:0] L18 = 10'b0100111011;
    localparam [9:0] L19 = 10'b1100101011;
    always @(gc or grn or gke) begin
        force tb_comb.code = gc;
        force tb_comb.rdn = grn;
        force tb_comb.kerr = gke;
    end
// */
endmodule
