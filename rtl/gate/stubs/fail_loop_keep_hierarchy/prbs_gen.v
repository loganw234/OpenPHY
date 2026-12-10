// Failing stub (round 6, from the verifier WD3's): fail_loop_through_helper with the helper marked (* keep_hierarchy *). Yosys does not flatten it, so L2 passes; N1 refuses the attribute.
// The lead's failing stub: fail_comb_loop with the loop passed through a one-line helper module (from the verifier
// WD2's stub of 2026-12-10). Neither module holds a loop on its own, so check -assert run module by module passes it;
// on the flattened design it fails. The pattern is right, so only L2 can see it. Everything else is the passing stub's.
module prbs_gen #(parameter W = 10, parameter ORDER = 7) (
    input          clk,
    input          rst,
    output [W-1:0] dout
);
    localparam TAP = (ORDER == 7) ? 6 : 28;
    reg [ORDER-1:0] st;
    reg [ORDER-1:0] s;
    reg [W-1:0]     word;
    reg             nb;
    integer j;

    always @(st) begin
        s = st;
        for (j = 0; j < W; j = j + 1) begin
            nb = s[ORDER - TAP] ^ s[0];
            word[j] = nb;
            s = {nb, s[ORDER-1:1]};
        end
    end

    wire lp, lq;
    loop_pass u (.a(lq), .y(lp));
    assign lq = word[0] | (lp & rst);   // the loop: lp feeds itself through u
    assign dout = {word[W-1:1], lp};

    always @(posedge clk) begin
        if (rst) st <= {ORDER{1'b1}};
        else     st <= s;
    end
endmodule

(* keep_hierarchy *) module loop_pass (input a, output y);
    assign y = a;
endmodule
