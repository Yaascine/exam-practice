#!/usr/bin/env python3
"""Independent verification of dld-033. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-033")
    lv = levels(prob)
    ck = Checker("dld-033")

    import subprocess, tempfile, os, re, shutil

    def sim():
        state = "A"; zs = []
        for x in [1, 0, 1, 0, 1, 1, 0, 1]:  # seq = 8'b10101101, MSB first
            if state == "A": z = 0; nxt = "B" if x else "A"
            elif state == "B": z = 0; nxt = "B" if x else "C"
            else: z = x; nxt = "B" if x else "A"
            zs.append(str(z)); state = nxt
        return zs

    verilog = """
module seqdet(input clk, input rst, input x, output reg z);
  reg [1:0] state;
  localparam A=2'b00, B=2'b01, C=2'b10;
  always @(posedge clk) begin
    if (rst) begin state <= A; z <= 1'b0; end
    else case (state)
      A: begin state <= x ? B : A; z <= 1'b0; end
      B: begin state <= x ? B : C; z <= 1'b0; end
      C: begin state <= x ? B : A; z <= x;   end
      default: begin state <= A; z <= 1'b0; end
    endcase
  end
endmodule
module tb;
  reg clk=0, rst=1, x=0; wire z;
  seqdet dut(.clk(clk),.rst(rst),.x(x),.z(z));
  always #5 clk=~clk;
  reg [0:7] seq = 8'b10101101; integer i;
  initial begin
    @(negedge clk); rst=0;
    for(i=0;i<8;i=i+1) begin x=seq[i]; @(posedge clk); #1 $display("Z=%b", z); end
    $finish;
  end
endmodule
"""
    if shutil.which("iverilog"):
        with tempfile.TemporaryDirectory() as td:
            src = os.path.join(td, "d.v"); out = os.path.join(td, "d.vvp")
            open(src, "w").write(verilog)
            subprocess.run(["iverilog", "-o", out, src], check=True, capture_output=True)
            r = subprocess.run(["vvp", out], check=True, capture_output=True, text=True)
        zs = re.findall(r"Z=([01])", r.stdout)
    else:
        zs = sim()  # independent Python simulation of the same RTL
    check_int(ck, "l1 states", 3, lv["l1"]["answer"])
    check_seq(ck, "l2 z trace", zs, lv["l2"]["answer"])
    check_int(ck, "l3 num 1s", zs.count("1"), lv["l3"]["answer"])
    check_int(ck, "l4 first 1 clock", zs.index("1") + 1, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
