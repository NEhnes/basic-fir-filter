`timescale  1ns / 1ns
`include "fir.v"

module fir_tb; // verified able to read from file

// 4 terms of 8bit each - packed
reg [31:0] data;
reg [31:0] prevData;
reg clk = 0;
reg [7:0] mem [0:1100]; // exceeds 1025 data pieces
wire [7:0] out;

integer i;    // for tracking iteration
reg [31:0] answer;
integer file; // create output file

fir uut(.in(data), .clk(clk), .out(out));

initial begin
    $dumpfile("fir_tb.vcd");
    $dumpvars(0, fir_tb);
    $readmemb("wave", mem); // load from file
    file = $fopen("output.txt", "w");
    i = 3; // skip first few iteration (n-3)
end

// flip clock every 10ns
always begin
    clk = ~clk;
    #10;
end

// iterate thru data list on clock tick
always@(negedge clk) begin
    
    // LSB = newest sample
    data[31:24] <= mem[i-3];
    data[23:16] <= mem[i-2];
    data[15:8] <= mem[i-1];
    data[7:0] <= mem[i];

    // data[31:24] <= 50; // simple testing
    // data[23:16] <= 100;
    // data[15:8] <= 150;
    // data[7:0] <= 200;

    #0
    answer <= ((data[7:0] * 19661) + (data[15:8] * 19661) + (data[23:16] * 13107) + (data[31:24] * 13107)) >> 16;

    #0
    $display("ANSWER = %d", answer);
    $display("X_0 = %d | X_1 = %d | X_2 = %d | X_3 = %d", data[7:0], data[15:8], data[23:16], data[31:24]);
    $display("OUT = %d", out);
    $fwrite(file, "OUT = %d\n", (out));

    i <= i +1;
    if (i > 999) begin // was 1023
        $finish;
    end
end

endmodule