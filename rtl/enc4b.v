// 3b/4b sub-block of the 8b/10b encoder (helper of enc8b10b and dec8b10b).
// y is the three-bit group HGF. k selects the control column. rd1 is the running disparity after the 5b/6b block.
// a7 asks for the alternate seven (D.x.A7) in the data column; the control column always has it.
// w is the four-bit group in code word order: w[0] is f, w[3] is j. flip is 1 when the group is not balanced.
// Construction: each group has one word for RD-. A group that is not balanced, D.x.3, and every control group
// is sent as the complement of that word at RD+; the other data groups are the same at both disparities.
module enc4b (input [2:0] y, input k, input rd1, input a7, output [3:0] w, output flip);
    reg [3:0] s;       // the RD- word as the string fghj, f first (leftmost)
    always @* begin
        if (k) begin
            case (y)
                3'd0:    s = 4'b1011;
                3'd1:    s = 4'b0110;
                3'd2:    s = 4'b1010;
                3'd3:    s = 4'b1100;
                3'd4:    s = 4'b1101;
                3'd5:    s = 4'b0101;
                3'd6:    s = 4'b1001;
                default: s = 4'b0111;
            endcase
        end else begin
            case (y)
                3'd0:    s = 4'b1011;
                3'd1:    s = 4'b1001;
                3'd2:    s = 4'b0101;
                3'd3:    s = 4'b1100;
                3'd4:    s = 4'b1101;
                3'd5:    s = 4'b1010;
                3'd6:    s = 4'b0110;
                default: s = a7 ? 4'b0111 : 4'b1110;
            endcase
        end
    end
    wire [2:0] ones = s[0] + s[1] + s[2] + s[3];
    wire balanced = (ones == 3'd2);
    wire alt = k | ~balanced | (y == 3'd3);
    wire [3:0] v = (rd1 & alt) ? ~s : s;
    assign w = {v[0], v[1], v[2], v[3]};
    assign flip = ~balanced;
endmodule
