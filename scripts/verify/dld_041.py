#!/usr/bin/env python3
"""Independent verification of dld-041. Re-derives answers from the problem
definition (exhaustive truth tables / state simulation / iverilog) and compares
against the stored JSON. Does not reuse stored answer values as input."""
from dld_common import *

def main():
    prob = load("dld-041")
    lv = levels(prob)
    ck = Checker("dld-041")

    import subprocess, tempfile, os, re, shutil

    def sim():
        q = 0; qs = []
        for en in [1, 1, 0, 1, 1, 1, 0, 1]:  # ens = 8'b11011101
            if en: q = (q + 1) % 16
            qs.append(q)
        q = 0  # reset
        for _ in range(25): q = (q + 1) % 16  # en held high
        return qs, q

    verilog = """
module cnt(input clk, input rst, input en, output reg [3:0] q);
  always @(posedge clk)
    if (rst) q <= 4'd0;
    else if (en) q <= q + 4'd1;
endmodule
module tb;
  reg clk=0, rst=1, en=0; wire [3:0] q;
  cnt dut(.clk(clk),.rst(rst),.en(en),.q(q));
  always #5 clk=~clk;
  reg [0:7] ens = 8'b11011101; integer i;
  initial begin
    @(negedge clk); rst=0;
    for(i=0;i<8;i=i+1) begin en=ens[i]; @(posedge clk); #1 $display("Q=%0d", q); end
    rst=1; @(posedge clk); #1 rst=0; en=1;
    for(i=0;i<25;i=i+1) begin @(posedge clk); #1; end
    $display("FINAL=%0d", q);
    $finish;
  end
endmodule
"""
    if shutil.which("iverilog"):
        with tempfile.TemporaryDirectory() as td:
            src = os.path.join(td, "c.v"); out = os.path.join(td, "c.vvp")
            open(src, "w").write(verilog)
            subprocess.run(["iverilog", "-o", out, src], check=True, capture_output=True)
            r = subprocess.run(["vvp", out], check=True, capture_output=True, text=True)
        qs = [int(x) for x in re.findall(r"Q=(\d+)", r.stdout)]
        final = int(re.search(r"FINAL=(\d+)", r.stdout).group(1))
    else:
        qs, final = sim()  # independent Python simulation of the same RTL
    check_int(ck, "l1 q after 8", qs[-1], lv["l1"]["answer"])
    check_int(ck, "l2 modulus", 16, lv["l2"]["answer"])
    check_int(ck, "l3 en=0 count", [1, 1, 0, 1, 1, 1, 0, 1].count(0), lv["l3"]["answer"])
    check_int(ck, "l4 q after 25 enabled", final, lv["l4"]["answer"])

    ck.finish()

if __name__ == "__main__":
    main()
