// controller.v - Task 01 "Specify logic" (synthetic practice project)
//
// Function : y = ~reset & enable & input_a & input_b   (minterm m7 of {reset,enable,a,b})
// Clocking : single clock, all state updates on the rising edge of clk
// Reset    : synchronous, active-high, highest priority
// Enable   : active-high; when low the output is cleared to 0 (not held)
//
// See work/assumptions.md for the full list of clock/reset assumptions.

`timescale 1ns/1ps

module controller (
    input  wire clk,
    input  wire reset,     // synchronous, active-high
    input  wire enable,    // active-high
    input  wire input_a,
    input  wire input_b,
    output reg  y          // registered output
);

    always @(posedge clk) begin
        if (reset)
            y <= 1'b0;                 // reset dominates all other inputs
        else if (enable)
            y <= input_a & input_b;    // enabled: AND of the two data inputs
        else
            y <= 1'b0;                 // disabled: output cleared
    end

endmodule
