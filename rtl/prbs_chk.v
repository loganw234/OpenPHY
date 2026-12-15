// Pattern checker. ORDER is 7 or 31; the pattern is the one prbs_gen makes (pattern bit n is bit n-6 XOR bit n-7,
// or bit n-28 XOR bit n-31; not inverted).
// It locks to the pattern from the first ORDER bits it receives after reset (bit 0 of the first word is the
// first bit). They are in the first SEED words (SEED is the number of words that hold at least ORDER bits: 1 for
// ORDER 7, and 4, 2 or 1 words for ORDER 31 at W of 10, 20 or 40). The other bits of the seed words are not
// checked: the checker runs the pattern on from the first ORDER bits by its own recurrence to the end of the
// seed words, and from then on runs its own copy: it never predicts a bit from a bit it received, so one flipped
// bit counts once and a burst counts every bit of it, whatever its length.
// First ORDER bits that are all zeros are no state of the pattern (it never holds ORDER zeros in a row): the
// checker does not lock on them, and takes the next SEED words as the seed in the same way. So a line stuck at
// zero never sets synced.
// synced is 1 from the clock after the seed words it locked on, and stays 1 until reset. err_count counts, from
// the first word after those seed words, every received bit that differs from the pattern, saturating at
// 2^32-1; it is not cleared except by reset.
// Limits: an error among the first ORDER bits locks the checker to a wrong pattern (nothing detects that; the
// count then rises), an error in the other bits of the seed words is not seen, and a slip of the line is not
// followed. A line of zeros that ends inside the first ORDER bits of a block, followed by the pattern taken up in
// mid-sequence, locks it on a history the pattern does not follow: it counts with no error put in (rtl/README.md,
// "Costs and limits"; held by no test). Reset is the only way to lock again.
module prbs_chk #(parameter W = 10, parameter ORDER = 7) (input clk, input rst, input [W-1:0] din,
                                                          output [31:0] err_count, output synced);
    localparam TAP  = (ORDER == 7) ? 6 : 28;
    localparam SEED = (ORDER + W - 1) / W;    // the words that hold the first ORDER bits
    localparam SKIP = SEED * W - ORDER;       // the bits of the seed words after the first ORDER (not checked)

    // the history h (oldest bit first) followed by the next W bits of the pattern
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

    // the last ORDER bits once the pattern has run on SKIP bits from the history h
    function [ORDER-1:0] advance;
        input [ORDER-1:0] h;
        reg [ORDER+SKIP-1:0] s;
        integer m;
        begin
            s = {(ORDER+SKIP){1'b0}};
            s[ORDER-1:0] = h;
            for (m = 0; m < SKIP; m = m + 1)
                s[ORDER+m] = s[m] ^ s[ORDER-TAP+m];
            advance = s[SKIP +: ORDER];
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

    reg  [ORDER-1:0] h;        // while seeding: the first ORDER bits as they arrive; then the pattern's last ORDER
    reg  [2:0]       seeded;   // seed words taken
    reg              locked;
    reg  [31:0]      count;

    wire [ORDER+W-1:0] s    = extend(h);
    wire [W-1:0]       diff = din ^ s[ORDER +: W];
    wire [32:0]        sum  = {1'b0, count} + {26'd0, ones_in(diff)};

    // the first ORDER bits, those of this word taken from din: bit p is bit p mod W of seed word p / W
    reg [ORDER-1:0] first;
    integer p;
    always @* begin
        first = h;
        for (p = 0; p < ORDER; p = p + 1)
            if (seeded == p / W) first[p] = din[p % W];
    end

    always @(posedge clk) begin
        if (rst) begin
            h      <= {ORDER{1'b0}};
            seeded <= 3'd0;
            locked <= 1'b0;
            count  <= 32'd0;
        end else if (!locked) begin
            if (seeded != SEED - 1) begin
                h      <= first;
                seeded <= seeded + 3'd1;
            end else if (first == {ORDER{1'b0}}) begin
                h      <= {ORDER{1'b0}};       // no state of the pattern: the next SEED words are the seed
                seeded <= 3'd0;
            end else begin
                h      <= advance(first);
                locked <= 1'b1;
            end
        end else begin
            h      <= s[W +: ORDER];
            count  <= sum[32] ? 32'hFFFF_FFFF : sum[31:0];
        end
    end

    assign err_count = count;
    assign synced    = locked;
endmodule
