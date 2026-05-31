module fir (
    input  wire [31:0] in,  // 4 × 8-bit packed values: [31:24]=X_3, [23:16]=X_2, [15:8]=X_1, [7:0]=X_0
    input  wire        clk,
    output reg  [7:0]  out  // Normalized 8-bit output
);

    // [7:0] is LSB = newest sample = x_n

    // intermediate values are 8 + 16 bits = 24

    // Explicitly sized 16-bit coefficients (Coeff * 65536)
    // PCT: 30% 30% 20% 20% -> 19661 19661 13107 13107
    localparam [15:0] TAPS_0 = 16'd19661;
    localparam [15:0] TAPS_1 = 16'd19661;
    localparam [15:0] TAPS_2 = 16'd13107;
    localparam [15:0] TAPS_3 = 16'd13107;
    
    // 255 * 2 * 19661 + 225 * 2 * 13107 =  only 24  bits needed

    // use a 24-bit wire to capture the full un-shifted sum safely
    wire [23:0] full_sum;

    // 8-bit * 16-bit = 24-bit results. Summing them stays within 24 bits.
    assign full_sum = (in[7:0]   * TAPS_0) + 
                      (in[15:8]  * TAPS_1) + 
                      (in[23:16] * TAPS_2) + 
                      (in[31:24] * TAPS_3);

    always@(posedge clk) begin
        out <= full_sum >> 16;
    end
endmodule