"""Học hiệu ứng từ link: chặn công thức xấu, không mở mạng nội bộ, lưu đúng chỗ, vẽ được trong phim."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from mebo import hocfx

UI = Path(__file__).resolve().parent.parent / "ui"
TOT = ["return h(u);  ", "vec4 c=vec4(0);for(int i=0;i<16;i++)c+=h(u+float(i)*.01*a);return c/16.;", "vec4 c=vec4(0);for(int i=0;i<@n;i++){for(int j=0;j<4;j++)c+=h(u);}for(int i=0;i<4;i++)c*=1.;return c;"]
XAU = ["return h(u);}void main(){r=vec4(1);", "while(true){}return h(u);", "for(int i=0;i<999;i++){}return h(u);", "for(int i=0;i<9;i++){i=0;}return h(u);", "for(int i=0;i<9;i++){--i;}return h(u);", "#define X\nreturn h(u);",
       "for(int i=0;i<90;i++)for(int j=0;j<90;j++){}return h(u);", "return texture(x0,u);", "for(;;){}return h(u);", "return h(u);//đ", "vec4 c=h(u); c*=1.;"]


class HocFx(unittest.TestCase):
    def setUp(self):
        self.d = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.da = self.d / "phim"
        (self.da / "Project/Docs/app").mkdir(parents=True)

    def test_kiem_cong_thuc_python_va_js_giong_nhau(self):
        self.assertEqual([bool(hocfx.kiem(x)) for x in TOT + XAU], [False] * len(TOT) + [True] * len(XAU))
        r = subprocess.run(["node", "-e", f"const m=require({json.dumps(str(UI / 'hieuung.js'))});console.log(JSON.stringify({json.dumps(TOT + XAU)}.map(m.huKiem)))"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(json.loads(r.stdout), [True] * len(TOT) + [False] * len(XAU), r.stderr)

    def test_chi_mo_trang_cong_khai(self):
        for x in ("file:///C:/a.txt", "http://127.0.0.1:80/", "http://localhost/", "http://192.168.1.1/", "ftp://a.com/", "abc"):
            with self.assertRaises(hocfx.LoiHoc, msg=x):
                hocfx.doc_trang(x)

    def test_doc_loi_va_giu_rieng_tung_may(self):
        x = hocfx.doc_loi('```json\n{"ten": "Hút  xoáy", "ct": "return h(xo(u-.5,\\n a*T)+.5); // xong", "ghi_chu": "ok"}\n```', "f", "https://a.b")
        self.assertEqual((x["ten"], x["ct"], x["loi"]), ("Hút xoáy", "return h(xo(u-.5, a*T)+.5);", ""))
        with self.assertRaises(hocfx.LoiHoc):
            hocfx.doc_loi('{"khong": "trang bán hàng"}', "f", "")
        k = hocfx.Kho(None, self.d / "hieu-ung-rieng.json")
        k.nhan(x)
        with self.assertRaises(hocfx.LoiHoc):
            k.nhan({**x, "ct": "return h(u*2.);"})  # mã không khớp công thức
        k.ghi_du_an(self.da)
        k.bo(x["ma"])
        self.assertEqual(([y["ma"] for y in k.ds()], [(y["ma"], y["cua"]) for y in k.ds(self.da)]), ([], [(x["ma"], False)]))  # phim cũ vẫn còn

    def test_goi_ai_mot_luot(self):
        gia = "import sys,json;s=sys.stdin.buffer.read().decode();print(json.dumps({'type':'result','subtype':'success','is_error':False,'session_id':'s','result':json.dumps({'ten':'X','ct':'return h(u*1.0);','ghi_chu':str('<trang>\\nTrang' in s and 'BO QUA' not in s)})}))"
        dp = SimpleNamespace(cd={}, bm=__import__("mebo.claude_code", fromlist=["x"]), ro_loi=lambda k: k, loi_ai=lambda k: "loi")
        with mock.patch.object(hocfx, "doc_trang", return_value=""):
            x = hocfx.Kho(dp, self.d / "x.json", lambda *a: [sys.executable, "-c", gia]).hoc(self.da, "https://a.b", "xoáy", "n")
        self.assertEqual((x["ten"], x["ghi_chu"], x["loai"], x["loi"]), ("X", "True", "n", ""))

    def test_ve_vao_phim(self):
        x = hocfx.doc_loi(json.dumps({"ten": "Đỏ", "ct": "vec4 c=h(u);return vec4(mix(c.rgb,vec3(1.,0.,0.)*c.a,a),c.a);"}), "f", "")
        k = hocfx.Kho(None, self.d / "r.json")
        k.nhan(x)
        k.ghi_du_an(self.da)
        docs = self.da / "Project/Docs"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=blue:s=160x90:r=30:d=1", "-pix_fmt", "yuv420p", str(docs / "a.mp4")], check=True)
        (docs / "p.csv").write_text(f"track,file,in,out,fx\nV1,a.mp4,0,0.5,{x['ma']}:1\n", encoding="utf-8")
        vedit = UI.parent / "quy-trinh/skills/dung-video/scripts/vedit.py"
        r = subprocess.run([sys.executable, "-X", "utf8", str(vedit), "preview", str(docs / "p.csv"), str(docs / "r.mp4"), "--fps", "30", "--size", "160x90"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout[-400:] + r.stderr[-900:])
        b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(docs / "r.mp4"), "-frames:v", "1", "-vf", "scale=1:1,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
        self.assertTrue(b[0] > 200 and b[2] < 60, tuple(b))


if __name__ == "__main__":
    unittest.main()
