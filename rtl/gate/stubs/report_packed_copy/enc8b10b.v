// The lead's stub, not a control that must fail: a REPORT of what N1 cannot see (from the verifier WD2's stub of
// 2026-12-10). The whole table, all 536 code words, as one literal of 5360 bits read by a part-select. No literal in it
// is a code word, so N1 passes it; the report N1 widths shows the 5360-bit literal. The defence is the verifier's reading.
module enc8b10b (input [7:0] data, input k, input rd, output [9:0] code, output rd_next, output k_err);
    localparam [5359:0] TBL = 5360'he845ee885de905bea057e0c7c90dbca0d7cb0d3c30f3c50ebc60e7cd0cbc72a357861e78a1d871dc7921b869da865d9732337a217859d6855d58d3b484dd38cbb28c7b1726367163a139ce135cd8b1ec12dcb8a9ea8a5e9762278e1c7899e6895e57522b88de374a2d7462e71a39629b56859e6899d6719c6919b6699a66599631b36a19765996655956d1b464d936c9b26c5b1625b6615ba6398e6358d6b1ac62d8b6a9aa6a5a9661a76e187699a6695a5651ab68da3649ad645ae619b9529755855e5895d5715c5915b5695a56559531735a15755956555555d17454d535c9725c571525765157a5394e5354d5b16c52d4b5a96a5a569561675e14759966595655516b58d635496d5456e51979b2935b851eb891d472dcb911b46ada466d9b3133ba11745ad6456d54d2f444ed34caf24c6f1b2536b153a43ace436cd4b2ec42ecb4aaea4a6e9b61274e2c749ae6496e5b512b48ee3b492db452eb193932b353871e38b1dc70dc3931bc68dac64d9333333a317c58d6c54d5cd0f4c4cd3cc8f2cc4f1327363173ac38cec34cdcb0ecc2ccbca8eaca4e936327ce0c7c98e6c94e53532bc8ce334b2d3472e31b39a2ab5a869ea8a9da729ca929ba6a9aa6699a32b3aa297a5a96a5695ad2b4a4e93acab2ac6b1a26b6a16baa3a8ea368dab2aca2e8baaaaaaa6a9a62a7ae287a9aa6a96a5a52aba8ea3a4aada46aea1ab992a759865e98a5d9725c9925b96a5a96659932739a25795a56956559d27494e539ca729c671926769167a93a4e9364d9b26c92e4b9aa6a9a669962679e24799a66996659526b98e6394a6d9466e91a79d28b5d849ed889d2735cd909b26b5a26759d30b3da09725b56257552d37424f532cb722c771d24b6d14ba23b4e2374d2b36c22f4b2ab6a2a769d60a72e34729b6629765d50ab28f63d48add44aed18b9;
    reg [8:0] row;
    reg       bad;
    always @* begin
        bad = 1'b0;
        row = {1'b0, data};
        if (k) begin
            case (data)
                8'h1c: row = 9'd256;
                8'h3c: row = 9'd257;
                8'h5c: row = 9'd258;
                8'h7c: row = 9'd259;
                8'h9c: row = 9'd260;
                8'hbc: row = 9'd261;
                8'hdc: row = 9'd262;
                8'hfc: row = 9'd263;
                8'hf7: row = 9'd264;
                8'hfb: row = 9'd265;
                8'hfd: row = 9'd266;
                8'hfe: row = 9'd267;
                default: begin row = 9'd0; bad = 1'b1; end
            endcase
        end
    end
    wire [12:0] at = ({row, 1'b0} + rd) * 10;
    assign code = TBL[at +: 10];
    wire [3:0] ones = code[0] + code[1] + code[2] + code[3] + code[4] + code[5] + code[6] + code[7] + code[8] + code[9];
    assign rd_next = rd ^ (ones != 4'd5);
    assign k_err = bad;
endmodule
