// Gate D, check L3 (round 7, GD7): with tb_chain, prints at every cycle out of reset the running disparity at every
// symbol of the three chains (every rd_next of every encoder and decoder), which tb_chain prints only at the end of
// the word. Sampled 3 ns after the falling edge, before tb_chain samples at 4 ns and before it can end the run.
//   Q <n> <encoder chain> <chain A> <chain B>
`timescale 1ns/1ps
module mon_chain;
    integer n;
    initial n = 0;
    always @(negedge tb_chain.clk) begin
        #3;
        if (tb_chain.rst === 1'b0) begin
            $display("Q %0d %h %h %h", n, tb_chain.erd, tb_chain.ard, tb_chain.brd);
            n = n + 1;
        end
    end
endmodule
