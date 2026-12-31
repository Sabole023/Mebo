import json
import shutil
import subprocess
import unittest
from pathlib import Path

F = Path(__file__).parent.parent / "ui/dungloi.js"
DAU = f"const DL = {json.dumps(str(F))}, d = require(DL), assert = require('assert');" + r"""
const clip = (id, lop, tep, vao, ra, dau, x = {}) => ({ id, lop, tep, vao, ra, dau, fade: 0, gain: "0", db: 0, muc: "", lut: "", note: "", noi: 0, giu: false, cot: {}, ...x });
const TEP = { a: { khung: 100, hinh: true, tieng: true }, b: { khung: 200, hinh: true, tieng: true }, c: { khung: 60, hinh: true, tieng: false }, n: { khung: 900, hinh: false, tieng: true }, s: { khung: 20, hinh: false, tieng: true } };
const mau = () => ({ fps: [30, 1], tep: TEP, clip: [clip(1, "V1", "a", 10, 60, 0, { noi: 1 }), clip(2, "A1", "a", 10, 60, 0, { noi: 1 }), clip(3, "V1", "b", 20, 90, 50, { noi: 2, fade: 10 }), clip(4, "A1", "b", 20, 90, 50, { noi: 2 }),
  clip(5, "V1", "c", 0, 40, 120), clip(6, "V2", "c", 0, 20, 60), clip(7, "A2", "n", 0, 160, 0, { fade: 30, muc: "2:0 3:-12" }), clip(8, "A3", "s", 0, 20, 125)] });
const lay = (B, lop) => B.clip.filter(c => c.lop === lop).sort((x, y) => x.dau - y.dau).map(c => [c.tep, c.vao, c.ra, c.dau]);
const ap = (B, va) => { assert(va, "không làm được"); const m = d.dbDat(B, va)[0]; assert.deepStrictEqual(d.dbKiem(m), []); return m; };
"""


@unittest.skipUnless(shutil.which("node"), "không có node")
class DungLoi(unittest.TestCase):
    def js(self, ma):
        r = subprocess.run(["node", "-"], input=DAU + ma, capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[:1500])

    def test_cat_ca_tieng_di_lien(self):
        self.js("""let B = ap(mau(), d.dbCat(mau(), 20));
assert.deepStrictEqual(lay(B, "V1").slice(0, 2), [["a", 10, 30, 0], ["a", 30, 60, 20]]); assert.deepStrictEqual(lay(B, "A1").slice(0, 2), lay(B, "V1").slice(0, 2));
const m = B.clip.filter(c => c.dau === 20); assert(m[0].noi && m[0].noi === m[1].noi && m[0].noi > 2); assert(m.every(c => c.giu)); assert(!B.clip.find(c => c.id === 3).giu);
assert.strictEqual(d.dbCat(mau(), 0), null); assert.strictEqual(d.dbCat(mau(), 500), null);
B = ap(mau(), d.dbCat(mau(), 75, [7])); assert.strictEqual(lay(B, "V1").length, 3);
const [x, y] = B.clip.filter(c => c.lop === "A2").sort((p, q) => p.dau - q.dau); assert(x.fade === 0 && y.fade === 0);
assert(Math.abs(d.dbMucTai(x.muc, 2.5) + 6) < .1 && Math.abs(d.dbMucTai(y.muc, 0) + 6) < .1 && d.dbMucTai(x.muc, 0) === -60 && d.dbMucTai(y.muc, y.ra / 30 - y.vao / 30) < -60);""")

    def test_xoa_khep_lai_va_moi_lop_di_theo(self):
        self.js("""let B = ap(mau(), d.dbXoa(mau(), [1])); // tiếng đi cùng, chữ và âm thanh phía sau lùi theo, nhạc nằm yên
assert.deepStrictEqual([lay(B, "V1"), lay(B, "A1"), lay(B, "V2"), lay(B, "A3"), lay(B, "A2")], [[["b", 20, 90, 0], ["c", 0, 40, 70]], [["b", 20, 90, 0]], [["c", 0, 20, 10]], [["s", 0, 20, 75]], [["n", 0, 160, 0]]]);
assert.strictEqual(B.clip.find(c => c.id === 3).fade, 0);
B = ap(mau(), d.dbXoa(mau(), [8])); assert.deepStrictEqual(lay(B, "V1"), lay(mau(), "V1"));""")

    def test_keo_mep(self):
        self.js("""let B = ap(mau(), d.dbTia(mau(), 1, false, 30)); assert.deepStrictEqual([lay(B, "V1")[0], lay(B, "V1")[1], lay(B, "A1")[1], lay(B, "V2")[0]], [["a", 10, 40, 0], ["b", 20, 90, 30], ["b", 20, 90, 30], ["c", 0, 20, 40]]);
B = ap(mau(), d.dbTia(mau(), 1, false, 999)); assert.strictEqual(lay(B, "V1")[0][2], 100); assert.strictEqual(B.clip.find(c => c.id === 3).fade, 0); // hết hình dư thì bỏ chuyển cảnh
B = ap(mau(), d.dbTia(mau(), 3, true, 60)); assert.deepStrictEqual([lay(B, "V1")[1], lay(B, "A1")[1], lay(B, "V1")[2]], [["b", 30, 90, 50], ["b", 30, 90, 50], ["c", 0, 40, 110]]);
B = ap(mau(), d.dbTia(mau(), 3, true, -999)); assert.deepStrictEqual([lay(B, "V1")[1], lay(B, "V1")[2]], [["b", 0, 90, 50], ["c", 0, 40, 140]]);
B = ap(mau(), d.dbTia(mau(), 6, true, 70)); assert.deepStrictEqual([lay(B, "V2"), lay(B, "V1")], [[["c", 10, 20, 70]], lay(mau(), "V1")]);
B = ap(mau(), d.dbCatDau(mau(), 80)); assert.deepStrictEqual(lay(B, "V1")[1], ["b", 50, 90, 50]); B = ap(mau(), d.dbCatDuoi(mau(), 80)); assert.deepStrictEqual(lay(B, "V1")[1], ["b", 20, 50, 50]);""")

    def test_doi_cho(self):
        self.js("""let B = ap(mau(), d.dbDoi(mau(), 1, 100)); assert.deepStrictEqual([lay(B, "V1").map(c => [c[0], c[3]]), lay(B, "A1").map(c => [c[0], c[3]])], [[["b", 0], ["c", 70], ["a", 110]], [["b", 0], ["a", 110]]]);
B = ap(mau(), d.dbDoi(mau(), 6, 130)); assert.deepStrictEqual(lay(B, "V2"), [["c", 0, 20, 130]]);
B = ap(mau(), d.dbDoi(mau(), 5, 30, "V2")); assert.deepStrictEqual([lay(B, "V1").length, lay(B, "V2").map(c => c[3])], [2, [20, 60]]); // chỗ thả đã có clip thì nằm sát bên
B = ap(mau(), d.dbDoi(mau(), 1, 70, "V2")); assert.strictEqual(lay(B, "V1")[0][0], "b"); const [v, a] = B.clip.filter(c => c.noi === 1); assert.strictEqual(v.dau, a.dau);
assert.strictEqual(d.dbDoi(mau(), 6, 10, "A1"), null);""")

    def test_nhac_nen_nam_yen_khi_doi_thu_tu(self):
        self.js("""let B = ap(mau(), d.dbDoi(mau(), 3, 0)); assert.deepStrictEqual([lay(B, "V1").map(c => c[0]), lay(B, "A2")], [["b", "a", "c"], [["n", 0, 160, 0]]]);
B = ap(mau(), d.dbThem(mau(), "c", 0)); assert.strictEqual(lay(B, "A2")[0][3], 0); // chèn vào đầu phim cũng vậy""")

    def test_toc_do(self):
        self.js("""let B = ap(mau(), d.dbToc(mau(), [1], 2)); assert.deepStrictEqual([lay(B, "V1"), lay(B, "A1")[0], lay(B, "V2")[0][3]], [[["a", 5, 30, 0], ["b", 20, 90, 25], ["c", 0, 40, 95]], ["a", 5, 30, 0], 35]);
assert(B.clip.filter(c => c.tep === "a").every(c => c.toc === 2 && c.giu)); assert.strictEqual(d.dbKhung(B, B.clip[0]), 50);
let C = ap(B, d.dbCat(B, 11)); assert.deepStrictEqual(lay(C, "V1").slice(0, 2), [["a", 5, 16, 0], ["a", 16, 30, 11]]); assert(C.clip.filter(c => c.tep === "a").every(c => c.toc === 2)); // cắt giữa không hụt khung
C = ap(B, d.dbTia(B, 1, false, 999)); assert.strictEqual(lay(C, "V1")[0][2], 50);
C = ap(B, d.dbToc(B, [1], 1)); assert.deepStrictEqual(lay(C, "V1"), lay(mau(), "V1"));
B = ap(mau(), d.dbToc(mau(), [1], .5)); assert.deepStrictEqual(lay(B, "V1").map(c => c.slice(1)), [[20, 120, 0], [20, 90, 100], [0, 40, 170]]);
B = ap(mau(), d.dbToc(mau(), [1], -1)); assert.deepStrictEqual(lay(B, "V1")[0], ["a", 40, 90, 0]); // vẫn đúng đoạn 10 tới 60 của file, chạy ngược
B = ap(B, d.dbToc(B, [1], 1)); assert.deepStrictEqual(lay(B, "V1"), lay(mau(), "V1"));
assert.strictEqual(d.dbToc(mau(), [1], 0), null); assert.strictEqual(d.dbToc(mau(), [1], 11), null);
B = ap(mau(), d.dbToc(mau(), [6], .25)); assert.deepStrictEqual(lay(B, "V2"), [["c", 0, 80, 60]]); assert.deepStrictEqual(lay(B, "V1"), lay(mau(), "V1"));""")

    def test_cat_clip_co_keyframe(self):
        self.js("""const hv = require(require('path').join(require('path').dirname(require.resolve(DL)), 'hinhve.js')); const M = mau(); M.clip[0].hinh = "co:1@0~deu>2@1~deu mo:0.5"; const co = (B, id, t) => hv.hvTai(hv.hvDoc(B.clip.find(c => c.id === id).hinh), t).co;
let B = ap(M, d.dbCat(M, 20)); const m = B.clip.find(c => c.lop === "V1" && c.dau === 20); assert(Math.abs(co(B, m.id, 0) - co(M, 1, 20 / 30)) < .001 && m.hinh.includes("mo:0.5"));
B = ap(M, d.dbTia(M, 1, true, 15)); assert(Math.abs(co(B, 1, 0) - 1.5) < .001);
B = ap(M, d.dbToc(M, [1], 2)); assert(Math.abs(co(B, 1, .25) - 1.5) < .001);""")

    def test_am_luong_lop(self):
        self.js("""const M = mau(); let S = { ban: M, lich: [], vi: 0 }; S = d.dbGhi(S, "a", d.dbSuaLop(M, "A1", { db: -6 })); S = d.dbGhi(S, "b", d.dbSuaLop(S.ban, "A1", { tat: true })); assert.strictEqual(d.dbLopAm(S.ban, "A1"), 0);
S = d.dbLui(S); assert(Math.abs(d.dbLopAm(S.ban, "A1") - .501) < .001); S = d.dbLui(S); assert.strictEqual(d.dbLopAm(S.ban, "A1"), 1); assert.strictEqual(S.ban.clip.length, M.clip.length); S = d.dbToi(d.dbToi(S)); assert.strictEqual(S.ban.lop.A1.tat, true); assert.strictEqual(d.dbSuaLop(M, "A1", { db: 0 }), null);""")

    def test_khung_goc(self):
        self.js("""const B = mau(), c = B.clip[0], x = (toc, v) => [d.dbPhat(B, { ...c, toc }, v), d.dbGoc(B, { ...c, toc }, v), d.dbKhoa({ ...c, toc })];
assert.deepStrictEqual([x(1, 7), x(2, 7), x(.5, 7), x(-1, 0), x(-1, 99), x(-2, 49)], [[7, 7, "a"], [14, 14, "a|2"], [3.5, 3, "a|0.5"], [0, 99, "a|-1"], [99, 0, "a|-1"], [98, 1, "a|-2"]]);""")

    def test_them_anh(self):
        self.js("""const M = mau(); M.tep = { ...TEP, h: { khung: 108000, hinh: true, tieng: false, anh: true } }; const B = ap(M, d.dbThem(M, "h", 50)); assert.deepStrictEqual(lay(B, "V1")[1], ["h", 0, 150, 50]);
assert.strictEqual(d.dbToc(B, [9], 2), null); // ảnh không có tốc độ""")

    def test_them_tach_hut(self):
        self.js("""let B = ap(mau(), d.dbThem(mau(), "a", 55)); assert.deepStrictEqual([lay(B, "V1").map(c => c[3]), lay(B, "A1").map(c => c[3])], [[0, 50, 150, 220], [0, 50, 150]]);
B = ap(mau(), d.dbThem(mau(), "s", 10)); assert.strictEqual(B.clip.find(c => c.id === 9).lop, "A3");
B = ap(mau(), d.dbTach(mau(), [1])); B = ap(B, d.dbXoa(B, [2])); assert.deepStrictEqual([lay(B, "V1").length, lay(B, "A1").length], [3, 1]);
assert.strictEqual(d.dbHut(mau(), 53, 5), 50); assert.strictEqual(d.dbHut(mau(), 53, 2), null); assert.strictEqual(d.dbTc(3723 * 30 + 7, 30), "01:02:03:07");""")

    def test_am_luong_luc_phat(self):
        self.js("""const c = clip(1, "A2", "n", 0, 300, 0, { db: -6, fade: 30, muc: "2:0 3:-12" }), b = d.dbBao(c, 30), tai = t => { let i = b.findIndex(x => x[0] >= t); if (!i) return b[0][1]; const [p, q] = [b[i - 1], b[i]]; return p[1] + (q[1] - p[1]) * (t - p[0]) / (q[0] - p[0]); };
const gan = (x, y) => assert(Math.abs(x - y) < .01, x + " " + y); gan(tai(0), 0); gan(tai(.5), .25); gan(tai(1.5), .501); gan(tai(2.5), .251); gan(tai(5), .126); gan(tai(9.5), .063); gan(tai(10), 0);""")

    def test_thao_tac_ngau_nhien_roi_hoan_tac_het(self):
        self.js("""let hat = 7; const r = n => (hat = (hat * 1103515245 + 12345) % 2147483648) % n;
for (let phim = 0; phim < 60; phim++) {
  let S = { ban: mau(), lich: [], vi: 0 }; const goc = JSON.stringify(S.ban); let lam = 0;
  for (let i = 0; i < 90; i++) {
    const B = S.ban, c = B.clip[r(B.clip.length)], f = r(d.dbPhim(B) + 60), lop = c && c.lop[0] + (1 + r(4));
    const va = c ? [() => d.dbCat(B, f), () => d.dbCat(B, f, [c.id]), () => r(3) ? null : d.dbXoa(B, [c.id]), () => d.dbXoa(B, [c.id], false), () => d.dbTia(B, c.id, !!r(2), f), () => d.dbDoi(B, c.id, f, lop), () => d.dbDoi(B, c.id, f),
      () => d.dbThem(B, "abcns"[r(5)], f, r(2) ? undefined : ["V1", "V2", "A2"][r(3)]), () => d.dbTach(B, [c.id]), () => d.dbSua(B, [c.id], { fade: r(20) * 2 }), () => d.dbCatDau(B, f), () => d.dbCatDuoi(B, f), () => d.dbToc(B, [c.id], [.5, 2, 1, -1, .3, -1.7, 4][r(7)])][r(13)]() : d.dbThem(B, "a", 0);
    if (!va) continue; lam++; S = d.dbGhi(S, "x", va); const loi = d.dbKiem(S.ban); assert.deepStrictEqual(loi, []);
    for (const x of S.ban.clip) for (const y of S.ban.clip) if (x.noi && x.noi === y.noi && x.tep === y.tep) { assert.strictEqual(x.dau - x.vao, y.dau - y.vao, "tiếng lệch hình"); }
  }
  assert(lam > 30, "làm được " + lam); const cuoi = JSON.stringify(S.ban), n = S.vi; while (S.vi) S = d.dbLui(S); assert.strictEqual(JSON.stringify(S.ban), goc);
  while (S.vi < n) S = d.dbToi(S); assert.strictEqual(JSON.stringify(S.ban), cuoi);
}""")


if __name__ == "__main__":
    unittest.main()
