module tb_cnt_8bit;
    reg clk, rst_n, en;
    wire [7:0] count;
    wire done;
    cnt_8bit dut(.clk(clk), .rst_n(rst_n), .en(en), .count(count), .done(done));
    initial begin
        clk = 0; rst_n = 0; en = 1;
        #10 rst_n = 1;
        repeat (12) #5 clk = ~clk;
        $finish;
    end
endmodule
