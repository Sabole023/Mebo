"use strict";
// Màn Xuất file: chỉ có thông số, hàng chờ và nút xuất. Mebo tự xuất, không gọi AI.

let hangXuat = [], X = null; // X: { ten, video, d, ts, folder, chu, tuGo, u, mau, khuc }
const XP_DANG = [["h264", "MP4, H.264"], ["h265", "MP4, H.265"], ["prores", "MOV, ProRes 422 HQ"], ["wav", "WAV, chỉ tiếng"]], XP_LUFS = [[-14, "Mạng xã hội, -14"], [-16, "Podcast, -16"], [-23, "Truyền hình, -23"], [null, "Giữ nguyên"]];
const XP_PHU = [["dinh", "Dính vào hình"], ["srt", "File SRT riêng"], ["ca_hai", "Cả hai"], ["khong", "Không có"]];
const xpGiong = (a, b) => Object.keys(b).every(k => ["tu", "den"].includes(k) || a[k] === b[k]);
const xpCao = () => X.ts.canh || Math.min(2160, Math.max(1080, X.d.phim.net));
function xpTen() { // tên tự theo thông số tới khi người dùng tự gõ
  if (!X.tuGo) X.chu = `${X.d.ten}_${X.ts.dang === "wav" ? "tieng" : (xpCao() === 2160 ? "4K" : xpCao() + "p") + (X.ts.dang === "prores" ? "_prores" : "")}_v01`;
  return X.chu;
}
function dsBanDung() { const ds = cacBan("G3"); return ds.filter(p => D.dai.ban[p]).length ? ds.filter(p => D.dai.ban[p]) : ds; }

function veXuatPhim() {
  const ds = dsBanDung();
  neuDoi("man", ["xuat", D.ten, ds], () => { const m = khoa.man; khoa = { man: m }; X = X?.ten === D.ten && ds.includes(X.video) && X.moi === ds[0] ? X : null;
    thay($("#chinh"), h("div", { class: "xuat-phim" }, h("div", { id: "xp-ts" }), h("div", { class: "xp-phai" }, h("div", { id: "xp-xem" }), h("div", { id: "xp-hang" })), h("div", { id: "xp-chan", class: "chan" })));
    if (ds.length) napXuat(X?.video || ds[0], ds[0]); else thay($("#xp-ts"), h("p", { class: "mo" }, "Chưa có bản dựng nào để xuất.")); });
  neuDoi("xp-hang", [hangXuat, D.da_xuat], veHangXuat);
  neuDoi("xp-chan", [D.nhap, D.giai_doan, D.trang_thai, !!dangChep, D.dang_hoi], veChanXuat);
}
async function napXuat(v, moi = X?.moi) {
  const ten = D.ten, cu = X?.ten === ten ? X : null, d = await goi("xuat_mo", { ten, video: v }); if (D?.ten !== ten || !$("#xp-ts")) return;
  if (!d) return thay($("#xp-ts"), h("p", { class: "mo" }, "Bản này chưa xuất được."), h("div", { class: "nut" }, nut("Về Dựng phim", () => veDungPhim_("phim"))));
  X = { ten, video: v, moi, d, ts: cu ? { ...cu.ts, tu: 0, den: 0 } : d.ts, folder: cu ? cu.folder : d.folder, chu: cu?.chu, tuGo: cu?.tuGo, khuc: false, u: null };
  dungTrinhPhat("#xp-xem"); const e = $("#xp-xem"), p = $("video", e); p.src = media(ten, v); if (dsBanDung().length > 1) e.prepend(xpChonBan());
  veThongSo(); tinhXuat();
}
const xpChonBan = () => h("select", { class: "ban", "aria-label": "Chọn bản để xuất", onchange: e => napXuat(e.target.value) }, dsBanDung().map((p, i) => h("option", { value: p, selected: p === X.video }, tenFile(p) + (i ? "" : " (mới nhất)"))));
let xpLan = 0;
async function tinhXuat() { // dung lượng tính lại mỗi lần đổi thông số
  const n = ++xpLan, x = X, u = await goiThang("xuat_tinh", { ten: x.ten, video: x.video, ts: x.ts, folder: x.folder }).catch(e => ({ loi: e.message }));
  if (n !== xpLan || X !== x) return; x.u = u; veChanXuat();
}
function doiXuat(doi) { Object.assign(X.ts, doi); veThongSo(); tinhXuat(); }

function veThongSo() {
  const { ts, d } = X, e = $("#xp-ts"), cuon = e.scrollTop, o_ = document.activeElement?.id, p = d.phim, wav = ts.dang === "wav", cao = Math.min(p.w, p.h) === p.h ? p.w / p.h : p.h / p.w;
  const chon = (id, chu, ds, v, doi, ghi) => h("div", { class: "xp-o" }, h("label", { for: "xp-" + id }, chu), h("select", { id: "xp-" + id, onchange: x => doi(ds[x.target.selectedIndex][0]) }, ds.map(([k, c]) => h("option", { selected: k === v }, c))), ghi && h("small", { class: "loi" }, ghi));
  const co = c => { const dai = Math.round(c * cao / 2) * 2; return p.w >= p.h ? `${dai} × ${c}` : `${c} × ${dai}`; };
  const oGio = (k, chu) => h("div", { class: "xp-o gio" }, h("label", { for: "xp-" + k }, chu), h("input", { type: "text", id: "xp-" + k, class: "so", value: tcMs(ts[k] || (k === "den" ? p.dai : 0)), onchange: x => { const g = docTc(x.target.value); g === null ? (bao("Gõ giờ như 1:23.5"), veThongSo()) : doiXuat({ [k]: Math.min(g, p.dai) }); } }), nut("Lấy chỗ đang xem", () => doiXuat({ [k]: +$("#xp-xem video").currentTime.toFixed(2) })));
  const mbps_ = h("input", { type: "text", id: "xp-mbps", class: "so", inputmode: "decimal", value: ts.mbps ? so(ts.mbps) : "", placeholder: X.u?.mbps ? `Tự động (${so(X.u.mbps)})` : "Tự động", onchange: x => { const v = +x.target.value.replace(",", ".") || 0; if (v && !(v >= .5 && v <= 200)) { bao("Bitrate từ 0,5 tới 200 Mbps"); return veThongSo(); } doiXuat({ mbps: v }); } });
  const nay = d.mau.find(m => xpGiong(ts, m.ts))?.id;
  thay(e, h("div", { class: "xp-mau", role: "group", "aria-label": "Mẫu" }, d.mau.map(m => h("button", { type: "button", "aria-pressed": String(m.id === nay), onclick: () => doiXuat({ ...m.ts, tu: ts.tu, den: ts.den }) }, m.ten)), !nay && h("button", { type: "button", "aria-pressed": "true" }, "Tự chỉnh")),
    h("div", { class: "xp-luoi" },
      h("div", { class: "xp-o ca" }, h("label", { for: "xp-ten" }, "Tên file"), h("input", { type: "text", id: "xp-ten", maxlength: "120", value: xpTen(), oninput: x => { X.chu = x.target.value; X.tuGo = !!X.chu.trim(); } })),
      h("div", { class: "xp-o ca" }, h("span", {}, "Lưu ở"), h("div", { class: "xp-noi" }, h("span", { class: "mo", title: X.folder || d.goc }, X.folder || "Trong dự án, folder Export/Final"), nut("Chọn", async () => { const f = await goi("chon_folder"); if (f?.length) { X.folder = f[0]; veThongSo(); tinhXuat(); } }), X.folder && nut("Về mặc định", () => { X.folder = ""; veThongSo(); tinhXuat(); }, "phang"))),
      h("h2", {}, "Hình"),
      chon("dang", "Định dạng", XP_DANG, ts.dang, v => doiXuat({ dang: v })),
      !wav && [chon("canh", "Khung hình", [[0, `Bằng source, ${co(Math.min(2160, Math.max(1080, p.net)))}`], ...[720, 1080, 1440, 2160].map(c => [c, `${c === 2160 ? "4K" : c + "p"}, ${co(c)}`])], ts.canh, v => doiXuat({ canh: v }), ts.canh > p.net && "Lớn hơn source nên không nét hơn"),
        chon("fps", "Fps", [["goc", `Theo phim, ${so(eval_(p.fps))}`], ...["24", "25", "30", "50", "60"].map(f => [f, f])], ts.fps, v => doiXuat({ fps: v }), ts.fps !== "goc" && Math.abs(+ts.fps - eval_(p.fps)) > .1 && "Khác fps phim nên có thể giật"),
        ts.dang !== "prores" && h("div", { class: "xp-o" }, h("label", { for: "xp-mbps" }, "Bitrate, Mbps"), mbps_), ts.dang === "h264" && chon("nen", "Cách nén", [["auto", "Tự động"], ["khong", "Kỹ, bằng CPU"]], ts.nen, v => doiXuat({ nen: v }))],
      h("h2", {}, "Tiếng"),
      ["h264", "h265"].includes(ts.dang) && chon("aac", "Chất lượng", [[192, "AAC 192"], [320, "AAC 320"], [384, "AAC 384"]], ts.aac, v => doiXuat({ aac: v })),
      chon("lufs", "Độ lớn", XP_LUFS, ts.lufs, v => doiXuat({ lufs: v })),
      p.co_nhac && !wav && h("label", { class: "lc ca" }, h("input", { type: "checkbox", id: "xp-kn", checked: ts.ban_khong_nhac, onchange: x => doiXuat({ ban_khong_nhac: x.target.checked }) }), h("span", {}, "Thêm bản không nhạc"), hoi("Để gắn nhạc có sẵn trong TikTok hay Instagram.", "Bản không nhạc")),
      !wav && [h("h2", {}, "Khác"), p.co_phu_de && chon("phu", "Phụ đề", XP_PHU, ts.phu_de, v => doiXuat({ phu_de: v }))],
      chon("khuc", "Đoạn", [[false, `Cả phim, ${phut(p.dai)}`], [true, "Một đoạn"]], X.khuc || !!(ts.tu || ts.den), v => { X.khuc = v; doiXuat({ tu: 0, den: v ? p.dai : 0 }); }),
      (X.khuc || !!(ts.tu || ts.den)) && [oGio("tu", "Từ"), oGio("den", "Đến")]),
    h("div", { class: "hang" }, nut("Lưu thành mẫu", luuMauXuat), d.mau.find(m => m.id === nay)?.rieng && nut("Xóa mẫu này", async () => { const m = d.mau.find(x => x.id === nay); if (await goi("xuat_bo_mau", { ten_mau: m.ten }) !== undefined) { X.d.mau = d.mau.filter(x => x !== m); veThongSo(); } }, "phang")));
  e.scrollTop = cuon; if (o_?.startsWith("xp-")) $("#" + o_)?.focus();
}
const eval_ = f => { const [a, b] = String(f).split("/").map(Number); return a / (b || 1); };
async function luuMauXuat() {
  const o = h("input", { type: "text", maxlength: "40", "aria-label": "Tên mẫu", placeholder: "Ví dụ: Gửi khách", autofocus: true });
  if (!await hop("Lưu thành mẫu", dong => { o.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); dong(true); } }; return h("div", { class: "luu-moc" }, o); }, ["Hủy", null], ["Lưu", true, "chinh"]) || !o.value.trim()) return;
  if (await goi("xuat_luu_mau", { ten_mau: o.value, ts: X.ts }) === undefined) return;
  const d = await goi("xuat_mo", { ten: X.ten, video: X.video }); if (d && X) { X.d.mau = d.mau; veThongSo(); bao("Đã lưu mẫu"); }
}

function veChanXuat() {
  const e = $("#xp-chan"); if (!e || !X) return; const u = X.u, thieu = X.d.phim.thieu, het = u && !u.loi && u.mb * 2.2e6 > u.trong;
  const xuat_ = Object.assign(nut("Xuất phim", themXuat, "chinh lon"), { disabled: !u || !!u.loi || het || thieu.length > 0 });
  thay(e, h("div", { class: "xp-tin" }, u?.loi ? h("p", { class: "loi" }, u.loi) : u && h("p", {}, `Khoảng ${gb(u.mb * 1e6)}, ổ còn ${gb(u.trong)}`), het && h("p", { class: "loi" }, "Không đủ chỗ"),
      thieu.length > 0 && h("p", { class: "loi" }, `Không còn thấy ${thieu.length} file`, hoi(thieu.join(", "), "File nào")),
      D.giai_doan === "G3" && h("p", { class: "mo" }, "Phim chưa chỉnh màu"),
      D.nhap && h("p", { class: "loi" }, "Phần bạn đang chỉnh chưa có trong phim", nut("Tạo phim", taoTuNhap))),
    Object.assign(nut("Xuất project", () => { video = X.video; return moXuat(); }), { disabled: D.trang_thai === "dang_chay" || D.dang_hoi || !!dangChep, title: "Mở tiếp trong DaVinci, Premiere hoặc CapCut" }), xuat_);
}
async function themXuat() {
  if (!X.chu.trim()) X.tuGo = false;
  if (await goi("xuat_them", { ten: X.ten, video: X.video, ts: X.ts, ten_file: xpTen(), folder: X.folder }) !== undefined) bao("Đã thêm vào hàng chờ");
}
const XP_TT = { cho: "Đang chờ", loi: "Không xuất được", huy: "Đã hủy" };
function veHangXuat() {
  const e = $("#xp-hang"); if (!e) return; const co = new Set(hangXuat.filter(x => x.tt === "xong").map(x => x.file)), ds = [...[...hangXuat].reverse(), ...D.da_xuat.filter(x => !co.has(x.file)).map(x => ({ ...x, tt: "xong", ten: tenFile(x.file), du_an: D.ten }))];
  const cuon = e.scrollTop;
  thay(e, h("div", { class: "xp-dau" }, h("h2", {}, "Đã xuất và đang chờ"), hangXuat.some(x => !["cho", "chay"].includes(x.tt)) && nut("Dọn", () => goi("xuat_don"), "phang")), !ds.length && h("p", { class: "mo" }, "Chưa xuất bản nào."),
    h("ul", {}, ds.map(x => { const xem_ = x.qc?.length > 0, noi = x.du_an !== D.ten, tt = x.tt === "chay" ? `${Math.floor(x.phan * 100)}%` : x.tt === "loi" ? x.loi || XP_TT.loi : x.tt !== "xong" ? XP_TT[x.tt] : x.con === false ? "File đã bị dời hoặc xóa" : !x.qc ? "" : xem_ ? `${x.qc.length} chỗ nên xem` : "Đạt";
      return h("li", { class: x.tt }, h("div", { class: "xp-ten" }, h("b", { title: x.file || x.folder }, x.file ? tenFile(x.file) : x.ten), h("small", { class: x.tt === "loi" || x.qc?.some(y => y.nang) ? "loi" : "mo" }, [noi && x.du_an, tt].filter(Boolean).join(". "))),
        ["cho", "chay"].includes(x.tt) ? nut("Hủy", () => goi("xuat_huy", { id: x.id })) : x.tt === "xong" && x.con !== false && [xem_ && !noi && nut("Xem chỗ cần sửa", () => moQc(x)), nut("Xem phim", () => goi("xuat_xem", { ten: x.du_an, file: x.file, mo: true })), Object.assign(nut(hinh(VE.folder), () => goi("xuat_xem", { ten: x.du_an, file: x.file }), "tron"), { title: "Mở folder", ariaLabel: `Mở folder chứa ${x.ten}` })],
        x.tt === "chay" && (() => { const b = h("i", { class: "xp-thanh" }, h("b")); b.firstChild.style.width = x.phan * 100 + "%"; return b; })()); })));
  e.scrollTop = cuon;
}
async function moQc(x) {
  const v = await hop("Chỗ cần xem", dong => h("ul", { class: "gc ds-soat xp-qc" }, x.qc.map(y => h("li", {}, h("span", { class: y.nang ? "loi" : "" }, y.chu), h("span", { class: "xp-giay" }, y.giay.slice(0, 6).map(g => h("button", { type: "button", onclick: () => { dong(null); toiGiay({ giay: g, video: x.video }); } }, phut(g))))))), ["Đóng", null], D.trang_thai !== "dang_chay" && ["Nhờ AI sửa", "ai", "chinh"]);
  if (v === "ai") await goi("gui_ghi_chu", { ten: D.ten, them: `Bản xuất từ ${x.video} có chỗ cần xem lại: ${x.qc.map(y => y.chu + (y.giay.length ? ` ở giây ${y.giay.slice(0, 6).join(", ")}` : "")).join("; ")}. Kiểm từng chỗ, chỗ nào cố ý thì giữ, chỗ nào lỗi thì sửa.` });
}
