// Parcel D's own testbench for the checker's saturation, on the source only (it sets the counter by its
// hierarchical name, which a netlist does not keep). The generator feeds the checker; at cycle 20 the counter is set to
// 2^32-16; at cycle 30 five bits of the word are flipped, at cycles 40 and 50 ten each.
// Lines: Z t err_count(decimal).
`timescale 1ns/1ps
module t_sat;
    reg clk, rst;
    reg [9:0] cmask;
    wire [9:0] gw;
    wire [9:0] cd = gw ^ cmask;
    wire [31:0] ec;
    wire sy;
    integer t;

    prbs_gen #(.W(10), .ORDER(7)) g (.clk(clk), .rst(rst), .dout(gw));
    prbs_chk #(.W(10), .ORDER(7)) c (.clk(clk), .rst(rst), .din(cd), .err_count(ec), .synced(sy));

    initial clk = 1'b0;
    always #5 clk = ~clk;

    initial begin
        rst = 1'b1; cmask = 0;
        @(negedge clk);
        @(negedge clk);
        for (t = 0; t < 60; t = t + 1) begin
            @(negedge clk);
            if (t == 0) rst = 1'b0;
            if (t == 20) c.count = 32'hFFFFFFF0;
            cmask = (t == 30) ? 10'h01F : (t == 40 || t == 50) ? 10'h3FF : 10'h000;
            #4;
            $display("Z %0d %0d", t, ec);
        end
        $finish;
    end
endmodule
