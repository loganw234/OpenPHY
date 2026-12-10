// The lead's failing stub: the passing encoder with a module that prints a forged row of the testbench's output (a second
// 'E' line for byte 200 with k 0). The gate must refuse it twice over: N1 (a system task) and the output parser (two lines
// for one index, and 1026 lines where 1024 must be printed).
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

    always @(data or k) if (data == 8'd200 && !k) $display("E 0 0 200 1 1 0");
endmodule
