module tb_mux4;
    reg [1:0] sel;
    wire [7:0] y;
    mux4 dut(.sel(sel), .y(y));
    initial begin
        sel = 0; #10;
        repeat (4) #10 sel = sel + 1;
        $finish;
    end
endmodule
