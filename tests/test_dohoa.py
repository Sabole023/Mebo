"""Motion graphic: 52 loại, 88 mẫu, đọc và ghi thông số, cắt đôi, hướng dẫn cho AI."""
import shutil
import subprocess
import tempfile
import unittest
import os
import re
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path

from mebo import bandung
from tests.test_dunglop import G, SCRIPTS, THEM
from tests.test_dungloi import DAU


@unittest.skipUnless(shutil.which("node"), "không có node")
class DoHoa(unittest.TestCase):
    def js(self, ma):
        r = subprocess.run(["node", "-"], input=DAU + THEM + "const m = require(DL.replace('dungloi', 'dohoa'));\n" + ma, capture_output=True, text=True, encoding="utf-8", timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr[:900])

    def test_hai_ban_giong_het(self):
        for f in ("dohoa.js", "dohoarieng.js"):
            self.assertEqual((G / "ui" / f).read_bytes(), (SCRIPTS / f).read_bytes(), f)

    def test_du_so_mau(self):
        self.js("""assert.strictEqual(Object.keys(m.DH_LOAI).length, 52); const n = Object.keys(m.DH_BO).map(b => m.dhCacLoai(b).length); assert.deepStrictEqual(n, [22, 22, 22, 22]);
const ten = Object.values(m.DH_LOAI).map(x => x.ten); assert.strictEqual(new Set(ten).size, 52);""")

    def test_viet_va_doc(self):
        self.js("""const s = "dh:hoai_co/to_lich nhan:123abc tam:nhe td:1.5 anh:anh/a.png,anh/b.png"; assert.deepStrictEqual(c_.cvGhi(c_.cvDoc(s)).split(" ").sort(), s.split(" ").sort());
assert.strictEqual(c_.cvDoc("dh:toi_gian/to_lich").dh, ""); assert.strictEqual(c_.cvDoc("dh:hoai_co/to_lich nhan:zz").nhan, ""); assert.strictEqual(c_.cvDoc("dh:hoai_co/to_lich td:9").td, 2); assert.strictEqual(c_.cvDoc("dh:hoai_co/to_lich td:x").td, 1);
assert.strictEqual(m.dhGhep(["a|b", "x\\ny", ""]), "a/b|x\\ny"); assert.strictEqual(m.dhGhep(["", ""]), "|"); assert.deepStrictEqual(m.dhO_("a|x\\\\ny"), ["a", "x\\ny"]);""")

    def test_so_dem_giu_dang_nguoi_dung_go(self):
        self.js("""const v = (s, k = 1) => m.dhDem(s, k); for (const s of ["128", "1.250 km", "3,5 sao", "72%", "1.234,5", "không có số", "7/10"]) assert.strictEqual(v(s), s); assert.strictEqual(v("1.000 km", .5), "500 km"); assert.strictEqual(v("2.500 km", .5), "1.250 km"); assert.strictEqual(v("3,0", .5), "1,5");
assert.deepStrictEqual(m.dhCap("Tháng 1: 12\\nMinh Anh: 9 tô\\n\\nLan = 1.200").map(x => [x.ten, x.v]), [["Tháng 1", 12], ["Minh Anh", 9], ["Lan", 1200]]);""")

    def test_huong_dan_cho_ai_du_ten(self):
        """Thêm mẫu thì phải ghi vào hướng dẫn. Mỗi bộ một file để AI chỉ đọc bộ đã chọn."""
        q = (G / "quy-trinh/skills/dung-video/quy-trinh").as_posix()
        self.js(f"""const fs = require("fs"), doc = f => fs.readFileSync({q!r} + "/" + f, "utf8"), chung = doc("3c-do-hoa.md");
for (const [k, L] of Object.entries(m.DH_LOAI)) assert((L.bo ? doc(`do-hoa/${{L.bo}}.md`) : chung).includes("`" + k + "` " + L.ten), k); for (const b in m.DH_BO) assert(chung.includes("`" + b + "`"), b);""")

    def test_cat_doi_khong_chay_lai_luc_vao(self):
        self.js("""let B = ap(mau(), d.dbThemLop(mau(), 30, { chu: "A|B", kieu: "dh:toi_gian/ten" })); B = ap(B, d.dbCat(B, 60, [B.clip.find(x => x.chu).id])); const k = B.clip.filter(x => x.chu).map(x => [x.chu, x.kieu]); assert.deepStrictEqual(k, [["A|B", "dh:toi_gian/ten kr:1"], ["A|B", "dh:toi_gian/ten kv:1"]]);""")

    def test_moi_mau_ve_duoc(self):
        """Vẽ thật bằng Edge: 88 mẫu, ba dáng khung, chữ trống, chữ mẫu và chữ rất dài; không lỗi, không tràn khung, khung báo đứng yên thì đứng yên thật. Thêm 88 chuyển cảnh: đầu và cuối phải khớp hai cảnh."""
        edge = next((p for k in ("ProgramFiles(x86)", "ProgramFiles") if (p := Path(os.environ.get(k) or "?") / "Microsoft/Edge/Application/msedge.exe").is_file()), None)
        if not edge:
            self.skipTest("không có Edge")
        def chay(i):
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
                r = subprocess.run([str(edge), "--headless=new", "--allow-file-access-from-files", "--no-first-run", "--enable-unsafe-swiftshader", f"--user-data-dir={t}", "--virtual-time-budget=100000", "--dump-dom", (G / "tests/soat_dohoa.html").as_uri() + f"?{i}"], capture_output=True, text=True, encoding="utf-8", timeout=280)
            return ra[1].strip() if (ra := re.search(r'<pre id="ra">(.*?)</pre>', r.stdout, re.S)) else r.stdout
        with ThreadPoolExecutor(4) as ex:
            for ra, mong in zip(ex.map(chay, (0, 1, 2, "ch")), ("xong 264",) * 3 + ("xong 88",)):
                self.assertEqual(ra, mong, ra[:3000])

    def test_khung_hinh_trong_video_thanh_anh(self):
        with tempfile.TemporaryDirectory() as t:
            docs = Path(t) / "Project/Docs"; docs.mkdir(parents=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=red:s=320x180:r=30:d=1", "-pix_fmt", "yuv420p", str(Path(t) / "a b.mp4")], check=True)
            (docs / "p.csv").write_text("track,file,in,out,start,chu,kieu\nV1,../../a b.mp4,0,1,0,,\nV2,,0,1,0,Nam,dh:dien_anh/nhan_vat anh:../../a%20b.mp4#0.5\n", "utf-8-sig")
            ban = bandung.doc_plan(Path(t), "p.csv", Fraction(30)); c = next(c for c in ban["clip"] if c["chu"])
            self.assertRegex(c["kieu"], r"^dh:dien_anh/nhan_vat anh:anh/a_b_500_\w{5}\.png$"); self.assertTrue((docs / c["kieu"].split("anh:")[1]).is_file())
