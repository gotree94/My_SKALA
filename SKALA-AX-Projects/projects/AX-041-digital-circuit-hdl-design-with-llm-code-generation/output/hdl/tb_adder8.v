module tb_adder8;
    reg [7:0] a, b; reg cin;
    wire [7:0] sum; wire cout;
    adder8 dut(.a(a), .b(b), .cin(cin), .sum(sum), .cout(cout));
    initial begin
        a = 0; b = 0; cin = 0; #10;
        a = 7; b = 3; cin = 1; #10;
        $display("sum=%0d cout=%0b", sum, cout);
        $finish;
    end
endmodule
