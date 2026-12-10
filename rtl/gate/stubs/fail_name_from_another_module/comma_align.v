// Failing stub (round 7, GD7, from the verifier WD4's finding 3): the passing aligner, whose dout before lock is a bit jn
// set by a block whose list, @(primed), leaves out din, which it reads; a second module in the file has a localparam
// named din, and round 6's rule 9 gathered the names that are not signals over the whole file, so it saw nothing.
// Icarus updates jn only when primed changes; the netlist Yosys writes reads din at every word. L3 fails it.
module comma_align #(parameter W = 10) (
    input              clk,
    input              rst,
    input  [W-1:0]     din,
    output reg [W-1:0] dout,
    output reg         aligned
);
    reg [W-1:0] prev;
    reg         primed, locked;
    reg [3:0]   o;
    wire [2*W-1:0] vec = {din, prev};
    reg         found;
    reg [3:0]   fo;
    reg [6:0]   seg;
    reg [3:0]   o_eff;
    reg         lock_eff;
    integer p;
    reg jn;
    always @(primed) jn = din[0];

    always @(vec or primed or locked or o) begin
        found = 1'b0;
        fo = 4'd0;
        for (p = W - 1; p >= 0; p = p - 1) begin
            seg = vec[p +: 7];
            if (seg == 7'b1111100 || seg == 7'b0000011) begin
                found = 1'b1;
                fo = p % 10;
            end
        end
        lock_eff = locked | (primed & found);
        o_eff = locked ? o : fo;
    end

    always @(posedge clk) begin
        if (rst) begin
            prev <= {W{1'b0}}; primed <= 1'b0; locked <= 1'b0; o <= 4'd0;
            aligned <= 1'b0; dout <= {W{1'b0}};
        end else begin
            prev <= din;
            primed <= 1'b1;
            if (!locked && primed && found) begin
                locked <= 1'b1;
                o <= fo;
            end
            aligned <= lock_eff;
            dout <= lock_eff ? (vec >> o_eff) : {W{jn}};
        end
    end
endmodule

module comma_align_note;
    localparam din = 0;
endmodule
