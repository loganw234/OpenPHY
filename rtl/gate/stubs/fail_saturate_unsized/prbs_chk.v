// Round 8 (brief-GD8 H1, from the verifier WD7's a10): the passing checker with its count saturating at the top of 32
// bits, written with the unsized literal 'hFFFF_FFFF. Icarus reads the compare as meant; Yosys 0.71 builds it as the
// constant 0 (WD7's demo_sat), so the netlist is not the source, and the difference never reaches a line the gate prints
// (the count never passes 2^32). N1 refuses the literal by rule 10; nothing else is wrong.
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
    reg [ORDER-1:0]   s;
    reg [W-1:0]       expw, diff;
    reg               nb;
    integer j, pc;
    wire [ORDER+W-1:0] full = {din, acc[ORDER+W-1:W]};
    wire [32:0]        sum33 = err + pc;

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

    assign err_count = err;
    assign synced = sy;

    always @(posedge clk) begin
        if (rst) begin
            acc <= {(ORDER+W){1'b0}}; cnt <= 8'd0; sy <= 1'b0; err <= 32'd0; st <= {ORDER{1'b0}};
        end else begin
            acc <= full;
            if (sy) begin
                err <= (sum33 > 'hFFFF_FFFF) ? 32'hFFFF_FFFF : sum33[31:0];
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
