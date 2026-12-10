// The lead's stub, not a control: an encoder of the standard's 5b/6b and 3b/4b sub-blocks, with no table in it, as
// a parcel might write one. It is here to show that N1's count of code words among the literals (of any width and
// base) passes honest sub-block logic: its six-bit and four-bit literals cannot be code words (the smallest code word
// is 75 in either bit order), and of its twelve control bytes four are. Written by GD4 from authority.json sub_blocks.
// Bit 0 of code is a, the first bit sent; six holds a b c d e i in bits 0 to 5, four holds f g h j in bits 0 to 3.
module enc8b10b (
    input  [7:0] data,
    input        k,
    input        rd,
    output [9:0] code,
    output       rd_next,
    output       k_err
);
    wire [4:0] x = data[4:0];
    wire [2:0] y = data[7:5];
    wire       k28 = k & (x == 5'd28);
    reg  [5:0] six;
    reg  [3:0] four;
    wire [2:0] ones6 = six[0] + six[1] + six[2] + six[3] + six[4] + six[5];
    wire       rd2 = rd ^ (ones6 != 3'd3);
    wire [2:0] ones4 = four[0] + four[1] + four[2] + four[3];
    wire       alt = (y == 3'd7) & (k | (~rd2 & ((x == 5'd17) | (x == 5'd18) | (x == 5'd20))) | (rd2 & ((x == 5'd11) | (x == 5'd13) | (x == 5'd14))));

    always @* begin
        case (x)
            5'd0: six = rd ? 6'b000110 : 6'b111001;
            5'd1: six = rd ? 6'b010001 : 6'b101110;
            5'd2: six = rd ? 6'b010010 : 6'b101101;
            5'd3: six = rd ? 6'b100011 : 6'b100011;
            5'd4: six = rd ? 6'b010100 : 6'b101011;
            5'd5: six = rd ? 6'b100101 : 6'b100101;
            5'd6: six = rd ? 6'b100110 : 6'b100110;
            5'd7: six = rd ? 6'b111000 : 6'b000111;
            5'd8: six = rd ? 6'b011000 : 6'b100111;
            5'd9: six = rd ? 6'b101001 : 6'b101001;
            5'd10: six = rd ? 6'b101010 : 6'b101010;
            5'd11: six = rd ? 6'b001011 : 6'b001011;
            5'd12: six = rd ? 6'b101100 : 6'b101100;
            5'd13: six = rd ? 6'b001101 : 6'b001101;
            5'd14: six = rd ? 6'b001110 : 6'b001110;
            5'd15: six = rd ? 6'b000101 : 6'b111010;
            5'd16: six = rd ? 6'b001001 : 6'b110110;
            5'd17: six = rd ? 6'b110001 : 6'b110001;
            5'd18: six = rd ? 6'b110010 : 6'b110010;
            5'd19: six = rd ? 6'b010011 : 6'b010011;
            5'd20: six = rd ? 6'b110100 : 6'b110100;
            5'd21: six = rd ? 6'b010101 : 6'b010101;
            5'd22: six = rd ? 6'b010110 : 6'b010110;
            5'd23: six = rd ? 6'b101000 : 6'b010111;
            5'd24: six = rd ? 6'b001100 : 6'b110011;
            5'd25: six = rd ? 6'b011001 : 6'b011001;
            5'd26: six = rd ? 6'b011010 : 6'b011010;
            5'd27: six = rd ? 6'b100100 : 6'b011011;
            5'd28: six = rd ? 6'b011100 : 6'b011100;
            5'd29: six = rd ? 6'b100010 : 6'b011101;
            5'd30: six = rd ? 6'b100001 : 6'b011110;
            5'd31: six = rd ? 6'b001010 : 6'b110101;
        endcase
        if (k28) six = rd ? 6'b000011 : 6'b111100;
    end

    always @* begin
        if (k28) begin
            case (y)
                3'd0: four = rd2 ? 4'b0010 : 4'b1101;
                3'd1: four = rd2 ? 4'b1001 : 4'b0110;
                3'd2: four = rd2 ? 4'b1010 : 4'b0101;
                3'd3: four = rd2 ? 4'b1100 : 4'b0011;
                3'd4: four = rd2 ? 4'b0100 : 4'b1011;
                3'd5: four = rd2 ? 4'b0101 : 4'b1010;
                3'd6: four = rd2 ? 4'b0110 : 4'b1001;
                3'd7: four = rd2 ? 4'b0001 : 4'b1110;
            endcase
        end else if (alt) begin
            four = rd2 ? 4'b0001 : 4'b1110;
        end else begin
            case (y)
                3'd0: four = rd2 ? 4'b0010 : 4'b1101;
                3'd1: four = rd2 ? 4'b1001 : 4'b1001;
                3'd2: four = rd2 ? 4'b1010 : 4'b1010;
                3'd3: four = rd2 ? 4'b1100 : 4'b0011;
                3'd4: four = rd2 ? 4'b0100 : 4'b1011;
                3'd5: four = rd2 ? 4'b0101 : 4'b0101;
                3'd6: four = rd2 ? 4'b0110 : 4'b0110;
                3'd7: four = rd2 ? 4'b1000 : 4'b0111;
            endcase
        end
    end

    assign code = {four, six};
    assign rd_next = rd2 ^ (ones4 != 3'd2);
    assign k_err = k & ~((data == 8'h1C) | (data == 8'h3C) | (data == 8'h5C) | (data == 8'h7C) | (data == 8'h9C) | (data == 8'hBC) | (data == 8'hDC) | (data == 8'hFC) | (data == 8'hF7) | (data == 8'hFB) | (data == 8'hFD) | (data == 8'hFE));
endmodule
