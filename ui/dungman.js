"use strict";
// Màn Tự chỉnh: kho bên trái, phim ở giữa, thuộc tính bên phải, timeline bên dưới. Mọi thao tác đi qua lamDung để hoàn tác và tự lưu được.

let TD = null; // { ten, video, S, lut, nhe, chon, z, hut, X, muc, tuDong, phim, xem, luu }
const TD_MUC = { nhe: "Nhẹ", vua: "Vừa", net: "Nét" }, TD_COT = 150, TD_HINH = { cat: "M12 3v18M5 7l4 5-4 5M19 7l-4 5 4 5", dau: "M6 4v16M10 12h10M14 8l-4 4 4 4", duoi: "M18 4v16M14 12H4M10 8l4 4-4 4", tach: "M4 5h16v5H4zM5 17h2l2-3 3 6 3-6 2 3h2", hut: "M6 4v8a6 6 0 0 0 12 0V4h-4v8a2 2 0 0 1-4 0V4zM6 8h4M14 8h4",
  lai: "M15 14l5-5l-5-5M20 9H10a6 6 0 0 0 0 12h3", dung: "M7 4h10v16H7zM3 8v8M21 8v8", phim: "M3 7h18v11H3zM7 11h.01M11 11h.01M15 11h.01M8 14.500h8", vua: "M4 12h16M8 8l-4 4 4 4M16 8l4 4-4 4" };
const tdB = () => TD.S.ban, tdFps = () => tdB().fps[0] / tdB().fps[1], tdDuoc = () => !TD.xem;
const tdCacTep = () => { const f = TD.X?.f ?? 0; return [...new Set(tdB().clip.filter(c => !dbRong(c)).sort((a, b) => Math.abs(a.dau - f) - Math.abs(b.dau - f)).map(dbKhoa))]; };

let tdDangMo = false; // đang nạp thì lần vẽ lại màn không mở thêm lần nữa
async function moDung(moi = false) {
  if (tdDangMo || TD) return; tdDangMo = true;
  try { await moDung_(moi); } finally { tdDangMo = false; }
  if (!TD && dangTl()) { xem.tab = "phim"; veDuAn(); }
}
async function moDung_(moi) {
  const d = $("#tu-chinh"), ten = D.ten, vid = video, dau = xem.khoDau; xem.khoDau = null;
  const m = await goi("mo_dung", { ten, video: vid, moi: moi === true }); if (!m || D?.ten !== ten || !dangTl()) return;
  if (m.nhap_cu !== undefined) {
    const v = await hop("Bạn đang chỉnh dở bản khác", h("p", {}, `Bản nháp của ${tenFile(m.nhap_cu)} chưa tạo thành phim.`), ["Hủy", null], ["Bỏ nháp, chỉnh bản này", "moi"], D.video.includes(m.nhap_cu) && ["Chỉnh tiếp bản nháp", "cu", "chinh"]);
    if (v === "moi") return moDung_(true); if (v === "cu") { banXem[buocXem()] = { moi: cacBan()[0], chon: video = m.nhap_cu }; return moDung_(); } return;
  }
  $("#giua-man video")?.pause();
  await hhNap(ten); if (D?.ten !== ten || !dangTl()) return;
  TD = { ten, video: vid, S: { ban: m.ban, lich: m.lich, vi: m.vi }, lut: m.lut, nhe: {}, song: {}, anh: {}, chon: new Set(), z: 0, hut: true, X: null, tuDong: m.muc === "tu_dong", muc: m.muc === "tu_dong" ? "vua" : m.muc, phim: m.phim, xem: D.trang_thai === "dang_chay" || D.dang_hoi, luu: null, tab: dau || "v", tc: "hinh", rieng: new Set(), lop: null, noi: null, pdHet: true, phong: [] };
  const cv = h("canvas", { id: "td-hinh", "aria-label": "Màn xem" });
  thay($("#dung-phai"), h("span", { id: "td-luu", class: "mo" }),
      h("select", { id: "td-muc", "aria-label": "Độ nét lúc xem", title: "Độ nét lúc xem. Phim tạo ra luôn nét đủ.", onchange: e => datMucDung(e.target.value) }), nut("Tạo phim", xongDung, "chinh"));
  thay(d, h("div", { class: "td-ba" }, h("section", { id: "td-kho" }), h("section", { class: "td-man" }, h("div", { class: "td-san" }, cv, h("p", { id: "td-cho", hidden: true })), h("div", { id: "td-dk" })), h("section", { id: "td-tc" })),
    h("section", { id: "td-tl" }, h("div", { id: "td-cc" }), h("div", { id: "td-cuon" }, h("div", { id: "td-trong" }))));
  d.oncancel = e => e.preventDefault(); d.show(); datTl(); const T = TD; // nằm trong trang: thanh trên, các tab và thanh bước vẫn bấm được
  T.X = taoXem(cv, () => ({ B: T.S.ban, lut: T.lut, rieng: T.rieng, duong: (c, loai) => { const p = T.nhe[dbKhoa(c)]?.[loai]; return p ? media(T.ten, p) : null; }, anhMg: p => media(T.ten, "Project/Docs/" + p) }), { nhip: tdNhip, anhMg: () => TD === T && tdVeKhung(), doi: () => { tdVeDk(); tdNhip(TD.X.f); }, tut: () => tdTut(), net: async (tep, giay) => media(T.ten, await goiThang("khung_net", { ten: T.ten, tep, giay })) });
  if (!T.X) { dongDung(); return bao("Máy này chưa bật được phần vẽ hình (WebGL). Cập nhật Windows và driver card hình rồi thử lại.", true); }
  if (T.tuDong) { const g = T.X.may(), ms = T.X.thu(); T.muc = m.nhan <= 4 || /swiftshader|basic render|llvmpipe/i.test(g) || ms > 12 ? "nhe" : m.nhan >= 8 && ms < 2 ? "net" : "vua"; }
  T.X.muc(am.tat ? 0 : am.muc); T.X.dat(T.muc);
  new ResizeObserver(() => { if (TD === T) { if (!T.z) tdVua(); veTl(); tdVeKhung(); } }).observe($("#td-cuon"));
  $("#td-cuon").onscroll = () => TD === T && veTl(); $("#td-cuon").addEventListener("wheel", e => { if (!e.ctrlKey) return; e.preventDefault(); const r = $("#td-cuon").getBoundingClientRect(); tdPhong(e.deltaY < 0 ? 1.25 : .8, e.clientX - r.left - TD_COT); }, { passive: false });
  tdNoiChuot(); tdNoiKhung($(".td-san", d)); veKhoDung(); veDung(); tdLuu(); laySoNhe(); tcLayPhong();
}
function dongDung() {
  const T = TD, d = $("#tu-chinh"); if (!T) return; clearTimeout(T.hen); if (T.ban_ghi) tdGhi(); T.X?.dong(); T.mayMau?.dong(); TD = null; if (d.open) d.close(); thay(d); const p = $("#dung-phai"); if (p) thay(p); tkThoi(); T.dang?.then(() => { if (!TD && D?.ten === T.ten && xem.trang === "du_an") taiDuAn(); }); goiThang("ban_nhe", { ten: T.ten, tep: [], muc: "nhe" }).catch(() => {});
}
async function laySoNhe() { // bản nhẹ làm xong tới đâu thì hiện tới đó
  const T = TD; if (!T || T.hoi) return; T.hoi = true;
  try { while (TD === T) {
    const r = await goiThang("ban_nhe", { ten: T.ten, tep: tdCacTep(), muc: T.muc }); if (TD !== T) return; const doi = JSON.stringify(r) !== JSON.stringify(T.nhe); T.nhe = r;
    const ds = Object.values(r), con = ds.filter(x => x.cho).length, loi = ds.filter(x => x.loi).length, e = $("#td-cho"); e.hidden = !con; e.textContent = `Đang chuẩn bị hình xem, còn ${con} file`; if (loi && !T.daBao) { T.daBao = true; bao(`${loi} file không mở được, chỗ đó sẽ đen`, true); }
    if (doi) { T.X.chay || T.X.lai(); tdAnh(); tdSong(); } if (!con) break; await xemTre(700);
  } } catch { /* mất kết nối thì lần thao tác sau hỏi lại */ } finally { T.hoi = false; }
}
function datMucDung(m) { TD.tuDong = m === "tu_dong"; goi("dat_muc_xem", { v: m }); if (m !== "tu_dong") { TD.muc = m; TD.X.dat(m); laySoNhe(); } veMucDung(); }
function tdTut() { const m = Object.keys(TD_MUC), i = m.indexOf(TD.muc); if (!TD.tuDong || i < 1) return; TD.muc = m[i - 1]; bao(`Máy đang nặng nên màn xem chuyển sang mức ${TD_MUC[TD.muc]}. Phim tạo ra vẫn nét.`); TD.X.dat(TD.muc); veMucDung(); laySoNhe(); }
const veMucDung = () => thay($("#td-muc"), h("option", { value: "tu_dong", selected: TD.tuDong }, `Xem: tự động (${TD_MUC[TD.muc].toLowerCase()})`), Object.entries(TD_MUC).map(([k, chu]) => h("option", { value: k, selected: !TD.tuDong && k === TD.muc }, `Xem: ${chu.toLowerCase()}`)));

// ---------- Thao tác, lịch sử, tự lưu ----------
function lamDung(ten, va, gop = false) { // gop: kéo thanh trượt liên tục thì chỉ là một lần hoàn tác
  if (!tdDuoc()) return void bao("AI đang làm việc nên chỉ xem được"); if (!va) return void (gop || bao("Chỗ này không làm được thao tác đó"));
  if (gop && TD.gop === ten && TD.S.vi) TD.S = dbLui(TD.S), TD.S = { ...TD.S, lich: TD.S.lich.slice(0, TD.S.vi) }; TD.gop = null;
  return tdDoi(dbGhi(TD.S, ten, va), !!va.lop), gop && (TD.gop = ten), true;
}
function tdDoi(S, am = false) { TD.gop = null; TD.S = S; const co = new Set(S.ban.clip.map(c => c.id)); TD.chon = new Set([...TD.chon].filter(i => co.has(i))); if (!co.has(TD.noi)) TD.noi = null; TD.ban_ghi = true; clearTimeout(TD.hen); TD.hen = setTimeout(tdGhi, 250); tdLuu(); am && TD.X.chay ? TD.X.lopAm() : TD.X.lai(); TD.X.lopAm(); veDung(); if (tdCacTep().some(t => !TD.nhe[t])) laySoNhe(); tcNapHet(); }
function tdGhi() { const T = TD; if (!T) return; T.ban_ghi = false; const { tep, ...ban } = T.S.ban; T.dang = goiThang("luu_dung", { ten: T.ten, nhap: { ban, lich: T.S.lich, vi: T.S.vi } }).then(() => { T.loi = false; if (TD === T) tdLuu(); }, e => { T.loi = T.ban_ghi = true; if (TD === T) { tdLuu(); T.hen = setTimeout(tdGhi, 3000); } }); return T.dang; }
function tdLuu() { $("#td-luu").textContent = TD.xem ? "Chỉ xem, AI đang làm" : `${tenFile(TD.video).replace(/\.mp4$/i, "")}${TD.loi ? ", chưa lưu được, đang thử lại" : TD.S.vi || TD.S.lich.length ? TD.ban_ghi ? ", đang lưu" : ", đã tự lưu" : ""}`; $("#td-luu").classList.toggle("loi", !!TD.loi); }
const dangXemPhim = () => xem.trang === "du_an" && laPhim(buocXem());
async function xongDung() {
  if (!tdDuoc()) return bao("Chờ AI làm xong rồi mới tạo phim được"); if (!TD.S.vi) return bao("Bạn chưa đổi gì trên bản này");
  if (!await hop("Tạo phim từ bản đã chỉnh?", h("p", {}, "Mebo làm ra một bản mới, bản cũ còn nguyên. AI sẽ làm tiếp trên bản mới này."), ["Chỉnh tiếp", null], ["Tạo phim", true, "chinh"])) return;
  const T = TD; T.X.dung(); clearTimeout(T.hen); await tdGhi(); const { tep, ...ban } = T.S.ban, d = $("#tu-chinh"); d.classList.add("ban"); $("#td-cho").hidden = false; $("#td-cho").textContent = "Đang tạo phim";
  d.append($("#chep")); const v = await goi("xong_dung", { ten: T.ten, ban: { ...ban, tep: {} } }); document.body.append($("#chep")); d.classList.remove("ban"); if (TD === T) $("#td-cho").hidden = true;
  if (v === undefined) return; T.ban_ghi = false; if (TD === T) { dongDung(); xem.tab = "phim"; } if (D?.ten !== T.ten) return; await taiDuAn(); if (D?.video.includes(v) && dangXemPhim()) chonBan(v); bao(`Đã tạo ${tenFile(v)}`);
}
const tdChonDs = () => [...TD.chon], tdNhay = huong => { const m = [...new Set([0, dbPhim(tdB()), ...tdB().clip.filter(c => c.lop === "V1").map(c => c.dau)])].sort((a, b) => a - b), f = TD.X.f; TD.X.toi(huong < 0 ? m.filter(x => x < f).at(-1) ?? 0 : m.find(x => x > f) ?? f); tdDuoi(); };
const TD_LENH = {
  cat: () => lamDung("Cắt", dbCat(tdB(), TD.X.f, tdChonDs())), cat_dau: () => { const f = TD.X.f, c = tdB().clip.find(x => x.lop === "V1" && x.dau < f && dbCuoi(x) > f), dau = c?.dau; if (lamDung("Cắt đầu", dbCatDau(tdB(), f))) TD.X.toi(dau); }, cat_duoi: () => lamDung("Cắt đuôi", dbCatDuoi(tdB(), TD.X.f)),
  xoa: () => TD.noi ? tpBoNoi() : TD.chon.size ? lamDung("Xóa", dbXoa(tdB(), tdChonDs())) : bao("Chọn clip cần xóa trước"), xoa_trong: () => TD.noi ? tpBoNoi() : TD.chon.size ? lamDung("Xóa", dbXoa(tdB(), tdChonDs(), false)) : bao("Chọn clip cần xóa trước"), tach: () => TD.chon.size ? lamDung("Tách tiếng", dbTach(tdB(), tdChonDs())) : bao("Chọn clip cần tách tiếng trước"),
  hut: () => { TD.hut = !TD.hut; veCcDung(); }, to: () => tdPhong(1.5), nho: () => tdPhong(1 / 1.5), vua: () => { tdVua(); veTl(); }, phat: () => TD.X.chay ? TD.X.dung() : TD.X.phat(),
  lui1: () => tdBuoc(-1), toi1: () => tdBuoc(1), lui10: () => tdBuoc(-10), toi10: () => tdBuoc(10), truoc: () => tdNhay(-1), sau: () => tdNhay(1), dau: () => { TD.X.toi(0); tdDuoi(); }, cuoi: () => { TD.X.toi(dbPhim(tdB())); tdDuoi(); },
  hoan_tac: () => TD.S.vi && tdDuoc() && tdDoi(dbLui(TD.S)), lam_lai: () => TD.S.vi < TD.S.lich.length && tdDuoc() && tdDoi(dbToi(TD.S)), chon_het: () => { TD.chon = new Set(tdB().clip.map(c => c.id)); tdChonDoi(); }, bo_chon: () => { TD.chon.clear(); TD.noi = null; TD.pd = false; tdChonDoi(); }, them_chu: () => tcThem("don_gian", TD.X.f), phu_de: () => tcMoPd(), chuyen_canh: () => { const c = tpNoiGan(TD.X.f); c ? tpChuyen(c.id, "mo") : bao("Cần ít nhất hai clip nằm sát nhau ở lớp Hình"); },
  bang_phim: () => moPhim(() => TD.phim, p => { TD.phim = p; veCcDung(); return goi("dat_phim", { phim: p }); }), tim: () => $("#td-tim")?.focus() };
const TD_LAP = ["lui1", "toi1", "lui10", "toi10", "truoc", "sau", "to", "nho", "hoan_tac", "lam_lai"];
function tdBuoc(n) { TD.X.dung(); TD.X.toi(TD.X.f + n); tdDuoi(); }
document.addEventListener("keydown", e => {
  if (!TD || $("dialog[open]:not(#tu-chinh)") || !$("#chuyen").hidden || $("#tu-chinh").classList.contains("ban") || e.target.closest?.("#buoc, header, .dung-dau") && ["Enter", " ", "Tab"].includes(e.key)) return; const o = e.target.closest?.("input:not([type=range]), textarea");
  if (o) { if (e.key === "Escape") { e.preventDefault(); o.blur(); } return; }
  const l = phimLenh(TD.phim, phimCua(e)); if (!l) { if (e.code === "Escape") e.preventDefault(); return; } e.preventDefault(); e.stopPropagation(); if (e.repeat && !TD_LAP.includes(l)) return; TD_LENH[l]();
}, true);

// ---------- Vẽ ----------
function veDung() { veCcDung(); veTl(); veTcDung(); tdVeDk(); veMucDung(); tdNhip(TD.X.f); }
function veCcDung() {
  const b = phimBang(TD.phim), n = (id, ve, chu, tt = {}) => h("button", { type: "button", title: `${chu} (${phimChu(b[id])})`, "aria-label": chu, "data-lenh": id, onclick: e => { TD_LENH[id](); e.currentTarget.blur(); }, ...tt }, hinh(ve), tt.chu !== false && h("span", {}, chu)), it = { chu: false }, k = tdDuoc();
  thay($("#td-cc"), n("cat", TD_HINH.cat, "Cắt tại kim", { disabled: !k }), n("cat_dau", TD_HINH.dau, "Cắt đầu", { disabled: !k }), n("cat_duoi", TD_HINH.duoi, "Cắt đuôi", { disabled: !k }), n("xoa", VE.rac, "Xóa", { disabled: !k || !TD.chon.size && !TD.noi }), n("dung_hinh", TD_HINH.dung, "Đứng hình", { disabled: !k }), n("tach", TD_HINH.tach, "Tách tiếng", { disabled: !k || !tdB().clip.some(c => TD.chon.has(c.id) && c.noi) }),
    h("i", { class: "td-gian" }), n("hoan_tac", VE.ve, "Hoàn tác", { ...it, disabled: !k || !TD.S.vi }), n("lam_lai", TD_HINH.lai, "Làm lại", { ...it, disabled: !k || TD.S.vi >= TD.S.lich.length }), n("hut", TD_HINH.hut, "Hút dính", { ...it, "aria-pressed": String(TD.hut) }), n("bang_phim", TD_HINH.phim, "Phím tắt", it),
    n("nho", "M5 12h14", "Thu nhỏ timeline", it), n("vua", TD_HINH.vua, "Vừa cả phim", it), n("to", "M5 12h14M12 5v14", "Phóng to timeline", it));
}
function tdVeDk() {
  const e = $("#td-dk"); if (!e) return; const c = TD.X.chay;
  if (!e.firstChild) thay(e, h("span", { id: "td-gio", class: "so" }), h("button", { type: "button", id: "td-phat", onclick: ev => { TD_LENH.phat(); ev.currentTarget.blur(); } }), h("div", { class: "td-am" }, h("button", { type: "button", id: "td-luoi-canh", title: "Vạch canh và vùng an toàn", "aria-label": "Vạch canh và vùng an toàn", onclick: ev => { TD.canh = !TD.canh; ev.currentTarget.ariaPressed = String(TD.canh); tcVeCanh(); } }, hinh("M4 5h16v14H4zM9.300 5v14M14.700 5v14M4 9.700h16M4 14.300h16")), h("button", { type: "button", id: "td-loa", onclick: () => { am.tat = !am.tat; TD.X.muc(am.tat ? 0 : am.muc); tdVeDk(); } }), h("input", { type: "range", min: "0", max: "1", step: "0.05", value: String(am.muc), "aria-label": "Âm lượng nghe", title: "Âm lượng nghe, không đổi phim", oninput: x => { am = { muc: +x.target.value, tat: +x.target.value === 0 }; TD.X.muc(am.muc); tdVeDk(); } }), h("i", { id: "td-do", title: "Độ to của phim. Đỏ là quá to, sẽ bị bóp lại" }, h("b"), h("b"))));
  const p = $("#td-phat"); if (p.dataset.c !== String(c)) { p.dataset.c = c; thay(p, hinh(c ? VE.dung : VE.phat, c ? "dam" : "dac")); p.title = p.ariaLabel = c ? "Dừng" : "Phát"; } thay($("#td-loa"), hinh(am.tat ? VE.tat : VE.loa)); $("#td-loa").title = $("#td-loa").ariaLabel = am.tat ? "Bật tiếng" : "Tắt tiếng";
}
function tdNhip(f) {
  if (!TD?.X) return; const g = $("#td-gio"), n = tdFps(); if (g) g.textContent = `${dbTc(f, n)} / ${dbTc(dbPhim(tdB()), n)}`;
  const d_ = $("#td-do"); if (d_) TD.X.dinh().forEach((v, i) => { const db = 20 * Math.log10(v || 1e-6), b = d_.children[i]; b.style.width = Math.max(0, Math.min(100, (db + 48) / 48 * 100)) + "%"; b.classList.toggle("do", db > -.5); });
  const k = $("#td-kim"); if (k) k.style.transform = `translateX(${f * TD.z}px)`; tdVeKhung(); if (TD.X.chay) tdDuoi(); else if (tdHinhDs()[0]?.hinh?.includes("@") && !TD.henTc) TD.henTc = setTimeout(() => { if (TD) { TD.henTc = 0; veTcDung(); } }, 80);
}
function tdDuoi() { const c = $("#td-cuon"), x = TD.X.f * TD.z, r = c.clientWidth - TD_COT; if (x < c.scrollLeft || x > c.scrollLeft + r - 24) c.scrollLeft = Math.max(0, x - r * .1); }
function tdVua() { const w = $("#td-cuon").clientWidth - TD_COT - 40, n = dbPhim(tdB()); if (w > 0 && n) { TD.z = w / n; $("#td-cuon").scrollLeft = 0; } }
function tdPhong(k, neo) { const c = $("#td-cuon"), r = c.clientWidth - TD_COT, x = neo ?? Math.min(r, Math.max(0, TD.X.f * TD.z - c.scrollLeft)), f = (c.scrollLeft + x) / TD.z; TD.z = Math.min(24, Math.max((r - 40) / Math.max(1, dbPhim(tdB())) / 4, TD.z * k)); veTl(); c.scrollLeft = f * TD.z - x; veTl(); }
function tdLop() { // các lớp từ trên xuống, thêm một lớp trống ở mỗi đầu để thả clip vào
  const lop = {}; for (const c of tdB().clip) (lop[c.lop] ||= []).push({ dai: dbDai(c), file: tenFile(c.tep), loai: tdLoai(c) }); const t = tenTrack(lop), so = l => Math.max(l === "V" ? 1 : 0, ...t.filter(x => x.ma[0] === l).map(x => +x.ma.slice(1))), v = t.filter(x => x.ma[0] === "V"), a = t.filter(x => x.ma[0] === "A");
  return [{ ma: `V${so("V") + 1}`, ten: "", trong: true }, ...v, ...a, { ma: `A${so("A") + 1}`, ten: "", trong: true }];
}
const tdLoai = c => dbPd(c) ? "pd" : c.chu ? "chu" : dbRong(c) ? "hu" : "";
const TD_LOP = { "Phụ đề": "chu-l", "Hiệu ứng hình": "phu-l", "Chữ": "chu-l", "Tiếng thật": "tieng-l", "Nhạc": "nhac-l", "Hiệu ứng": "hieu-l" };
function veTl() { // chỉ vẽ phần đang nhìn thấy, phim dài vẫn nhẹ
  if (!TD?.z) return; const c = $("#td-cuon"), t = $("#td-trong"), z = TD.z, tu = c.scrollLeft / z - 200 / z, den = (c.scrollLeft + c.clientWidth) / z + 200 / z, fps = tdFps(), rong = Math.max(c.clientWidth, dbPhim(tdB()) * z + TD_COT + 400);
  t.style.width = rong + "px"; const buoc = [1 / fps, .2, .5, 1, 2, 5, 10, 15, 30, 60, 120, 300, 600, 1800].find(b => b * fps * z >= 84) || 3600, vach = [];
  for (let s = Math.max(0, Math.floor(tu / fps / buoc)) * buoc; s * fps < den; s += buoc) { const e = h("span", { class: "so" }, buoc < 1 ? dbTc(Math.round(s * fps), fps).slice(3) : phut(Math.round(s))); e.style.left = s * fps * z + "px"; vach.push(e); }
  const cu = new Map([...t.querySelectorAll(".td-clip")].map(e => [+e.dataset.id, e])), lop = tdLop(), kim = $("#td-kim") || h("i", { id: "td-kim" }), cho = $("#td-chen") || h("i", { id: "td-chen", hidden: true });
  const hang = lop.map(({ ma, ten, trong }) => { const day = h("div", { class: "td-day", "data-lop": ma }, dbTheoLop(tdB().clip, ma).filter(x => x.dau < den && dbCuoi(x) > tu).map(x => tdClip(x, cu.get(x.id), z, ten))); return h("div", { class: `td-hang ${TD_LOP[ten] || ""} ${ma === "V1" ? "hinh-l" : ""} ${trong ? "td-moi" : ""}` }, tdTenLop(ma, ten, trong), day); });
  thay(t, h("div", { class: "td-hang td-thuoc" }, h("div", { class: "td-ten" }), h("div", { class: "td-day" }, vach)), hang, h("div", { class: "td-lopkim" }, kim, cho)); kim.style.transform = `translateX(${TD.X.f * z}px)`; tdSong(); tdAnh();
}
function tdTenLop(ma, ten, trong) { // bấm tên lớp tiếng để chỉnh âm lượng cả lớp
  const am_ = !trong && ma[0] === "A", x = tdB().lop?.[ma] || {}, im = x.tat || TD.rieng.size && !TD.rieng.has(ma);
  return h("div", { class: "td-ten" + (am_ ? " bam" : "") + (TD.lop === ma && !TD.chon.size ? " chon" : "") + (am_ && im ? " im" : ""), title: trong ? "Kéo clip vào đây để thêm lớp mới" : am_ ? `Bấm để chỉnh âm lượng cả lớp ${ten}` : `Lớp ${ma}`, "data-lop-ten": am_ && ma }, trong ? null : [hinh(HINH_L[ten]), h("span", {}, ten), am_ && h("button", { type: "button", "data-tat": ma, "aria-pressed": String(!!x.tat), title: x.tat ? "Bật tiếng lớp này" : "Tắt tiếng lớp này", "aria-label": `${x.tat ? "Bật" : "Tắt"} tiếng lớp ${ten}` }, hinh(im ? VE.tat : VE.loa))]);
}
const tdTatLop = ma => { lamDung("Tắt mở lớp", dbSuaLop(tdB(), ma, { tat: !tdB().lop?.[ma]?.tat })); };
function tdBangLop(ma) {
  const x = { db: 0, tat: false, ...tdB().lop?.[ma] }, khoa_ = !tdDuoc(), so_ = h("output", { class: "so" }, `${so(x.db)} dB`), ten = tenTrack({ [ma]: dbTheoLop(tdB().clip, ma).map(c => ({ dai: dbDai(c), file: tenFile(c.tep) })) })[0]?.ten || ma;
  const nut_ = (chu, bat, lam, tt) => h("button", { type: "button", disabled: khoa_ && tt !== "nghe", "aria-pressed": String(bat), onclick: lam }, chu);
  return [h("h2", {}, `Cả lớp ${ten}`), h("label", { class: "td-truot" }, h("span", {}, "Âm lượng"), so_, h("input", { type: "range", min: "-40", max: "18", step: "0.5", value: String(x.db), disabled: khoa_ || x.tat, "aria-label": "Âm lượng cả lớp", oninput: e => { so_.textContent = `${so(+e.target.value)} dB`; lamDung(`Âm lượng lớp ${ma}`, dbSuaLop(tdB(), ma, { db: +e.target.value }), true); }, onchange: e => { TD.gop = null; e.target.blur(); veTcDung(); } })),
    h("div", { class: "td-nutnho hai" }, nut_("Tắt tiếng", x.tat, () => tdTatLop(ma)), nut_("Nghe riêng", TD.rieng.has(ma), () => { TD.rieng.has(ma) ? TD.rieng.delete(ma) : TD.rieng.add(ma); TD.X.lopAm(); veTl(); veTcDung(); }, "nghe")), TD.rieng.size > 0 && h("p", { class: "mo td-file" }, "Nghe riêng chỉ để nghe thử, phim tạo ra vẫn đủ tiếng.")];
}
const tdYAm = db => db >= 0 ? 38 - db / 18 * 32 : 38 + Math.min(40, -db) / 40 * 54; // vạch âm lượng trên clip tiếng, phần trăm từ trên xuống
function tdClip(c, e, z, ten) {
  if (!e) e = h("div", { class: "td-clip", "data-id": String(c.id) }, h("i", { class: "td-anh" }), h("canvas", { "aria-hidden": "true" }), h("i", { class: "td-fade" }), h("i", { class: "td-mocl" }), h("i", { class: "td-vach", hidden: c.lop[0] !== "A", title: "Kéo lên xuống để đổi âm lượng" }), h("span"));
  const w = Math.max(2, dbDai(c) * z); e.style.left = c.dau * z + "px"; e.style.width = w + "px"; e.classList.toggle("chon", TD.chon.has(c.id)); e.classList.toggle("mat", !!tdB().tep[c.tep]?.mat); e.classList.toggle("nho", w < 26);
  const ten_ = c.chu && cvDoc(c.kieu).dh ? dhO_(c.chu).filter(Boolean).join(", ").replace(/\s*\n\s*/g, ", ").replace(/\*/g, "") || DH_LOAI[dhTach(cvDoc(c.kieu)).loai].ten : c.chu ? c.chu.replace(/\*/g, "").replace(/\n/g, " ") : dbHu(c) ? huDoc(c.fx).map(x => tpTen(x.k)).join(", ") || "Hiệu ứng" : c.note.replace(/^((SC|T)\d+[ _]+|CHU +)+/, "").replace(/_/g, " ") || tenFile(c.tep).replace(/\.\w+$/, ""); e.lastChild.textContent = ten_; e.title = `${ten_}, ${so(dbDai(c) / tdFps())} giây`; e.classList.toggle("co-fx", !!c.fx && !dbHu(c)); e.classList.toggle("hu", dbHu(c));
  const f = e.children[2]; f.hidden = !(c.fade && c.lop[0] === "V"); f.classList.toggle("chon", TD.noi === c.id); f.title = f.hidden ? "" : `${HU_CHUYEN[huChDiem(dbTenCh(c))[0]]?.[0] || "Mờ dần"}, ${so(c.fade / tdFps())} giây. Bấm để chỉnh, kéo mép để đổi độ dài`; f.style.width = c.fade * z + "px"; f.style.left = -c.fade * z / 2 + "px";
  if (c.lop[0] === "A") e.children[4].style.top = tdYAm(c.db) + "%";
  const m = e.children[3], mk = `${c.hinh}|${c.fx}|${z}|${dbDai(c)}`; if (m.dataset.k !== mk) { m.dataset.k = mk; thay(m, (c.hinh + c.fx)?.includes("@") ? tdMocCua(c).map(t => t * tdFps() * z).filter(x => x > -1 && x < w).map(x => { const d = h("i"); d.style.left = x + "px"; return d; }) : null); } return e;
}
// Hình đầu clip và hình sóng: làm khi nhìn thấy, giữ lại theo file
const tdKhoaAnh = c => tdB().tep[c.tep]?.anh ? c.tep : `${dbKhoa(c)}|${c.vao}`;
function tdAnh() {
  const T = TD; for (const e of document.querySelectorAll(".td-clip")) { const c = T.S.ban.clip.find(x => x.id === +e.dataset.id); if (!c || c.lop[0] !== "V" || dbRong(c)) continue; const p = T.nhe[dbKhoa(c)]?.hinh, k = tdKhoaAnh(c), i = e.firstChild; if (!p || i.dataset.k === k) continue;
    const a = T.anh[k]; if (a?.url) { i.dataset.k = k; i.style.backgroundImage = `url(${a.url})`; } else if (!a) { T.anh[k] = {}; (T.hangAnh ||= []).push([k, media(T.ten, p), (dbPhat(tdB(), c, c.vao) + .5) / tdFps(), !!tdB().tep[c.tep]?.anh]); } }
  if (T.hangAnh?.length && !T.dangAnh) { T.dangAnh = true; (async () => { while (TD === T && T.hangAnh.length) { const f = T.hangAnh[0][1], ds = T.hangAnh.filter(x => x[1] === f); T.hangAnh = T.hangAnh.filter(x => x[1] !== f); while (T.X?.chay && TD === T) await xemTre(500); // đang phát thì nhường máy cho màn xem
      if (ds[0][3]) { const i = new Image(); i.src = f; try { await i.decode(); const cv = h("canvas", { width: String(Math.round(120 * i.naturalWidth / i.naturalHeight)), height: "120" }); cv.getContext("2d").drawImage(i, 0, 0, cv.width, 120); T.anh[ds[0][0]] = { cv }; } catch { /* ảnh hỏng thì để trống */ } } else await chupKhung(f, ds.map(x => x[2]), (i, a) => { T.anh[ds[i][0]] = { cv: a }; }, () => TD === T); if (TD === T) tdDanAnh(); } T.dangAnh = false; })(); }
  tdDanAnh();
}
function tdDanAnh() { // lớp cao thấp đổi theo số lớp: hàng thấp đi thì cần nhiều hình hơn mới kín clip
  const ds = []; for (const e of document.querySelectorAll(".td-clip")) { const c = tdB().clip.find(x => x.id === +e.dataset.id), k = c && tdKhoaAnh(c), a = c?.lop[0] === "V" && TD.anh[k]?.cv, i = e.firstChild; if (a) ds.push([i, a, k, `${i.clientHeight}|${Math.ceil(i.clientWidth / 60)}`]); }
  for (const [i, a, k, o] of ds) if (i.dataset.k !== k || i.dataset.o !== o) { i.dataset.k = k; i.dataset.o = o; traiHinh(i, a); }
}
function tdSong() {
  const T = TD, c0 = $("#td-cuon"), tu = c0.scrollLeft, den = tu + c0.clientWidth; for (const e of document.querySelectorAll(".td-clip")) { const c = T.S.ban.clip.find(x => x.id === +e.dataset.id); if (!c || c.lop[0] !== "A") continue; const s = T.song[c.tep];
    if (s === undefined) { T.song[c.tep] = null; goiThang("song_dung", { ten: T.ten, tep: c.tep }).then(d => { T.song[c.tep] = d; if (TD === T) tdSong(); }, () => {}); continue; } if (!s?.length) continue;
    const x0 = c.dau * T.z, a = Math.max(0, Math.floor(tu - x0)), w = Math.min(dbDai(c) * T.z, den - x0) - a, cv = e.children[1], cao = e.clientHeight, k = [a, w, cao, T.z, c.toc, c.vao, c.ra, c.db, c.muc, c.fade].join(); if (w < 2 || cv.dataset.k === k) continue;
    cv.dataset.k = k; cv.width = Math.ceil(w); cv.height = cao; cv.style.left = a + "px"; cv.style.width = Math.ceil(w) + "px"; const g = cv.getContext("2d"), fps = tdFps(), bao_ = dbBao(c, fps); let j = 0; g.fillStyle = getComputedStyle(e).getPropertyValue("--song") || "#999";
    for (let x = 0; x < w; x += 2) { const t = (a + x) / T.z / fps, t1 = (a + x + 2) / T.z / fps, g0 = dbToc_(c) > 0 ? (c.vao / fps + t) * dbToc_(c) : (dbKhung(tdB(), c) / fps - c.vao / fps - t1) * -dbToc_(c), i0 = Math.max(0, Math.floor(g0 * 20)), i1 = Math.max(i0 + 1, Math.ceil((g0 + (t1 - t) * Math.abs(dbToc_(c))) * 20)); let m = 0; for (let i = i0; i < i1; i++) m = Math.max(m, s[i] || 0); while (j < bao_.length - 2 && bao_[j + 1][0] < t) j++; const [p, q] = [bao_[j], bao_[j + 1]], v = q ? p[1] + (q[1] - p[1]) * Math.min(1, Math.max(0, (t - p[0]) / Math.max(1e-6, q[0] - p[0]))) : 1, y = Math.min(1, Math.sqrt(m / 100 * v)) * (cao - 4); g.fillRect(x, (cao - y) / 2, 1.5, Math.max(1, y)); } }
}
function tdChonDoi() { if (TD.chon.size) TD.noi = null; for (const e of document.querySelectorAll(".td-clip")) { e.classList.toggle("chon", TD.chon.has(+e.dataset.id)); e.children[2].classList.toggle("chon", TD.noi === +e.dataset.id); } veCcDung(); veTcDung(); tdVeKhung(); }

// ---------- Thuộc tính ----------
function veTcDung() {
  const e = $("#td-tc"), ds = tdB().clip.filter(c => TD.chon.has(c.id)), fps = tdFps(), goc = ds[0]; if (e.contains(document.activeElement) && ["range", "textarea", "color"].includes(document.activeElement.type) && !document.activeElement.closest("#td-pd") && e.dataset.k === [...TD.chon].join()) return; e.dataset.k = [...TD.chon].join();
  if (TD.noi) return thay(e, tpBangNoi(TD.noi, !tdDuoc())); if (!goc && TD.pd || goc && ds.every(dbPd)) return tcBangPd(e, ds);
  if (!goc && TD.lop && tdB().clip.some(c => c.lop === TD.lop)) return thay(e, tdBangLop(TD.lop));
  if (!goc) return thay(e, h("p", { class: "mo td-goi" }, "Bấm vào một clip để chỉnh."), h("button", { type: "button", onclick: tcMoPd }, "Phụ đề"));
  const nhom = tdB().clip.filter(c => dbNhom(tdB(), [goc.id]).includes(c.id)), mot = ds.every(c => nhom.includes(c)), tieng = mot ? nhom.filter(c => c.lop[0] === "A") : ds.filter(c => c.lop[0] === "A"), V = mot && nhom.find(c => c.lop === "V1"), khoa_ = !tdDuoc();
  const truot = (chu, v, lo, hi, buoc, don, doi) => { const so_ = h("output", { class: "so" }, `${so(v)} ${don}`); return h("label", { class: "td-truot" }, h("span", {}, chu), so_, h("input", { type: "range", min: String(lo), max: String(hi), step: String(buoc), value: String(v), disabled: khoa_, "aria-label": chu, oninput: x => { so_.textContent = `${so(+x.target.value)} ${don}`; doi(+x.target.value); }, onchange: () => { TD.gop = null; } })); };
  const truoc = V && dbTruoc(tdB(), V), chu = ds.every(c => c.chu), hu = ds.every(dbHu);
  const amMot = tieng.length === 1 && tieng[0], hinhDs = tdHinhDs(), anh = !!tdB().tep[goc.tep]?.anh, ngan = [chu && ["chu", cvDoc(goc.kieu).dh ? "Đồ họa" : "Chữ"], hinhDs.length && !hu && ["hinh", "Hình"], hinhDs.length && !hu && !chu && ["mau", "Màu"], hinhDs.length && ["fx", "Hiệu ứng"], mot && !anh && !chu && !hu && ["toc", "Tốc độ"], tieng.length && ["am", "Tiếng"], truoc && ["noi", "Nối"]].filter(Boolean), tc = ngan.some(x => x[0] === TD.tc) ? TD.tc : ngan[0]?.[0];
  thay(e, h("h2", {}, mot ? chu && dhCo(cvDoc(goc.kieu)) ? DH_LOAI[cvDoc(goc.kieu).dh.split("/")[1]].ten : $(`.td-clip[data-id="${goc.id}"]`)?.lastChild.textContent || tenFile(goc.tep) : `${ds.length} clip`), mot && h("p", { class: "mo td-file" }, `${dbRong(goc) ? chu ? cvDoc(goc.kieu).dh ? "Đồ họa" : "Chữ" : "Phủ lên mọi lớp bên dưới" : tenFile(goc.tep)}, dài ${so(dbDai(goc) / fps)} giây`), mot && tdB().tep[goc.tep]?.mat && h("p", { class: "loi" }, "Không thấy file này trên máy"),
    ngan.length > 1 && h("div", { class: "bp-tab td-ngan" }, ngan.map(([k, chu]) => h("button", { type: "button", "aria-pressed": String(k === tc), onclick: () => { TD.tc = k; veTcDung(); tdVeKhung(); } }, chu))),
    tc === "chu" && tcBang(ds, khoa_), tc === "fx" && tpBangFx(hinhDs, khoa_), tc === "noi" && tpBangNoi(V.id, khoa_), tc === "hinh" && tdBangHinh(hinhDs, khoa_), tc === "mau" && tdBangMau(hinhDs, khoa_), tc === "toc" && tdToc(goc, khoa_), tc === "am" && [
    tieng.length > 0 && truot("Âm lượng", tieng[0].db, -40, 18, .5, "dB", v => lamDung("Đổi âm lượng", dbSua(tdB(), tieng.map(c => c.id), { db: v, gain: String(v) }), true)),
    amMot && truot("To dần, nhỏ dần", amMot.fade / fps, 0, Math.min(5, dbDai(amMot) / fps / 2).toFixed(1), .1, "giây", v => lamDung("Đổi to dần", dbSua(tdB(), [amMot.id], { fade: Math.round(v * fps) }), true)),
    amMot?.muc && h("button", { type: "button", disabled: khoa_, onclick: () => lamDung("Bỏ nhạc lên xuống", dbSua(tdB(), [amMot.id], { muc: "" })) }, "Bỏ chỗ lên xuống tự động")]);
}

const TD_TOC = [.25, .5, 1, 1.5, 2, 4];
function tdToc(c, khoa_) { // tốc độ: nút có sẵn, ô gõ số và tua ngược
  const t = dbToc_(c), dat = v => { if (lamDung("Đổi tốc độ", dbToc(tdB(), [c.id], v))) veTcDung(); };
  const o_ = h("input", { type: "number", class: "so", min: "0.1", max: "10", step: "0.05", value: String(Math.abs(t)), disabled: khoa_, "aria-label": "Tốc độ, từ 0,1 tới 10 lần", onchange: e => { const v = +e.target.value; if (v >= .1 && v <= 10) dat(+(Math.sign(t) * v).toFixed(3)); else { e.target.value = String(Math.abs(t)); bao("Tốc độ từ 0,1 tới 10 lần"); } } });
  return h("div", { class: "td-toc" }, h("div", { class: "td-truot" }, h("span", {}, "Tốc độ"), h("span", {}, o_, " lần")), h("div", { class: "td-nutnho" }, TD_TOC.map(v => h("button", { type: "button", disabled: khoa_, "aria-pressed": String(Math.abs(t) === v), onclick: () => dat(Math.sign(t) * v) }, so(v)))),
    h("button", { type: "button", disabled: khoa_, "aria-pressed": String(t < 0), onclick: () => dat(-t) }, "Tua ngược"));
}

// ---------- Kho ----------
function veKhoDung() {
  const phep = "cdfnl".includes(TD.tab), tim = phep ? `Tìm ${TP_TAB[TD.tab].toLowerCase()}` : TD.tab === "s" ? "Tìm sticker" : TD.tab === "a" ? "Tìm âm thanh" : TD.tab === "m" ? "Tìm bài" : "Tìm clip", e = $("#td-kho"), o = h("input", { id: "td-tim", type: "text", placeholder: tim, "aria-label": tim, oninput: () => ve() }), ds = h("div", { class: "td-luoi" + (phep ? " phep" : "") });
  const ve = () => { if (phep) { thay(ds, tpLuoi(TD.tab, o.value.trim())); return tpXepMau(ds, TD.tab); } if (TD.tab === "s") { const ds_ = tkO("hinh", o.value.trim()); return thay(ds, ds_.length ? ds_ : h("p", { class: "mo" }, o.value.trim() ? "Không có sticker nào tên như vậy" : "Bấm Thêm để đưa PNG, GIF của bạn vào đây")); } if (TD.tab === "m") { const q = o.value.trim().toLowerCase(), l = D.nhac.file.filter(f => !q || f.ten.toLowerCase().includes(q)); return thay(ds, l.length ? l.map(f => h("div", { class: "td-the tieng", title: f.ten, "data-nhac": f.file }, h("i", { class: "td-khung" }, hinh(VE.nhac), h("small", { class: "so" }, phut(f.dai))), h("span", {}, f.ten), h("button", { type: "button", class: "td-them", title: "Thêm vào chỗ kim", "aria-label": `Thêm ${f.ten} vào chỗ kim` }, hinh("M5 12h14M12 5v14")))) : h("p", { class: "mo" }, q ? "Không có bài nào tên như vậy" : "Bấm Thêm để đưa nhạc của bạn vào")); }
    const q = o.value.trim().toLowerCase(), chung = TD.tab === "a" ? tkO("am", o.value.trim()) : [], am_ = TD.tab === "a", dung = new Set(tdB().clip.map(c => tenFile(c.tep))), kho = D.canh.filter(c => (c.loai === "tieng") === am_ && (!q || `${c.ten} ${c.file} ${c.ma_day}`.toLowerCase().includes(q))).sort((a, b) => (b.chon === true) - (a.chon === true)), co = new Set(D.canh.map(c => c.file_nay));
    const khac = Object.entries(tdB().tep).filter(([k, t]) => k !== DB_TRONG && !co.has(t.ten) && !t.mat && (am_ ? !t.hinh : t.hinh) && (!q || t.ten.toLowerCase().includes(q)));
    const the = (tt, anh, ten, giay) => h("div", { class: "td-the" + (am_ ? " tieng" : ""), title: ten, ...tt }, h("i", { class: "td-khung" }, anh, giay > 0 && h("small", { class: "so" }, phut(Math.max(1, giay)))), h("span", {}, ten), h("button", { type: "button", class: "td-them", title: "Thêm vào chỗ kim", "aria-label": `Thêm ${ten} vào chỗ kim` }, hinh("M5 12h14M12 5v14")));
    thay(ds, kho.map(c => { const k = h("i", { class: "k-khung" }); if (c.anh) datKhung(k, c); return the({ "data-kho": c.id }, c.anh ? k : hinh(am_ ? VE.nhac : VE.phat), `${c.ma_day ? c.ma_day + " " : ""}${c.ten}`, c.giay); }), khac.map(([t, x]) => the({ "data-tep": t }, hinh(am_ ? VE.nhac : HINH_L["Chữ"]), x.ten.replace(/\.\w+$/, ""), x.giay)), chung, !kho.length && !khac.length && !chung.length && h("p", { class: "mo" }, q ? "Không có clip nào tên như vậy" : "Chưa có file nào")); };
  if (phep && !"cd".includes(TD.tab)) tpHinhMau(); thay(e, h("div", { class: "bp-tab td-kieu" }, Object.entries(TP_TAB).map(([k, chu]) => h("button", { type: "button", "aria-pressed": String(TD.tab === k), onclick: () => { TD.tab = k; veKhoDung(); } }, chu))), h("div", { class: "td-timvathem" }, o, "fn".includes(TD.tab) && h("button", { type: "button", class: "co-hinh", title: "AI viết hiệu ứng mới theo một link", onclick: () => hhHoc(TD.tab) }, hinh("M12 5v14M5 12h14"), h("span", {}, "Từ link")), "as".includes(TD.tab) && h("button", { type: "button", class: "co-hinh", onclick: tkThem }, hinh("M12 5v14M5 12h14"), h("span", {}, "Thêm")), TD.tab === "m" && h("button", { type: "button", class: "co-hinh", onclick: async () => { await themNhac(await goi("chon_file")); await taiDuAn(); if (TD?.tab === "m") veKhoDung(); } }, hinh("M12 5v14M5 12h14"), h("span", {}, "Thêm")), TD.tab === "v" && h("button", { type: "button", class: "co-hinh", onclick: tdThemAnh }, hinh("M12 5v14M5 12h14"), h("span", {}, "Thêm ảnh")), TD.tab === "c" && h("button", { type: "button", class: "co-hinh", onclick: tcMoPd }, hinh(HINH_L["Phụ đề"]), h("span", {}, "Phụ đề"))), TD.tab === "d" && ddChonBo(), ds); ve();
}
async function tdThem(the, f, lop) { // từ kho vào timeline
  if (!tdDuoc()) return bao("AI đang làm việc nên chỉ xem được"); let tep = the.dataset.tep; const T = TD;
  if (the.dataset.nhac) { const r = await goi("tep_nhac", { ten: T.ten, file: the.dataset.nhac, fps: tdB().fps }); if (!r || TD !== T) return; tep = r.tep; T.S.ban.tep[tep] = r.tt; }
  if (the.dataset.chung) { const r = await goi("lay_kho", { ten: T.ten, ma: the.dataset.chung, fps: tdB().fps }); if (!r || TD !== T) return; tep = r.tep; T.S.ban.tep[tep] = r.tt; }
  const stk = the.dataset.chung && !!T.S.ban.tep[tep].hinh, dai = Math.round(3 * tdB().fps[0] / tdB().fps[1]); if (stk && (!lop || lop === "V1")) lop = dbLopTrong(tdB().clip, "V", Math.round(f), dai, "V2"); // sticker nằm trên hình chính
  if (!tep) { const r = await goi("tep_kho", { ten: T.ten, id: the.dataset.kho, fps: tdB().fps }); if (!r || TD !== T) return; tep = r.tep; T.S.ban.tep[tep] = r.tt; }
  const cu = new Set(tdB().clip.map(c => c.id)); if (lamDung("Thêm clip", dbThem(tdB(), tep, f, lop, TK_DS?.find(x => x.ma === the.dataset.chung)?.ten ?? "", stk ? { dai, hinh: "co:0.3" } : {}))) { TD.chon = new Set(tdB().clip.filter(c => !cu.has(c.id)).map(c => c.id)); tdChonDoi(); }
}

// ---------- Chuột ----------
function tdNoiChuot() {
  const c = $("#td-cuon"), t = $("#td-trong"), khung = e => (e.clientX - c.getBoundingClientRect().left - TD_COT + c.scrollLeft) / TD.z, lopO = e => document.elementsFromPoint(e.clientX, e.clientY).find(x => x.classList?.contains("td-day") && x.dataset.lop)?.dataset.lop, chen = $("#td-chen");
  const hut = (f, tru = []) => { const m = TD.hut ? dbHut(tdB(), f, 8 / TD.z, tru, [TD.X.f]) : null; return m ?? Math.round(f); };
  const vach = f => { const k = $("#td-chen"); k.hidden = f === null; if (f !== null) k.style.transform = `translateX(${f * TD.z}px)`; };
  const keo = (e, di, tha) => { let da = false, raf = 0, cuoi = e; const x = e.clientX, y = e.clientY; // chỉ tính là kéo khi chuột đi hơn 4 điểm
    const chay = () => { raf = 0; const r = c.getBoundingClientRect(); if (cuoi.clientX > r.right - 30) c.scrollLeft += 14; else if (cuoi.clientX < r.left + TD_COT + 20 && cuoi.clientX > r.left) c.scrollLeft -= 14; di(cuoi); };
    const m = ev => { cuoi = ev; if (!da && Math.hypot(ev.clientX - x, ev.clientY - y) < 4) return; da = true; raf ||= requestAnimationFrame(chay); }, het = ev => { cancelAnimationFrame(raf); removeEventListener("pointermove", m); removeEventListener("pointerup", het); removeEventListener("pointercancel", het); vach(null); $("#td-bong")?.remove(); if (TD) tha(ev, da && ev.type === "pointerup"); };
    addEventListener("pointermove", m); addEventListener("pointerup", het); addEventListener("pointercancel", het); };
  const bong = (e, chu, w) => { let b = $("#td-bong"); if (!b) { b = h("div", { id: "td-bong" }, chu); b.style.width = Math.min(260, Math.max(60, w)) + "px"; $("#tu-chinh").append(b); } b.style.transform = `translate(${e.clientX + 6}px, ${e.clientY + 6}px)`; };
  TD.chuot = { keo, khung, vach, bong, hut, lopO };
  const keoNoi = (e, el) => { const id = +el.dataset.id, S = TD.S, c = S.ban.clip.find(x => x.id === id), r = e.target.getBoundingClientRect(), mep = Math.min(e.clientX - r.left, r.right - e.clientX) < Math.min(9, r.width / 3); tpChonNoi(id); if (!mep || !tdDuoc()) return; let va = null; // chỗ chuyển cảnh: bấm để chọn, kéo mép để đổi độ dài
    keo(e, ev => { va = dbDatCh(S.ban, id, dbTenCh(c), Math.max(2, Math.round(Math.abs(khung(ev) - c.dau)) * 2), dbGiu(c)); TD.S = va ? { ...S, ban: dbDat(S.ban, va)[0] } : S; veTl(); $("#td-bong")?.remove(); bong(ev, `${so(tdB().clip.find(x => x.id === id).fade / tdFps())} giây`, 70); }, (ev, da) => { TD.S = S; da && va ? lamDung("Đổi độ dài chuyển cảnh", va) : veTl(); }); };
  t.onpointerdown = e => {
    if (e.button) return; const tl = e.target.closest(".td-ten.bam"); if (tl) { const n = e.target.closest("[data-tat]"); if (n) return void tdTatLop(n.dataset.tat); TD.lop = tl.dataset.lopTen; TD.noi = null; TD.pd = false; TD.chon.clear(); tdChonDoi(); return void veTl(); }
    const el = e.target.closest(".td-clip"); if (e.clientX < c.getBoundingClientRect().left + TD_COT) return; e.preventDefault(); document.activeElement?.blur?.(); $("#tu-chinh").focus(); if (el && e.target.classList.contains("td-fade")) return keoNoi(e, el);
    if (!el) { const thuoc = !!e.target.closest(".td-thuoc"); if (!thuoc && (TD.chon.size || TD.noi)) { TD.chon.clear(); TD.noi = null; tdChonDoi(); } const p = ev => TD.X.toi(khung(ev)); TD.X.dung(); p(e); return keo(e, p, () => {}); }
    const id = +el.dataset.id, x = tdB().clip.find(k => k.id === id), r = el.getBoundingClientRect(), mep = Math.min(9, r.width / 4), dau = e.clientX - r.left < mep, duoi = r.right - e.clientX < mep;
    if (e.ctrlKey) { TD.chon.has(id) ? TD.chon.delete(id) : TD.chon.add(id); return tdChonDoi(); } if (!TD.chon.has(id)) { const cu = tdB().clip.find(y => TD.chon.has(y.id)); TD.chon = new Set([id]); if (x.chu && !cu?.chu) TD.tc = "chu"; tdChonDoi(); } if (!tdDuoc()) return;
    if (e.target.classList.contains("td-vach")) { const S = TD.S; let va = null; TD.X.dung();
      return keo(e, ev => { const db = Math.max(-40, Math.min(18, Math.round((x.db - (ev.clientY - e.clientY) * .4) * 2) / 2)); va = dbSua(S.ban, [id], { db, gain: String(db) }); TD.S = va ? { ...S, ban: dbDat(S.ban, va)[0] } : S; veTl(); $("#td-bong")?.remove(); bong(ev, `${so(db)} dB`, 60); }, (ev, da) => { TD.S = S; da && va ? lamDung("Đổi âm lượng", va) : veTl(); }); }
    if (dau || duoi) { const S = TD.S, nhom = dbNhom(S.ban, [id]); let va = null; TD.X.dung(); // kéo mép: thấy kết quả ngay trong lúc kéo
      return keo(e, ev => { const m = TD.hut ? dbHut(S.ban, khung(ev), 8 / TD.z, nhom, [TD.X.f]) : null; va = dbTia(S.ban, id, dau, m ?? Math.round(khung(ev))); TD.S = va ? { ...S, ban: dbDat(S.ban, va)[0] } : S; veTl(); vach(m); }, (ev, da) => { TD.S = S; da && va ? lamDung("Kéo mép", va) : veTl(); }); }
    const lech = khung(e) - x.dau; let f = x.dau, lop = x.lop;
    keo(e, ev => { const l = lopO(ev); lop = l?.[0] === x.lop[0] ? l : lop; const m = khung(ev) - lech, a = hut(m, dbNhom(tdB(), [id])), b = hut(m + dbDai(x), dbNhom(tdB(), [id])) - dbDai(x); f = Math.max(0, Math.abs(a - m) <= Math.abs(b - m) || b === Math.round(m) ? a : b); if (lop === "V1") f = khung(ev); vach(lop === "V1" ? dbMoiNoi(tdB().clip.filter(k => k.id !== id), Math.max(0, khung(ev))) : f); bong(ev, el.lastChild.textContent, r.width); },
      (ev, da) => da ? lamDung("Dời clip", dbDoi(tdB(), id, f, lop)) : (TD.chon.size > 1 && (TD.chon = new Set([id]), tdChonDoi())));
  };
  $("#td-kho").onpointerdown = e => { const the = e.target.closest(".td-the"); if (!the || e.button) return; if (the.dataset.phep) { e.preventDefault(); if (e.target.closest(".td-bo")) return void hhBo(the.dataset.loai, the.dataset.phep); return e.target.closest(".td-them") ? void tpBam(the) : tpKeo(e, the); } if (e.target.closest(".td-bo")) return void tkBo(the.dataset.chung); if (e.target.closest(".td-them")) return void tdThem(the, TD.X.f); e.preventDefault(); let f = null, lop;
    keo(e, ev => { const am_ = the.classList.contains("tieng"), l = lopO(ev); lop = l && (l[0] === "A") === am_ ? l : l && am_ ? "A1" : l ? "V1" : null; f = lop ? Math.max(0, lop === "V1" && !the.dataset.chung ? khung(ev) : hut(khung(ev))) : null; vach(f === null ? null : lop === "V1" && !the.dataset.chung ? dbMoiNoi(tdB().clip, f) : f); bong(ev, the.title, 150); }, (ev, da) => { if (da && document.elementFromPoint(ev.clientX, ev.clientY)?.closest("#dd-anh")) return void ddTha(the); if (da && f !== null) tdThem(the, f, lop); else if (!da && the.dataset.chung) tkNghe(the); }); };
}
