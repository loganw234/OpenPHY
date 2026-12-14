// Pattern generator. ORDER is 7 or 31. Pattern bit n is bit n-6 XOR bit n-7 (ORDER 7) or bit n-28 XOR bit n-31
// (ORDER 31), from a history of all ones: the register is all ones in reset and the first bit sent is the first
// one computed. This is the sense that is NOT inverted (the 31-bit pattern holds a run of 31 ones). dout is the
// next W bits of the pattern, bit 0 first, and is a function of the register only: in the cycle before the
// first clock edge after reset is released it holds bits 0 to W-1.
module prbs_gen #(parameter W = 10, parameter ORDER = 7) (input clk, input rst, output [W-1:0] dout);
    localparam TAP = (ORDER == 7) ? 6 : 28;   // the pattern bit n-TAP is the other one in the sum

    // the history (oldest bit first) followed by the next W bits
    function [ORDER+W-1:0] extend;
        input [ORDER-1:0] h;
        reg [ORDER+W-1:0] s;
        integer m;
        begin
            s = {(ORDER+W){1'b0}};
            s[ORDER-1:0] = h;
            for (m = 0; m < W; m = m + 1)
                s[ORDER+m] = s[m] ^ s[ORDER-TAP+m];
            extend = s;
        end
    endfunction

    reg  [ORDER-1:0]   h;
    wire [ORDER+W-1:0] s = extend(h);
    assign dout = s[ORDER +: W];

    always @(posedge clk) begin
        if (rst) h <= {ORDER{1'b1}};
        else     h <= s[W +: ORDER];
    end
endmodule
