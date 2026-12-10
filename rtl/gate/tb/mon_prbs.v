// Gate D, check L3 (round 7, GD7): with tb_prbs, prints at every cycle out of reset, in every scenario, every output of
// the pattern generator and checker, so that the parcel's source and the netlist Yosys wrote are compared output for
// output and cycle for cycle (tb_prbs itself prints the generator's words of scenario 0 and a count per scenario).
// Sampled 3 ns after the falling edge, before tb_prbs samples at 4 ns and before it can end the run.
//   Q <n> <generator word> <err_count> <synced>
`timescale 1ns/1ps
module mon_prbs;
    integer n;
    initial n = 0;
    always @(negedge tb_prbs.clk) begin
        #3;
        if (tb_prbs.rst === 1'b0) begin
            $display("Q %0d %h %h %b", n, tb_prbs.gw, tb_prbs.ec, tb_prbs.sy);
            n = n + 1;
        end
    end
endmodule
