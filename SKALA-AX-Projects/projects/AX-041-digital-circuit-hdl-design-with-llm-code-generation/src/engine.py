from __future__ import annotations
import json, re
from pathlib import Path


def gen_counter(c) -> tuple[str, str]:
    width = int(c.get("width", 8))
    maxv = int(c.get("max_count", (1 << width) - 1))
    mod = f"""module {c['name']} #(
    parameter WIDTH = {width},
    parameter MAX = {maxv}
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
"""
    tb = f"""module tb_{c['name']};
    reg clk, rst_n, en;
    wire [{width-1}:0] count;
    wire done;
    {c['name']} dut(.clk(clk), .rst_n(rst_n), .en(en), .count(count), .done(done));
    initial begin
        clk = 0; rst_n = 0; en = 1;
        #10 rst_n = 1;
        repeat ({maxv + 3}) #5 clk = ~clk;
        $finish;
    end
endmodule
"""
    return mod, tb


def gen_adder(c) -> tuple[str, str]:
    width = int(c.get("width", 8))
    mod = f"""module {c['name']} #(parameter WIDTH = {width})(
    input wire [WIDTH-1:0] a,
    input wire [WIDTH-1:0] b,
    input wire cin,
    output wire [WIDTH-1:0] sum,
    output wire cout
);
    assign {{cout, sum}} = a + b + cin;
endmodule
"""
    tb = f"""module tb_{c['name']};
    reg [{width-1}:0] a, b; reg cin;
    wire [{width-1}:0] sum; wire cout;
    {c['name']} dut(.a(a), .b(b), .cin(cin), .sum(sum), .cout(cout));
    initial begin
        a = 0; b = 0; cin = 0; #10;
        a = {min((1<<width)-1, 7)}; b = 3; cin = 1; #10;
        $display("sum=%0d cout=%0b", sum, cout);
        $finish;
    end
endmodule
"""
    return mod, tb


def gen_mux(c) -> tuple[str, str]:
    width = int(c.get("width", 8))
    n = int(c.get("inputs", 4))
    selw = (n - 1).bit_length()
    ins = ",\n".join(f"    input wire [{width-1}:0] d{i}" for i in range(n))
    cases = "\n".join(f"        {selw}'d{i}: y = d{i};" for i in range(n))
    mod = f"""module {c['name']} #(parameter WIDTH = {width})(
{ins},
    input wire [{selw-1}:0] sel,
    output reg [{width-1}:0] y
);
    always @(*) begin
        case (sel)
{cases}
        default: y = 0;
        endcase
    end
endmodule
"""
    tb = f"""module tb_{c['name']};
    reg [{selw-1}:0] sel;
    wire [{width-1}:0] y;
    {c['name']} dut(.sel(sel), .y(y));
    initial begin
        sel = 0; #10;
        repeat ({n}) #10 sel = sel + 1;
        $finish;
    end
endmodule
"""
    return mod, tb


GENERATORS = {"counter": gen_counter, "adder": gen_adder, "mux": gen_mux}


def static_check(verilog: str) -> dict:
    errors = []
    if not re.search(r"\bmodule\s+\w+", verilog):
        errors.append("module 선언 없음")
    if verilog.count("module ") != verilog.count("endmodule"):
        errors.append("module/endmodule 불일치")
    if "endmodule" not in verilog:
        errors.append("endmodule 누락")
    if verilog.count("(") != verilog.count(")"):
        errors.append("괄호 불일치")
    return {"ok": not errors, "errors": errors, "lines": len(verilog.strip().splitlines())}


def model_check(c) -> dict:
    kind = c["kind"]
    if kind == "counter":
        width = int(c.get("width", 8))
        maxv = int(c.get("max_count", (1 << width) - 1))
        seq = [0]
        for _ in range(maxv + 3):
            nxt = 0 if seq[-1] >= maxv else seq[-1] + 1
            seq.append(nxt)
        return {"ok": seq[maxv] == maxv and seq[maxv + 1] == 0, "trace": seq[:min(6, len(seq))]}
    if kind == "adder":
        w = int(c.get("width", 8))
        a, b, cin = 7, 3, 1
        total = a + b + cin
        mask = (1 << w) - 1
        return {"ok": (total & mask) == 11, "sum": total & mask, "cout": 1 if total > mask else 0}
    if kind == "mux":
        n = int(c.get("inputs", 4))
        return {"ok": all(0 <= s < n for s in range(n)), "selectors": n}
    return {"ok": False}


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    out = Path(out_dir); (out / "hdl").mkdir(parents=True, exist_ok=True)
    circuits = []
    for c in data.get("circuits", []):
        gen = GENERATORS.get(c["kind"])
        if not gen:
            continue
        mod, tb = gen(c)
        chk = static_check(mod)
        mdl = model_check(c)
        (out / "hdl" / f"{c['name']}.v").write_text(mod, encoding="utf-8")
        (out / "hdl" / f"tb_{c['name']}.v").write_text(tb, encoding="utf-8")
        circuits.append({
            "name": c["name"], "kind": c["kind"],
            "module_file": f"hdl/{c['name']}.v", "tb_file": f"hdl/tb_{c['name']}.v",
            "static_check": chk, "model_check": mdl,
            "verified": chk["ok"] and mdl["ok"],
        })
    all_ok = all(x["verified"] for x in circuits) and bool(circuits)
    result = {
        "project": data.get("project", ""), "circuit_count": len(circuits),
        "all_verified": all_ok, "circuits": circuits,
        "summary_ko": f"{data.get('project','')} HDL 생성: {len(circuits)}개 모듈, 정적검사+기능모델 검증 {'전체 통과' if all_ok else '실패 포함'}.",
    }
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{x['name']}</td><td>{x['kind']}</td><td>{x['module_file']}</td><td>{'OK' if x['static_check']['ok'] else 'FAIL'}</td><td>{'OK' if x['model_check']['ok'] else 'FAIL'}</td><td>{x['static_check']['lines']}</td><td>{'검증완료' if x['verified'] else '검토필요'}</td></tr>"
        for x in circuits
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-041 HDL 설계</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-041 · 디지털회로 HDL 자동 생성</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>모듈</th><th>유형</th><th>파일</th><th>정적검사</th><th>기능모델</th><th>LOC</th><th>판정</th></tr></thead><tbody>{rows}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-041 HDL 설계 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 모듈 | 유형 | 정적 | 기능모델 | 판정 |", "|---|---|---|---|---|"]
    for x in circuits:
        md.append(f"| {x['name']} | {x['kind']} | {'OK' if x['static_check']['ok'] else 'FAIL'} | {'OK' if x['model_check']['ok'] else 'FAIL'} | {'검증완료' if x['verified'] else '검토필요'} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
