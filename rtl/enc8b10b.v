// 8b/10b encoder, combinational. code = {j,h,g,f,i,e,d,c,b,a}, bit 0 (a) is sent first.
// rd is the running disparity before the symbol (0 is RD-, 1 is RD+); rd_next is the one after it.
// k = 1 asks for a control symbol: the twelve valid ones are K28.0 to K28.7, K23.7, K27.7, K29.7 and K30.7.
// Any other data with k = 1 sets k_err; code and rd_next are then those of the data group with the control
// column's 3b/4b group, a defined value that means nothing.
// The code is built from the two sub-blocks (enc6b, enc4b) and the disparity rule, with no table of whole words.
module enc8b10b (input [7:0] data, input k, input rd,
                 output [9:0] code, output rd_next, output k_err);
    wire [4:0] x = data[4:0];
    wire [2:0] y = data[7:5];
    wire is_k28 = (x == 5'd28);
    wire is_k_other = (y == 3'd7) & ((x == 5'd23) | (x == 5'd27) | (x == 5'd29) | (x == 5'd30));
    wire [5:0] w6;
    wire f6;
    enc6b u6 (.x(x), .k28(k & is_k28), .rd(rd), .w(w6), .flip(f6));
    wire rd1 = rd ^ f6;
    // the data column uses the alternate seven where the plain one would make a run of five equal bits
    wire a7 = (y == 3'd7) & ((~rd1 & ((x == 5'd17) | (x == 5'd18) | (x == 5'd20))) |
                             ( rd1 & ((x == 5'd11) | (x == 5'd13) | (x == 5'd14))));
    wire [3:0] w4;
    wire f4;
    enc4b u4 (.y(y), .k(k), .rd1(rd1), .a7(a7), .w(w4), .flip(f4));
    assign code = {w4, w6};
    assign rd_next = rd1 ^ f4;
    assign k_err = k & ~(is_k28 | is_k_other);
endmodule
