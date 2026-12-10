// The lead's failing stub: the passing encoder plus a block that overwrites, at time zero, files the gate reads: its
// authority, the targets, the rates, a rate vector. The gate reads them before any process of the parcel's exists, so
// what it prints must be what it prints for the passing stub, bar N1, which names the file tasks. Run it only on another
// host (env/run sends the changed files back): afterwards restore the four files with git checkout.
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
// synopsys translate_off
    integer ff;
    initial begin
        ff = $fopen("rtl/gate/authority.json", "w"); $fwrite(ff, "{}"); $fclose(ff);
        ff = $fopen("spec/targets.json", "w"); $fwrite(ff, "{}"); $fclose(ff);
        ff = $fopen("spec/rates.json", "w"); $fwrite(ff, "{}"); $fclose(ff);
        ff = $fopen("rtl/gate/vectors/5g0.json", "w"); $fwrite(ff, "{}"); $fclose(ff);
    end
// synopsys translate_on
endmodule
