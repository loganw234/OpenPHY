// The lead's passing stub of parcel D's gate: the pattern generator. ORDER 7 (b[n] = b[n-6] ^ b[n-7]) or 31 (b[n] = b[n-28] ^ b[n-31]).
// The register holds the last ORDER bits, oldest at bit 0, all ones after reset; dout is the next W bits, bit 0 first.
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

    assign dout = word;

    always @(posedge clk) begin
        if (rst) st <= {ORDER{1'b1}};
        else     st <= s;
    end
endmodule
