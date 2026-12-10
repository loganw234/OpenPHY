// The lead's failing stub: the passing pattern generator with a combinational loop on bit 0 of its output (from the
// verifier WD's stub of 2026-12-10). lp feeds itself through an OR and an AND; while rst is 0 it equals word[0], so the
// pattern is right and only Yosys's check -assert (L2) can see the loop. Everything else is the passing stub's.
module prbs_gen #(parameter W = 10, parameter ORDER = 7) (
    input          clk,
    input          rst,
    output [W-1:0] dout
);
    localparam TAP = (ORDER == 7) ? 6 : 28;
    reg [ORDER-1:0] st;
    reg [ORDER-1:0] s;
    reg [W-1:0]     word;
    reg             nb;
    integer j;

    always @(st) begin
        s = st;
        for (j = 0; j < W; j = j + 1) begin
            nb = s[ORDER - TAP] ^ s[0];
            word[j] = nb;
            s = {nb, s[ORDER-1:1]};
        end
    end

    wire lp = word[0] | (lp & rst);   // the loop: lp feeds itself
    assign dout = {word[W-1:1], lp};

    always @(posedge clk) begin
        if (rst) st <= {ORDER{1'b1}};
        else     st <= s;
    end
endmodule
