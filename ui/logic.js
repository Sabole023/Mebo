"use strict";
// Quy tắc thuần, không đụng tới trang, nên kiểm được bằng node (tests/test_logic.py).

// Câu chưa trả lời. Giá trị null nghĩa là người dùng đã bấm Bỏ qua.
function conHoi(cauHoi, chon) { return cauHoi.filter(c => chon[c.id] !== null && !String(chon[c.id] ?? "").trim()).map(c => c.id); }
function chonHet(cauHoi, chon) {
  const thieu = new Set(conHoi(cauHoi, chon));
  return { ...chon, ...Object.fromEntries(cauHoi.filter(c => thieu.has(c.id) && c.de_xuat !== null).map(c => [c.id, c.lua_chon[c.de_xuat]])) };
}
// Mỗi màn đúng một nút đỏ, là việc cần làm tiếp theo.
function nutChinh({ trang_thai, soHoi, soGhi }) {
  if (trang_thai === "xong") return soGhi ? { do: "gui_ghi", xam: "sang_xuat" } : { do: "sang_xuat", xam: "can_sua" };
  if (soHoi) return { do: "hoi", xam: "can_sua" };
  return soGhi ? { do: "gui_ghi", xam: "duyet_khong_sua" } : { do: "duyet", xam: "can_sua" };
}
// Hình chồng nằm trên như phần mềm dựng, rồi tới hình chính và các lớp tiếng.
function tenTrack(lop) {
  const so = t => +t.slice(1), V = Object.keys(lop).filter(t => t[0] === "V").sort((a, b) => so(b) - so(a)), A = Object.keys(lop).filter(t => t[0] === "A").sort((a, b) => so(a) - so(b));
  const dai = t => Math.max(0, ...lop[t].map(c => c.dai)), nhac = A.filter(t => t !== "A1").sort((a, b) => dai(b) - dai(a))[0];
  return [...V, ...A].map(ma => ({ ma, ten: ma === "V1" ? "Hình" : ma[0] === "V" ? (lop[ma].every(c => c.loai === "pd") ? "Phụ đề" : lop[ma].every(c => c.loai === "hu") ? "Hiệu ứng hình" : lop[ma].every(c => /^T\d+/i.test(c.file) || c.loai) ? "Chữ" : "Hình chồng") : ma === "A1" ? "Tiếng thật" : ma === nhac ? "Nhạc" : "Hiệu ứng" }));
}
// [ít, nhiều] giây thành chữ. Hai đầu gần nhau thì nói một số; cách xa thì nói cả khoảng, không giả vờ biết chắc.
function chuPhut([it, nhieu]) {
  const tron = s => { const p = s / 60; return p < 1 ? 1 : p < 20 ? Math.round(p) : Math.round(p / 5) * 5; }, so = p => String(p).replace(".", ","), gio = p => Math.round(p / 30) / 2;
  if (nhieu < 60) return "chưa tới 1 phút";
  const a = tron(it), b = tron(nhieu), gan = nhieu / Math.max(it, 1) <= 1.6 || b - a <= 1;
  if (a >= 90) return gan || gio(a) === gio(b) ? `khoảng ${so(gio((a + b) / 2))} giờ` : `${so(gio(a))} đến ${so(gio(b))} giờ`;
  return gan ? `khoảng ${tron((it + nhieu) / 2)} phút` : `${a} đến ${b} phút`;
}
// Kho clip: lọc và sắp xếp. Clip vừa bấm đổi (giu) ở yên tại chỗ tới khi đổi bộ lọc.
const LOC_KHO = { tat: () => true, chon: c => c.chon === true, khong: c => c.chon === false, chua: c => c.chon === null };
const locKho = (ds, loc, giu = []) => ds.filter(c => LOC_KHO[loc](c) || giu.includes(c.id));
const soTen = new Intl.Collator("vi", { numeric: true });
function xepKho(ds, xep, nguoc, canh = []) {
  const THU = { nhom: ["chon", "du_phong", "chua", "loai"], kieu: ["mic", "music", "sfx", "amb", "other"] }[xep], dau = nguoc ? -1 : 1;
  const ten = (a, b) => soTen.compare(a.ten, b.ten) || soTen.compare(a.file, b.file);
  return [...ds].sort((a, b) => {
    if (xep === "ten") return dau * ten(a, b);
    if (xep === "canh") { // ngoài kịch bản luôn nằm cuối
      if (!a.ma !== !b.ma) return a.ma ? -1 : 1;
      return a.ma ? dau * (canh.indexOf(a.ma) - canh.indexOf(b.ma)) || soTen.compare(a.ma_day, b.ma_day) : ten(a, b);
    }
    if (THU) return dau * (THU.indexOf(a[xep]) - THU.indexOf(b[xep])) || ten(a, b);
    if (!a[xep] !== !b[xep]) return a[xep] ? -1 : 1; // không rõ thì luôn nằm cuối
    return dau * (a[xep] < b[xep] ? -1 : a[xep] > b[xep] ? 1 : 0) || ten(a, b);
  });
}
// Khung đã tới giờ nạp lại thì con số cũ không còn đúng. Claude ghi giây, Google ghi ngày giờ
const lucNap = x => typeof x?.resetsAt === "number" ? x.resetsAt * 1000 : Date.parse(x?.resets_at ?? "");
const conHieuLuc = han => Object.fromEntries(Object.entries(han || {}).filter(([, x]) => !(lucNap(x) <= Date.now())));
// Hạn mức hiện ở góc: khung 5 giờ nếu có, không thì khung tuần.
function conHan(han) {
  han = conHieuLuc(han);
  const [k, x] = han?.five_hour ? ["trong 5 giờ này", han.five_hour] : ["tuần này", han?.seven_day];
  return x ? { con: Math.max(0, Math.round(100 - x.utilization * 100)), khung: k } : null;
}
// Gemini còn ít mà việc sắp làm có dựng hoặc màu thì trả số phần trăm còn lại, để hỏi trước. Không cần hỏi thì null.
function nenHoiHan(han, boMay, ham, ts, D) {
  han = conHieuLuc(han); const u = uocCho(ham, ts, D), x = u?.so?.cao && han[u.so.khung];
  if (x) { const con = Math.max(0, Math.round(100 - x.utilization * 100)); return con < u.so.cao ? con : null; }
  if (boMay !== "antigravity" || !D?.giai_doan) return null;
  const G = +D.giai_doan[1], tu = ham === "tra_loi" && ts.duyet ? G + 1 : Math.min(G, 4); // sau màu là hết việc của AI
  if (!["chay", "tra_loi", "dung_nhac", "chon_phuong_an", "khong_nhac", "gui_ghi_chu", "lam_lai_nhac"].includes(ham) || tu > 4) return null;
  const den = D.muc_duyet === 6 ? tu : [1, 3, 4].find(g => g >= tu);
  if (den < 3 && !["gui_ghi_chu", "lam_lai_nhac"].includes(ham)) return null;
  const con = Math.min(...Object.values(han || {}).map(x => 100 - x.utilization * 100));
  return con < 15 ? Math.max(0, Math.round(con)) : null;
}
// Số đo của đúng việc sắp bấm; việc khác (sửa ghi chú, hỏi thêm) thì mỗi lần một khác nên không đoán
const uocCho = (ham, ts, D) => ["chay", "xac_nhan", "dung_nhac", "chon_phuong_an"].includes(ham) || ham === "tra_loi" && ts?.duyet ? D?.uoc : null;
const soVn = n => n.toLocaleString("vi-VN"), khoangSo = (a, b) => a === b ? soVn(a) : `${soVn(a)} đến ${soVn(b)}`;
function chuUoc(u, han) {
  if (!u) return null; const s = u.so, x = s?.cao && conHieuLuc(han)[s.khung];
  if (u.goi === "api") return s?.usd_cao ? { chu: `Bước sau tốn khoảng ${khoangSo(s.usd_thap, s.usd_cao)} USD`, san: s.do_san } : { chu: "Chưa có số đo cho bước sau", trong: true };
  if (!s?.cao) return { chu: "Chưa có số đo cho bước sau", trong: true };
  return { chu: `Bước sau tốn khoảng ${khoangSo(s.thap, s.cao)}% hạn mức ${s.khung === "five_hour" ? "5 giờ" : "tuần"}` + (x ? `, bạn còn ${Math.max(0, Math.round(100 - x.utilization * 100))}%` : ""), san: s.do_san };
}
// Đề xuất của AI cho bảng Chuẩn bị. Mục người dùng đã tự chọn khác thì vẫn hiện nhưng không tích sẵn
function deXuat(kq, font, b) {
  const cb = kq?.chuan_bi || {}, ds = [], them = (k, gia, ly_do) => { if (gia && b[k] !== gia) ds.push({ k, gia, ly_do, tich: !b[k] || ["de_xuat", "khong_ro"].includes(b[k]) || (b.ai_the || []).includes(k) }); };
  if (kq?.chuan_bi) them("font", font, kq.the?.cam_xuc ? `Hợp phim ${kq.the.cam_xuc}` : "");
  for (const k of ["may_quay", "phu_de", "khoang_lang", "nhac", "ty_le"]) them(k, cb[k]?.chon, cb[k]?.ly_do || "");
  return ds;
}
// Hài là phần người dùng cộng thêm vào kiểu video: "Vlog + Hài"; chỉ "Hài" là để AI chọn kiểu video
const coHai = v => /(^|[^\p{L}])hài(?!\p{L})/iu.test(v || "");
const gocKieu = v => coHai(v) ? v.split("+").map(x => x.trim()).filter(x => x && !coHai(x)).join(" + ") || "de_xuat" : v || "";
const ghepKieu = (goc, hai) => { const g = goc === "de_xuat" ? "" : goc; return hai ? [g, "Hài"].filter(Boolean).join(" + ") : g || "de_xuat"; };
const doiHai = v => ghepKieu(gocKieu(v), !coHai(v));
const doiKieu = (v, goc) => ghepKieu(gocKieu(goc), coHai(v) || coHai(goc));
// Kịch bản: nhận ra tài liệu theo đuôi (ảnh chỉ tính khi đang ở tab Kịch bản), xếp theo tên và bỏ file trùng
const laKichBan = (t, anh = false) => anh && /\.(jpe?g|png|webp)$/i.test(t) || /[^\\/]\.(docx?|pdf|xlsx?|xlsm|csv|tsv|pptx?|txt|md)$/i.test(t);
const xepFile = ds => {
  const ten = p => p.split(/[\\/]/).pop();
  return [...new Set(ds)].sort((a, b) => ten(a).localeCompare(ten(b), "vi", { numeric: true }));
};
// Kết quả AI khác soát phim, gói trong một dòng.
function tomSoat(s) {
  if (!s) return "";
  if (!s.loi.length) return s.chua ? `Chưa soát được: ${s.chua}` : "Đã soát, không thấy lỗi";
  const dem = (...tt) => s.loi.filter(x => tt.includes(x.tt)).length, sua = dem("da_sua"), chua = dem("chua_sua"), xem = dem("nen_xem", "giu");
  return "Đã soát: " + [sua && `sửa ${sua} chỗ`, chua && `${chua} chỗ chưa sửa`, xem && `${xem} chỗ nên xem`].filter(Boolean).join(", ");
}
// Timecode giờ:phút:giây.mili.
function tcMs(s) { const t = Math.max(0, Math.round((s || 0) * 1000)), p = (n, d = 2) => String(n).padStart(d, "0"); return `${p(Math.floor(t / 3600000))}:${p(Math.floor(t / 60000) % 60)}:${p(Math.floor(t / 1000) % 60)}.${p(t % 1000, 3)}`; }
function docTc(chu) { // "83.5", "1:23,5" hay "00:01:23.500" đều được; sai thì null
  const m = /^(?:(?:(\d+):)?(\d{1,2}):)?(\d+)(?:[.,](\d{1,3}))?$/.exec(String(chu).trim());
  return m && !(m[2] !== undefined && +m[3] > 59) && !(m[1] !== undefined && +m[2] > 59) ? +(m[1] || 0) * 3600 + +(m[2] || 0) * 60 + +m[3] + +`0.${m[4] || 0}` : null;
}
// Khoảng cách hai vạch thước sao cho nhãn không chen nhau.
const buocThuoc = (dai, rong, nhan = 84) => [.1, .2, .5, 1, 2, 5, 10, 15, 30, 60, 120, 300, 600, 900, 1800, 3600].find(b => b / dai * rong >= nhan) || 7200;
const doanTai = (v1, t) => v1.findIndex(c => t >= c.dau - .01 && t < c.dau + c.dai - .01);
if (typeof module !== "undefined") module.exports = { chuUoc, tomSoat, buocThuoc, chuPhut, coHai, conHan, conHoi, chonHet, deXuat, doanTai, docTc, doiHai, doiKieu, gocKieu, laKichBan, locKho, nenHoiHan, nutChinh, tcMs, tenTrack, xepFile, xepKho };
