"""Hiệu ứng, chuyển cảnh, chữ và phụ đề trong các thao tác dựng, và cách viết thông số của chúng."""
import shutil
import subprocess
import unittest
from pathlib import Path

from tests.test_dungloi import DAU

G = Path(__file__).parent.parent
SCRIPTS = G / "quy-trinh/skills/dung-video/scripts"
THEM = r"""
const h = require(DL.replace("dungloi", "hieuung")), c_ = require(DL.replace("dungloi", "chuve"));
TEP["anh/trong.png"] = { khung: 108000, anh: true, hinh: true, tieng: false }; TEP.i = { khung: 108000, anh: true, hinh: true, tieng: false };
const pd = B => B.clip.filter(d.dbPd).sort((x, y) => x.dau - y.dau).map(c => [c.chu, c.dau, c.ra - c.vao]);
const co = () => ap(mau(), d.dbDatPd(mau(), [[0, 1, "một hai"], [1.2, 2.2, "ba bốn năm sáu"], [3, 4, "bảy tám"], [4.2, 5, "chín mười"]], "k:pd_gon"));
"""


@unittest.skipUnless(shutil.which("node"), "không có node")
class Lop(unittest.TestCase):
    def js(self, ma):
        r = subprocess.run(["node", "-"], input=DAU + THEM + ma, capture_output=True, text=True, encoding="utf-8", timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr[:900])

    def test_hai_ban_giong_het(self):
        for f in ("hinhve.js", "hieuung.js", "chuve.js"):
            self.assertEqual((G / "ui" / f).read_bytes(), (SCRIPTS / f).read_bytes(), f)

    def test_viet_va_doc_thong_so(self):
        self.js("""const s = "rung:0.6 vhs/2:0.5@0~em>1@2~em"; assert.strictEqual(h.huGhi(h.huDoc(s)), s); assert.deepStrictEqual(h.huDoc("la_lam:1 rung").map(x => [x.k, x.v]), [["rung", 1]]);
assert.strictEqual(h.huDoiGio(s, 1), "rung:0.6 vhs/2:0.5@-1~em>1@1~em"); assert.strictEqual(Object.keys(h.HU_CHUYEN).length, 88); for (const k of Object.values(h.HU_HAY).flat()) assert(h.HU_CHUYEN[k], k); assert.deepStrictEqual(h.huChDiem("zoom_xuyen@0.3,0.6"), ["zoom_xuyen", [.3, .6]]); assert.deepStrictEqual(h.huChDiem("mo@x"), ["mo", [.5, .5]]); assert(Object.keys(h.HU_FX).length >= 60 && Object.keys(h.HU_CHUYEN).length >= 60 && Object.keys(h.HU_LOC).length >= 30);
const k = new Set(Object.keys(h.HU_FX)); assert(Object.keys(h.HU_LOC).every(x => !k.has(x)));
for (const m in c_.CV_MAU) assert.strictEqual(c_.cvGhi(c_.cvDoc("k:" + m)), "k:" + m); assert.strictEqual(c_.cvGhi(c_.cvDoc("k:meme co:20 mau:zz co:x vt:??")), "k:meme co:20"); assert.strictEqual(c_.cvDoc("co:999").co, 60);
const g = c_.cvGio(["a", "bbbb"], 2); assert(g[0][0] === 0 && g[0][1] === g[1][0] && g[1][1] <= 2); assert.deepStrictEqual(c_.cvGio(["a", "b"], 2, "0.1,1.5"), [[.1, 1.5], [1.5, 2]]);
const n = c_.cvNgat([["aa", "bb", "cc", "dd"]], x => x.length, 6); assert.deepStrictEqual(n.map(x => x.join(" ")), ["aa bb", "cc dd"]);""")

    def test_chuyen_canh(self):
        self.js("""let B = mau(); B = ap(B, d.dbDatCh(B, 5, "xoay_trai", 14, true)); let c = B.clip.find(x => x.id === 5); assert.deepStrictEqual([c.fade, c.chuyen], [14, "xoay_trai:giu"]); // clip c dùng từ khung 0 nên không có hình dư ở đầu
assert.strictEqual(d.dbDatCh(mau(), 5, "xoay_trai", 14), null); assert.strictEqual(d.dbDatCh(mau(), 1, "mo", 14), null); assert.strictEqual(d.dbDatCh(mau(), 6, "mo", 14), null);
B = ap(mau(), d.dbDatCh(mau(), 3, "lia_trai", 20, true)); c = B.clip.find(x => x.id === 3); assert.deepStrictEqual([c.fade, c.chuyen], [20, "lia_trai"]); // đủ hình dư thì không cần đứng hình
B = ap(B, d.dbCat(B, 80)); assert.deepStrictEqual(B.clip.filter(x => x.lop === "V1").map(x => x.chuyen || ""), ["", "lia_trai", "", ""]);
B = ap(B, d.dbXoa(B, [1])); assert(B.clip.every(x => !x.chuyen)); // clip trước mất thì chuyển cảnh mất
B = ap(mau(), d.dbThem(mau(), "i", 120, "V1", "", { dai: 30 })); const i = B.clip.find(x => x.tep === "i"); B = ap(B, d.dbDatCh(B, i.id, "mo", 12)); assert.strictEqual(B.clip.find(x => x.id === i.id).fade, 12); // ảnh lúc nào cũng đủ hình""")

    def test_hieu_ung_di_theo_khi_cat(self):
        self.js("""let B = ap(mau(), d.dbSua(mau(), [3], { fx: "rung:0@0~em>1@2~em" })); B = ap(B, d.dbCat(B, 80)); const [a, b] = B.clip.filter(x => x.tep === "b" && x.lop === "V1"); assert.strictEqual(a.fx, "rung:0@0~em>1@2~em"); assert.strictEqual(b.fx, "rung:0@-1~em>1@1~em");
B = ap(mau(), d.dbSua(mau(), [1], { fx: "rung:0@0~em>1@1~em" })); B = ap(B, d.dbToc(B, [1], 2)); assert.strictEqual(B.clip.find(x => x.id === 1).fx, "rung:0@0~em>1@0.5~em");""")

    def test_dat_chu_va_lop_hieu_ung(self):
        self.js("""let B = ap(mau(), d.dbThemLop(mau(), 30, { chu: "Xin chào", kieu: "k:meme" })); let t = B.clip.find(x => x.chu); assert.deepStrictEqual([t.lop, t.dau, t.ra], ["V3", 30, 90]);
B = ap(B, d.dbThemLop(B, 200, { chu: "Hai" })); assert.strictEqual(B.clip.filter(x => x.lop === "V3").length, 2); B = ap(B, d.dbThemLop(B, 40, { chu: "Ba" })); assert(B.clip.find(x => x.chu === "Ba").lop === "V4");
B = ap(B, d.dbThemLop(B, 0, { fx: "vhs:1", dai: 50 })); const L = x => B.clip.find(c => c.chu === x || c.fx === x)?.lop; assert.deepStrictEqual([L("vhs:1"), L("Xin chào"), L("Ba")], ["V3", "V4", "V5"]); // nằm trên hình, dưới chữ
assert.strictEqual(d.dbDoi(B, t.id, 0, "V1"), null);
B = ap(B, d.dbTia(B, t.id, true, 10)); t = B.clip.find(x => x.id === t.id); assert.deepStrictEqual([t.dau, t.vao, t.ra], [10, 0, 110]); // chữ và ảnh kéo dài về trước được
B = ap(mau(), d.dbThemLop(mau(), 30, { chu: "Xin chào", kieu: "vao:mo ra:len" })); B = ap(B, d.dbCat(B, 60, [B.clip.find(x => x.chu).id])); const k = B.clip.filter(x => x.chu).map(x => x.kieu); assert.deepStrictEqual(k, ["vao:mo", "ra:len"]);""")

    def test_phu_de_di_theo_loi(self):
        self.js("""let B = co(); assert.deepStrictEqual(pd(B), [["một hai", 0, 30], ["ba bốn năm sáu", 36, 30], ["bảy tám", 90, 30], ["chín mười", 126, 24]]); assert.strictEqual(new Set(B.clip.filter(d.dbPd).map(c => c.lop)).size, 1);
let X = ap(B, d.dbXoa(B, [1])); assert.deepStrictEqual(pd(X), [["năm sáu", 0, 16], ["bảy tám", 40, 30], ["chín mười", 76, 24]]); // clip đầu dài 50 khung: câu trong nó mất, câu vắt qua còn nửa sau
X = ap(B, d.dbTia(B, 3, true, 60)); assert.deepStrictEqual(pd(X).map(x => x[1]), [0, 36, 80, 116]); X = ap(B, d.dbTia(B, 3, true, 40)); assert.deepStrictEqual(pd(X).map(x => x[1]), [0, 36, 100, 136]);
X = ap(B, d.dbTia(B, 3, false, 100)); assert.deepStrictEqual(pd(X).map(x => x[1]), [0, 36, 90, 106]); // bảy tám còn phần trước chỗ cắt
X = ap(B, d.dbToc(B, [3], 2)); assert.deepStrictEqual(pd(X).slice(2), [["bảy tám", 70, 15], ["chín mười", 91, 24]]);
X = ap(B, d.dbDoi(B, 5, 0)); assert.deepStrictEqual(pd(X), [["chín mười", 6, 24], ["một hai", 40, 30], ["ba bốn năm sáu", 76, 30], ["bảy tám", 130, 30]]); // đổi thứ tự thì câu đi cùng clip
const id = B.clip.find(c => c.chu === "ba bốn năm sáu").id; X = ap(B, d.dbCat(B, 51, [id])); assert.deepStrictEqual(pd(X).slice(1, 3).map(x => x[0]), ["ba bốn", "năm sáu"]); X = ap(X, d.dbGopPd(X, id)); assert.deepStrictEqual(pd(X), pd(B));
assert.strictEqual(pd(ap(B, d.dbDatPd(B, [[0, 1, "mới"], [.5, 2, "đè"]], ""))).length, 2);""")

    def test_huong_dan_cho_ai_du_ten(self):
        """Thêm hiệu ứng hay kiểu chữ thì phải ghi vào hướng dẫn, không thì AI không biết mà dùng."""
        tep = (G / "quy-trinh/skills/dung-video/quy-trinh/3b-hieu-ung-va-chu.md").as_posix()
        self.js(f"""const doc = require("fs").readFileSync({tep!r}, "utf8"), ten = [h.HU_FX, h.HU_LOC, h.HU_CHUYEN, c_.CV_MAU, c_.CV_VAO, c_.CV_LAP, c_.CV_TU].flatMap(Object.keys);
assert(ten.length > 150); assert.deepStrictEqual(ten.filter(x => !doc.includes("`" + x + "`")), []);""")

    def test_tach_cau_dang_sua(self):
        self.js("""const B = co(), id = B.clip.find(c => c.chu === "ba bốn năm sáu").id;
let X = ap(B, d.dbTachPd(B, id, 2, "ba bốn năm sáu")); assert.deepStrictEqual(pd(X).slice(1, 3), [["ba bốn", 36, 13], ["năm sáu", 49, 17]]);
X = ap(B, d.dbTachPd(B, id, 1, "ba lăm năm sáu bảy")); assert.deepStrictEqual(pd(X).slice(1, 3).map(x => x[0]), ["ba", "lăm năm sáu bảy"]); // lời vừa sửa chưa kịp lưu
assert.strictEqual(d.dbTachPd(B, id, 0, "ba bốn"), null); assert.strictEqual(d.dbTachPd(B, id, 2, "ba bốn"), null);""")

    def test_mot_chuyen_canh_cho_ca_phim(self):
        self.js("""let B = mau(); const V = X => X.clip.filter(c => c.lop === "V1").sort((x, y) => x.dau - y.dau); let X = ap(B, d.dbDatChHet(B, "gat_trai", 12)); const ds = V(X);
assert.strictEqual(ds[0].fade, 0); assert(ds.length > 1); for (const c of ds.slice(1)) { assert(c.fade > 0 && c.fade <= 12 && c.fade % 2 === 0); assert(c.chuyen.startsWith("gat_trai")); } assert.strictEqual(d.dbDatChHet(X, "gat_trai", 12), null);""")

    def test_ngau_nhien_roi_hoan_tac_het(self):
        self.js("""let r = 11; const ng = n => (r = r * 48271 % 2147483647) % n; const CH = Object.keys(h.HU_CHUYEN), FX = Object.keys(h.HU_FX);
for (let v = 0; v < 12; v++) { let S = { ban: co(), lich: [], vi: 0 }, lam = 0; const goc = JSON.stringify(S.ban.clip);
  for (let i = 0; i < 90; i++) { const B = S.ban, id = B.clip.length ? B.clip[ng(B.clip.length)].id : 0, f = ng(220);
    const va = [() => d.dbCat(B, f, ng(2) ? [id] : []), () => d.dbXoa(B, [id], !!ng(3)), () => d.dbTia(B, id, !!ng(2), f), () => d.dbDoi(B, id, f, ng(2) ? "V" + (1 + ng(4)) : undefined), () => d.dbToc(B, [id], [.5, 2, -1, 1][ng(4)]), () => d.dbThemLop(B, f, ng(2) ? { chu: "chữ " + i, kieu: "vao:mo ra:mo" } : { fx: FX[ng(FX.length)] + ":0.5" }),
      () => d.dbDatCh(B, id, CH[ng(CH.length)], 2 + ng(30), !!ng(2)), () => d.dbGopPd(B, id), () => d.dbSua(B, [id], { fx: "rung:0@0~em>1@1~em" }), () => d.dbThem(B, ["a", "c", "i"][ng(3)], f)][ng(10)]();
    if (!va) continue; lam++; S = d.dbGhi(S, "x", va); assert.deepStrictEqual(d.dbKiem(S.ban), [], `lần ${v}.${i}`); for (const c of S.ban.clip) assert(!d.dbPd(c) || c.chu.trim()); }
  assert(lam > 30); while (S.vi) S = d.dbLui(S); if (S.lich.length < 100) assert.strictEqual(JSON.stringify(S.ban.clip), goc); }""")


if __name__ == "__main__":
    unittest.main()
