// Failing stub (round 6): the passing aligner whose combinational block reads found before it writes it (found = found & 1'b0: the value is 0 either way). Icarus holds the old value for the read, the synthesis has none. N1 refuses the read.
// The lead's passing stub of parcel D's gate: the comma aligner. Word width W is a multiple of 10.
// It locks on the first seven-bit comma (0011111 or 1100000, first bit first) and then never moves until reset.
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

    always @(vec or primed or locked or o) begin
        found = found & 1'b0;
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
            dout <= lock_eff ? (vec >> o_eff) : {W{1'b0}};
        end
    end
endmodule
