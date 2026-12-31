import json
import shutil
import subprocess
import unittest
from pathlib import Path

F = Path(__file__).parent.parent / "ui/phimtat.js"


@unittest.skipUnless(shutil.which("node"), "không có node")
class PhimTat(unittest.TestCase):
    def js(self, ma):
        r = subprocess.run(["node", "-"], input=f"const p = require({json.dumps(str(F))}), assert = require('assert');" + ma, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr[:1200])

    def test_moi_bo_phim_khong_trung(self):
        self.js("""for (const bo of Object.keys(p.BO_PHIM)) { const b = p.phimBang({ bo, rieng: {} }), v = Object.values(b); assert.strictEqual(new Set(v).size, v.length, bo);
  assert.deepStrictEqual(Object.keys(b).sort(), p.LENH.map(x => x[0]).sort()); for (const k of v) assert(k, bo); }""")

    def test_doi_phim(self):
        self.js("""const e = (code, x = {}) => p.phimCua({ code, key: "Process", ...x }); // bộ gõ tiếng Việt đang bật
assert.deepStrictEqual([e("KeyB", { ctrlKey: true }), e("Slash", { shiftKey: true }), e("ControlLeft", { ctrlKey: true }), e("Space")], ["Ctrl+B", "Shift+/", "", "Space"]);
let q = { bo: "capcut", rieng: {} }; assert.strictEqual(p.phimLenh(q, "Ctrl+B"), "cat"); q = p.phimDoi(q, "cat", "Q"); assert.deepStrictEqual(q.rieng, { cat: "Q", cat_dau: "" }); assert.strictEqual(p.phimLenh(q, "Q"), "cat"); assert.strictEqual(p.phimLenh(q, ""), null);
q = p.phimDoi(q, "cat", "Ctrl+B"); assert.deepStrictEqual(q.rieng, { cat_dau: "" }); q = p.phimDoi(q, "cat_dau", "Q"); assert.deepStrictEqual(q.rieng, {});""")


if __name__ == "__main__":
    unittest.main()
