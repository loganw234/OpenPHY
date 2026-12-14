// 5b/6b sub-block of the 8b/10b encoder (helper of enc8b10b and dec8b10b).
// x is the five-bit group EDCBA. k28 selects the control group K28. rd is the running disparity before the
// block (0 is RD-, 1 is RD+). w is the six-bit group in code word order: w[0] is a, the first bit sent.
// flip is 1 when the group is not balanced (the running disparity changes).
// Construction: each group has one word for RD-. A group that is not balanced, and D7, is sent as the
// complement of that word at RD+; every other group is the same at both disparities.
module enc6b (input [4:0] x, input k28, input rd, output [5:0] w, output flip);
    reg [5:0] s;       // the RD- word as the string abcdei, a first (leftmost)
    always @* begin
        case (x)
            5'd0:  s = 6'b100111;
            5'd1:  s = 6'b011101;
            5'd2:  s = 6'b101101;
            5'd3:  s = 6'b110001;
            5'd4:  s = 6'b110101;
            5'd5:  s = 6'b101001;
            5'd6:  s = 6'b011001;
            5'd7:  s = 6'b111000;
            5'd8:  s = 6'b111001;
            5'd9:  s = 6'b100101;
            5'd10: s = 6'b010101;
            5'd11: s = 6'b110100;
            5'd12: s = 6'b001101;
            5'd13: s = 6'b101100;
            5'd14: s = 6'b011100;
            5'd15: s = 6'b010111;
            5'd16: s = 6'b011011;
            5'd17: s = 6'b100011;
            5'd18: s = 6'b010011;
            5'd19: s = 6'b110010;
            5'd20: s = 6'b001011;
            5'd21: s = 6'b101010;
            5'd22: s = 6'b011010;
            5'd23: s = 6'b111010;
            5'd24: s = 6'b110011;
            5'd25: s = 6'b100110;
            5'd26: s = 6'b010110;
            5'd27: s = 6'b110110;
            5'd28: s = k28 ? 6'b001111 : 6'b001110;
            5'd29: s = 6'b101110;
            5'd30: s = 6'b011110;
            default: s = 6'b101011;
        endcase
    end
    wire [2:0] ones = s[0] + s[1] + s[2] + s[3] + s[4] + s[5];
    wire balanced = (ones == 3'd3);
    wire alt = ~balanced | (x == 5'd7);
    wire [5:0] v = (rd & alt) ? ~s : s;
    assign w = {v[0], v[1], v[2], v[3], v[4], v[5]};
    assign flip = ~balanced;
endmodule
