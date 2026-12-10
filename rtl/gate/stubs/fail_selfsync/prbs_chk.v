// The lead's failing stub: a self-synchronising checker. It predicts each bit from the ORDER bits it RECEIVED, so one
// flipped bit is counted again when it is used in the prediction of the bits after it (up to three times).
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
    reg [W-1:0]       diff;
    integer j, pc;
    wire [ORDER+W-1:0] full = {din, acc[ORDER+W-1:W]};

    wire [ORDER+W-1:0] ext = full;
    always @(ext) begin
        diff = {W{1'b0}};
        for (j = 0; j < W; j = j + 1)
            diff[j] = ext[ORDER + j] ^ ext[ORDER + j - TAP] ^ ext[j];
        pc = 0;
        for (j = 0; j < W; j = j + 1) pc = pc + diff[j];
    end

    assign err_count = err;
    assign synced = sy;

    always @(posedge clk) begin
        if (rst) begin
            acc <= {(ORDER+W){1'b0}}; cnt <= 8'd0; sy <= 1'b0; err <= 32'd0; st <= {ORDER{1'b0}};
        end else begin
            acc <= full;
            if (sy) begin
                err <= err + pc;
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
