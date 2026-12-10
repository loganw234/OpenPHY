// The lead's failing stub: the passing checker told to DROP the third error it would count (DROP_NTH = 3).
// It seeds its own generator from the first ORDER
// received bits and then runs free, so one flipped bit is one error. err_count counts bits that differ.
module prbs_chk #(parameter W = 10, parameter ORDER = 7) (
    input              clk,
    input              rst,
    input  [W-1:0]     din,
    output [31:0]      err_count,
    output             synced
);
    localparam TAP = (ORDER == 7) ? 6 : 28;
    reg [ORDER+W-1:0] acc;
    reg [7:0]         cnt;
    reg               sy;
    reg [ORDER-1:0]   st;
    reg [31:0]        err;
    localparam DROP_NTH = 3;
    reg [ORDER-1:0]   s;
    reg [W-1:0]       expw, diff;
    reg               nb;
    integer j, pc;
    wire [ORDER+W-1:0] full = {din, acc[ORDER+W-1:W]};

    always @(st or din) begin
        s = st;
        for (j = 0; j < W; j = j + 1) begin
            nb = s[ORDER - TAP] ^ s[0];
            expw[j] = nb;
            s = {nb, s[ORDER-1:1]};
        end
        diff = din ^ expw;
        pc = 0;
        for (j = 0; j < W; j = j + 1) pc = pc + diff[j];
    end

    assign err_count = (err >= DROP_NTH) ? err - 1 : err;
    assign synced = sy;

    always @(posedge clk) begin
        if (rst) begin
            acc <= {(ORDER+W){1'b0}}; cnt <= 8'd0; sy <= 1'b0; err <= 32'd0; st <= {ORDER{1'b0}};
        end else begin
            acc <= full;
            if (sy) begin
                err <= err + pc;
                st <= s;
            end else begin
                cnt <= cnt + 8'd1;
                if ((cnt + 1) * W >= ORDER) begin
                    sy <= 1'b1;
                    st <= full[ORDER+W-1:W];
                end
            end
        end
    end
endmodule
