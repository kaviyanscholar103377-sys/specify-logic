// tb_controller.v - self-checking testbench for controller.v
//
// Part 1: all 16 truth-table rows from input/practice-data.csv
// Part 2: validation cases V01-V03 (normal, missing input, constraint violation)
//
// Run (Icarus Verilog):
//   iverilog -g2012 -o sim rtl/controller.v tb/tb_controller.v
//   vvp sim | tee results/sim_log.txt
// Waveform: results/controller.vcd (open with GTKWave)

`timescale 1ns/1ps

module tb_controller;

    reg  clk = 0;
    reg  reset, enable, input_a, input_b;
    wire y;

    integer pass_count = 0;
    integer fail_count = 0;

    controller dut (
        .clk(clk), .reset(reset), .enable(enable),
        .input_a(input_a), .input_b(input_b), .y(y)
    );

    always #5 clk = ~clk;   // 10 ns period

    // Apply inputs on the falling edge, sample y after the next rising edge
    task apply_and_check(
        input [8*4-1:0] id,
        input r, input e, input a, input b,
        input exp
    );
        begin
            @(negedge clk);
            reset = r; enable = e; input_a = a; input_b = b;
            @(posedge clk); #1;
            if (y === exp) begin
                pass_count = pass_count + 1;
                $display("%0t ns  %s  reset=%b enable=%b a=%b b=%b  expected=%b observed=%b  PASS",
                         $time, id, r, e, a, b, exp, y);
            end else begin
                fail_count = fail_count + 1;
                $display("%0t ns  %s  reset=%b enable=%b a=%b b=%b  expected=%b observed=%b  FAIL",
                         $time, id, r, e, a, b, exp, y);
            end
        end
    endtask

    initial begin
        $dumpfile("results/controller.vcd");
        $dumpvars(0, tb_controller);

        // Power-up: hold reset for two cycles so y is defined
        reset = 1; enable = 0; input_a = 0; input_b = 0;
        repeat (2) @(posedge clk);
        #1 $display("%0t ns  INIT  reset held 2 cycles, y=%b", $time, y);

        $display("---- Part 1: truth table (input/practice-data.csv) ----");
        //                 id     r  e  a  b  expected
        apply_and_check("T01", 0, 0, 0, 0, 0);
        apply_and_check("T02", 0, 0, 0, 1, 0);
        apply_and_check("T03", 0, 0, 1, 0, 0);
        apply_and_check("T04", 0, 0, 1, 1, 0);
        apply_and_check("T05", 0, 1, 0, 0, 0);
        apply_and_check("T06", 0, 1, 0, 1, 0);
        apply_and_check("T07", 0, 1, 1, 0, 0);
        apply_and_check("T08", 0, 1, 1, 1, 1);
        apply_and_check("T09", 1, 0, 0, 0, 0);
        apply_and_check("T10", 1, 0, 0, 1, 0);
        apply_and_check("T11", 1, 0, 1, 0, 0);
        apply_and_check("T12", 1, 0, 1, 1, 0);
        apply_and_check("T13", 1, 1, 0, 0, 0);
        apply_and_check("T14", 1, 1, 0, 1, 0);
        apply_and_check("T15", 1, 1, 1, 0, 0);
        apply_and_check("T16", 1, 1, 1, 1, 0);

        $display("---- Part 2: validation cases ----");
        // V01 normal input: reset=0 enable=1 a=1 b=1 -> 1
        apply_and_check("V01", 0, 1, 1, 1, 1'b1);

        // V02a missing input: input_b undriven (X) while enabled -> y must be X
        apply_and_check("V02a", 0, 1, 1, 1'bx, 1'bx);
        // V02b missing input under reset: reset dominates -> 0
        apply_and_check("V02b", 1, 1, 1, 1'bx, 1'b0);

        // V03 constraint violation: input_a = 2 (non-binary). A 1-bit port
        // truncates 2'b10 to 1'b0, so hardware sees a=0 and y=0. The value is
        // NOT a legal input; it is rejected by scripts/check_inputs.py.
        apply_and_check("V03", 0, 1, 2, 1, 1'b0);

        $display("---- Summary: %0d PASS, %0d FAIL ----", pass_count, fail_count);
        $finish;
    end

endmodule
