"""Thay Antigravity CLI trong test. Dạng sự kiện chép từ https://antigravity.google/docs/cli/headless/ (27/12/2026),
đã đối chiếu với agy 1.6.4 thật."""
import json
import os
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
gia, a = os.environ.get("GIA", "ok"), sys.argv[1:]
d = json.loads(sys.stdin.buffer.readline().decode("utf-8"))
nhan = d["message"]["content"]
assert d["event"] == "user"
cid = a[a.index("--conversation") + 1] if "--conversation" in a else "hoi-thoai-1"
with open("nhan.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({"nhan": nhan, "phien": cid, "resume": "--conversation" in a}, ensure_ascii=False) + "\n")


def ra(ev, **p):
    print(json.dumps({"event": ev, "conversation_id": cid, ev: {"conversation_id": cid, **p}}, ensure_ascii=False), flush=True)


if gia == "chua_dang_nhap":
    ra("result", status="ERROR", response="", error="not signed in", num_turns=0, usage={})
    sys.exit(1)
if gia == "loi_la":
    ra("init", cwd=os.getcwd())
    ra("result", status="ERROR", response="", error="lỗi lạ", num_turns=0, usage={})
    sys.exit(1)
ra("init", cwd=os.getcwd(), permission_mode="auto")
ra("step_update", step_index=0, state="DONE", step_type="user_input")
ra("step_update", step_index=1, state="DONE", step_type="tool", tool_name="run_command",
   tool_info={"name": "run_command", "parameters": {"CommandLine": "python Project/Docs/vedit.py scan"}, "output": "ok"})
ra("step_update", step_index=2, state="ACTIVE", step_type="agent_response", text_delta="Đang ")
ra("step_update", step_index=2, state="DONE", step_type="agent_response", text_delta="làm",
   usage={"input_tokens": 10302, "output_tokens": 582, "thinking_tokens": 551, "cache_read_tokens": 8113, "total_tokens": 10884})
if gia == "bi_chan_mai" or gia == "bi_chan" and "--conversation" not in a:  # agy 1.6.4: bị chặn một lệnh là hết lượt
    ra("step_update", step_index=3, state="ERROR", step_type="tool", tool_name="run_command",
       tool_info={"name": "run_command", "parameters": {"CommandLine": "Get-ChildItem Project"},
                  "error": {"type": "TOOL_ERROR", "message": "permission check failed for unsandboxed \"Get-ChildItem Project\": user denied permission"}})
    ra("result", status="SUCCESS", response="", num_turns=1, usage={})
    sys.exit(0)
if "TRẢ LỜI NHANH" not in nhan.split("# Việc được giao")[-1]:  # bản hướng dẫn có nhắc cụm này
    cong = re.findall(r"cổng (G\d)", nhan)[-1]
    Path("Project/Docs/app/cho-duyet.json").write_text(
        json.dumps({"cong": cong, "trang_thai": "cho_duyet", "tom_tat": f"Xong {cong}", "xem": [], "cau_hoi": []}), encoding="utf-8")
ra("result", status="SUCCESS", response="Đã sửa [dan-y.md](file:///C:/a%20b/dan-y.md), xem https://a.example/x" if gia == "link_file" else "Xong", num_turns=1, usage={"input_tokens": 99999, "output_tokens": 9, "total_tokens": 1})
