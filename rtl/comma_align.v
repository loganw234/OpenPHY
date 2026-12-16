// Comma aligner. W is the word width (10, 20 or 40). din holds W bits of the line per clock, bit 0 first, cut at
// any bit. The comma is the seven bits 0011111 or 1100000, first bit first (the start of K28.1, K28.5, K28.7).
// The first comma found sets the code word grid: the bit position of its first bit, modulo 10. From then on
// dout holds consecutive windows of W bits of the line that start on that grid, and aligned is 1.
// Timing: the comma's first bit is bit c of the line and its last bit is in word t (counting from the first
// clock after reset as 0). aligned is 0 up to the sample of word t+1 and 1 from the sample of word t+2 (two
// clocks after the word that completes the comma), and stays 1 until reset. dout in the sample of word t+2 is
// the window that starts in word t at bit c mod 10 of that word, so it lags the line by two words when c mod 10
// is 0 and by one word otherwise. After the lock the comma is not looked for again: a comma at another offset
// does nothing, there is no loss of lock, and the only way to align again is reset. Before aligned is 1, dout
// is the window taken with offset 0, the word two clocks before (0 in the first two samples after reset).
// A comma needs six bits of the word before: on the first word after reset there are none (the six bits there
// are reset zeros, not the line), and a comma is looked for only inside that word.
module comma_align #(parameter W = 10) (input clk, input rst, input [W-1:0] din,
                                        output reg [W-1:0] dout, output reg aligned);
    reg [W-1:0] pw;        // the word before
    reg         have_pw;   // 1 once a word has been taken after reset
    reg         locked;    // the grid is known
    reg [3:0]   off;       // the grid, as the bit of a word where windows start (0 to 9)

    // the line as seen now: the last six bits of the word before, then this word
    wire [W+5:0] v = {din, pw[W-1:W-6]};

    reg       found;
    reg [3:0] off_now;
    integer   i;
    always @* begin
        found = 1'b0;
        off_now = 4'd0;
        // the lowest start wins, so the loop runs from the top down
        for (i = W - 1; i >= 0; i = i - 1) begin
            if ((v[i +: 7] == 7'b1111100 || v[i +: 7] == 7'b0000011) && (have_pw || i >= 6)) begin
                found = 1'b1;
                off_now = (i + 4) % 10;
            end
        end
    end

    wire [2*W-1:0] cat = {din, pw};
    wire [2*W-1:0] win = cat >> off;

    always @(posedge clk) begin
        if (rst) begin
            pw      <= {W{1'b0}};
            have_pw <= 1'b0;
            locked  <= 1'b0;
            off     <= 4'd0;
            aligned <= 1'b0;
            dout    <= {W{1'b0}};
        end else begin
            pw      <= din;
            have_pw <= 1'b1;
            if (!locked && found) begin
                locked <= 1'b1;
                off    <= off_now;
            end
            aligned <= locked;
            dout    <= win[W-1:0];
        end
    end
endmodule
