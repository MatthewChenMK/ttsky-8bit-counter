`default_nettype none

module tt_um_mingkun_counter (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);

    reg [7:0] counter;

    /*
     * 低有效异步复位。
     *
     * rst_n = 0：
     *   计数器立即清零。
     *
     * rst_n = 1 且 ena = 1：
     *   每个时钟上升沿加 1。
     *
     * ena = 0：
     *   保持当前计数值。
     */
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n)
            counter <= 8'h00;
        else if (ena)
            counter <= counter + 8'h01;
    end

    /*
     * 将完整的 8 位计数值连接到专用输出。
     */
    assign uo_out = counter;

    /*
     * 本设计不使用双向 GPIO 输出。
     *
     * uio_oe = 0 表示全部配置为输入。
     */
    assign uio_out = 8'h00;
    assign uio_oe  = 8'h00;

    /*
     * ui_in 和 uio_in 在本实验中没有使用。
     * 这条语句用于避免未使用输入警告，不影响电路功能。
     */
    wire _unused = &{
        ui_in,
        uio_in,
        1'b0
    };

endmodule

`default_nettype wire
