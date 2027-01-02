module cnt_8bit #(
    parameter WIDTH = 8,
    parameter MAX = 9
)(
    input wire clk,
    input wire rst_n,
    input wire en,
    output reg [WIDTH-1:0] count,
    output wire done
);
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n)
            count <= 0;
        else if (en) begin
            if (count >= MAX)
                count <= 0;
            else
                count <= count + 1;
        end
    end
    assign done = (count == MAX);
endmodule
