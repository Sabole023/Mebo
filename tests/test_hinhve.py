import json
import shutil
import subprocess
import unittest
from pathlib import Path

G = Path(__file__).parent.parent
DAU = f"const d = require({json.dumps(str(G / 'ui/hinhve.js'))}), assert = require('assert'), gan = (a, b) => assert(Math.abs(a - b) < 1e-3, a + ' ' + b);"


class HinhVe(unittest.TestCase):
    def js(self, ma):
        r = subprocess.run(["node", "-"], input=DAU + ma, capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[:1500])

    def test_hai_ban_giong_nhau(self):
        self.assertEqual((G / "ui/hinhve.js").read_bytes(), (G / "quy-trinh/skills/dung-video/scripts/hinhve.js").read_bytes())

    @unittest.skipUnless(shutil.which("node"), "không có node")
    def test_doc_ghi_va_keyframe(self):
        self.js("""const s = "x:0.1 co:1@0~deu>2@2~em>1@3~em mo:0.5 lat:n vua:kin"; assert.strictEqual(d.hvGhi(d.hvDoc(s)), s); assert.strictEqual(d.hvGhi(d.hvDoc("co:1 x:0 nen:den")), "");
const o = d.hvDoc(s); gan(d.hvTai(o, -1).co, 1); gan(d.hvTai(o, 1).co, 1.5); gan(d.hvTai(o, 2.5).co, 1.5); gan(d.hvTai(o, 9).co, 1); assert.strictEqual(d.hvTai(o, 0).lat, "n"); gan(d.hvCoMax(o), 2);
assert.deepStrictEqual(d.hvDoc("co:abc zz:1 x mo:7 co:@ lat:q xoay:NaN"), { mo: 1 });
for (const t of [0, .4, 1.3]) gan(d.hvTai(d.hvDoc(d.hvDoiGio(s, 1.2)), t).co, d.hvTai(o, t + 1.2).co); // cắt đầu 1,2 giây: hình không nhảy
gan(d.hvTai(d.hvDoc(d.hvDoiGio(s, 0, .5)), .5).co, 1.5);""")


if __name__ == "__main__":
    unittest.main()
