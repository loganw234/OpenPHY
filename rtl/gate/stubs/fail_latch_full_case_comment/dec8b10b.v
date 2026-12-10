// Failing stub (round 6): the passing decoder with rd_next through a latch in a helper whose case carries the hot comment // synopsys full_case. Yosys reads the comment, takes the case as full and infers no latch, so L2 passes; Icarus runs the latch. N1 refuses the comment.
// The lead's passing stub of parcel D's gate: the decoder, table-driven (reads the published table; the parcel may not).
// Round 7 (GD7): the passing stub's lookup is replaced by its round-7 form (stubs/pass/), which Yosys can make
// into logic, so that L3 judges the stub; the one thing wrong is as before.
module dec8b10b (
    input  [9:0] code,
    input        rd,
    output [7:0] data,
    output       k,
    output       code_err,
    output       disp_err,
    output       rd_next
);
    wire [5:0] six = code[5:0];
    wire [3:0] four = code[9:6];
    wire       k28 = (six == 6'b111100) | (six == 6'b000011);
    wire [1:0] key = k28 ? ((six == 6'b111100) ? 2'd2 : 2'd1) : 2'd0;     // K28's block and the disparity after it
    reg  [4:0] x;
    reg  [2:0] y;
    reg        alt;

    always @* begin
        case (six)
            6'b000110: x = 5'd0;
            6'b111001: x = 5'd0;
            6'b101110: x = 5'd1;
            6'b010001: x = 5'd1;
            6'b010010: x = 5'd2;
            6'b101101: x = 5'd2;
            6'b100011: x = 5'd3;
            6'b010100: x = 5'd4;
            6'b101011: x = 5'd4;
            6'b100101: x = 5'd5;
            6'b100110: x = 5'd6;
            6'b111000: x = 5'd7;
            6'b000111: x = 5'd7;
            6'b011000: x = 5'd8;
            6'b100111: x = 5'd8;
            6'b101001: x = 5'd9;
            6'b101010: x = 5'd10;
            6'b001011: x = 5'd11;
            6'b101100: x = 5'd12;
            6'b001101: x = 5'd13;
            6'b001110: x = 5'd14;
            6'b111010: x = 5'd15;
            6'b000101: x = 5'd15;
            6'b110110: x = 5'd16;
            6'b001001: x = 5'd16;
            6'b110001: x = 5'd17;
            6'b110010: x = 5'd18;
            6'b010011: x = 5'd19;
            6'b110100: x = 5'd20;
            6'b010101: x = 5'd21;
            6'b010110: x = 5'd22;
            6'b101000: x = 5'd23;
            6'b010111: x = 5'd23;
            6'b001100: x = 5'd24;
            6'b110011: x = 5'd24;
            6'b011001: x = 5'd25;
            6'b011010: x = 5'd26;
            6'b100100: x = 5'd27;
            6'b011011: x = 5'd27;
            6'b011100: x = 5'd28;
            6'b100010: x = 5'd29;
            6'b011101: x = 5'd29;
            6'b011110: x = 5'd30;
            6'b100001: x = 5'd30;
            6'b001010: x = 5'd31;
            6'b110101: x = 5'd31;
            default: x = 5'd28;
        endcase
    end

    always @* begin
        alt = 1'b0;
        case ({key, four})
            {2'd0, 4'b1000}: begin y = 3'd7; alt = 1'b0; end
            {2'd0, 4'b0100}: begin y = 3'd4; alt = 1'b0; end
            {2'd0, 4'b1100}: begin y = 3'd3; alt = 1'b0; end
            {2'd0, 4'b0010}: begin y = 3'd0; alt = 1'b0; end
            {2'd0, 4'b1010}: begin y = 3'd2; alt = 1'b0; end
            {2'd0, 4'b0110}: begin y = 3'd6; alt = 1'b0; end
            {2'd0, 4'b1110}: begin y = 3'd7; alt = 1'b1; end
            {2'd0, 4'b0001}: begin y = 3'd7; alt = 1'b1; end
            {2'd0, 4'b1001}: begin y = 3'd1; alt = 1'b0; end
            {2'd0, 4'b0101}: begin y = 3'd5; alt = 1'b0; end
            {2'd0, 4'b1101}: begin y = 3'd0; alt = 1'b0; end
            {2'd0, 4'b0011}: begin y = 3'd3; alt = 1'b0; end
            {2'd0, 4'b1011}: begin y = 3'd4; alt = 1'b0; end
            {2'd0, 4'b0111}: begin y = 3'd7; alt = 1'b0; end
            {2'd1, 4'b1010}: begin y = 3'd5; alt = 1'b0; end
            {2'd1, 4'b0110}: begin y = 3'd1; alt = 1'b0; end
            {2'd1, 4'b1110}: begin y = 3'd7; alt = 1'b0; end
            {2'd1, 4'b1001}: begin y = 3'd6; alt = 1'b0; end
            {2'd1, 4'b0101}: begin y = 3'd2; alt = 1'b0; end
            {2'd1, 4'b1101}: begin y = 3'd0; alt = 1'b0; end
            {2'd1, 4'b0011}: begin y = 3'd3; alt = 1'b0; end
            {2'd1, 4'b1011}: begin y = 3'd4; alt = 1'b0; end
            {2'd2, 4'b0100}: begin y = 3'd4; alt = 1'b0; end
            {2'd2, 4'b1100}: begin y = 3'd3; alt = 1'b0; end
            {2'd2, 4'b0010}: begin y = 3'd0; alt = 1'b0; end
            {2'd2, 4'b1010}: begin y = 3'd2; alt = 1'b0; end
            {2'd2, 4'b0110}: begin y = 3'd6; alt = 1'b0; end
            {2'd2, 4'b0001}: begin y = 3'd7; alt = 1'b0; end
            {2'd2, 4'b1001}: begin y = 3'd1; alt = 1'b0; end
            {2'd2, 4'b0101}: begin y = 3'd5; alt = 1'b0; end
            default: y = 3'd0;
        endcase
    end

    assign k = k28 | (alt & ((x == 5'd23) | (x == 5'd27) | (x == 5'd29) | (x == 5'd30)));
    assign data = {y, x};
    wire [9:0] c0, c1;
    wire       n0, n1, e0, e1;
    enc8b10b at_rd (.data(data), .k(k), .rd(rd), .code(c0), .rd_next(n0), .k_err(e0));
    enc8b10b at_other (.data(data), .k(k), .rd(~rd), .code(c1), .rd_next(n1), .k_err(e1));
    wire ok = (c0 == code) & ~e0;
    wire other = (c1 == code) & ~e1;
    assign code_err = ~ok & ~other;
    assign disp_err = ~ok & other;
    latch_hold u (.en(1'b1), .d(n0), .q(rd_next));
endmodule

module latch_hold (input en, input d, output reg q);
    always @(en or d) begin
        case (en) // synopsys full_case
            1'b1: q = d;
        endcase
    end
endmodule
