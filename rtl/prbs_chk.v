// Pattern checker. ORDER is 7 or 31; the pattern is the one prbs_gen makes (pattern bit n is bit n-6 XOR bit n-7,
// or bit n-28 XOR bit n-31; not inverted).
// It takes the first SEED words after reset as the history of the pattern (SEED is the number of words that hold
// at least ORDER bits: 1 for ORDER 7, and 4, 2 or 1 words for ORDER 31 at W of 10, 20 or 40), does not check
// them, and from then on runs its own copy of the pattern from that history: it never predicts a bit from a
// bit it received, so one flipped bit counts once and a burst counts every bit of it, whatever its length.
// synced is 1 from the clock after the last seed word, and stays 1 until reset. err_count counts, from the first
// word after the seed, every received bit that differs from the pattern, saturating at 2^32-1; it is not
// cleared except by reset. An error in the seed words locks the checker to a wrong pattern (nothing detects
// that), and a slip of the line is not followed: reset is the only way to lock again.
module prbs_chk #(parameter W = 10, parameter ORDER = 7) (input clk, input rst, input [W-1:0] din,
                                                          output [31:0] err_count, output synced);
    localparam TAP  = (ORDER == 7) ? 6 : 28;
    localparam SEED = (ORDER + W - 1) / W;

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

    function [6:0] ones_in;
        input [W-1:0] v;
        integer m;
        begin
            ones_in = 7'd0;
            for (m = 0; m < W; m = m + 1)
                ones_in = ones_in + v[m];
        end
    endfunction

    reg  [ORDER-1:0] h;        // the last ORDER bits: received ones while seeding, then the pattern's own
    reg  [2:0]       seeded;   // seed words taken
    reg              locked;
    reg  [31:0]      count;

    wire [ORDER+W-1:0] s    = extend(h);
    wire [W-1:0]       diff = din ^ s[ORDER +: W];
    wire [32:0]        sum  = {1'b0, count} + {26'd0, ones_in(diff)};
    wire [ORDER+W-1:0] ld   = {din, h};

    always @(posedge clk) begin
        if (rst) begin
            h      <= {ORDER{1'b0}};
            seeded <= 3'd0;
            locked <= 1'b0;
            count  <= 32'd0;
        end else if (!locked) begin
            h      <= ld[W +: ORDER];
            seeded <= seeded + 3'd1;
            if (seeded == SEED - 1) locked <= 1'b1;
        end else begin
            h      <= s[W +: ORDER];
            count  <= sum[32] ? 32'hFFFF_FFFF : sum[31:0];
        end
    end

    assign err_count = count;
    assign synced    = locked;
endmodule
