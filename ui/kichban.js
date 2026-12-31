"use strict";
// Tab Kịch bản: mọi thứ của một phim được khai ở đây. Chưa có folder dự án thì là bản nháp, bấm AI đọc kịch bản hoặc Xác nhận mới tạo.

const KHAC = Symbol("khác"), HAI = Symbol("hài"), AI = "de_xuat";
const THE_PHIM = { the_loai: ["Vlog", "MV", "Recap", "Quảng cáo", "Phỏng vấn", "Phim ngắn"], cam_xuc: ["Hoài niệm", "Vui", "Bình yên", "Hào hứng", "Xúc động", "Sang trọng"], noi_dang: ["TikTok", "YouTube", "Facebook"], thoi_luong: ["30 giây", "1 phút", "3 phút", "10 phút"] };
const CHIP = {
  thuong_mai: [[false, "Cá nhân"], [true, "Kiếm tiền"]],
  phan_mem: [["Premiere"], ["DaVinci Resolve", "DaVinci"]],
  ty_le: [[AI, "AI chọn"], ["9:16"], ["16:9"], ["1:1"], ["4:5"]],
  muc_duyet: [[6, "Từng bước"], [3, "Ba lần"]],
};
const NHAN = { ten: "Tên", the_loai: "Kiểu video", noi_dang: "Đăng ở", thoi_luong: "Độ dài", phan_mem: "Mở bằng", thuong_mai: "Dùng để", ty_le: "Khung hình", muc_duyet: "Số lần duyệt",
  bat_buoc_co: "Bắt buộc có", khong_duoc_co: "Không được có", muc_dich: "Cho ai xem", cam_xuc: "Cảm xúc", han: "Hạn giao" };
const GHI = {
  phan_mem: "Mebo xuất timeline để bạn mở và sửa tiếp trong phần mềm này.",
  thuong_mai: "Có kiếm tiền hoặc quảng cáo thì Mebo không dùng nhạc, font và hiệu ứng chỉ cho phép dùng cá nhân.",
  muc_duyet: "Từng bước: dừng ở mọi bước. Ba lần: chỉ dừng ở phân loại, bản dựng và bản cuối.",
  khong_duoc_co: "Người hoặc cảnh không được xuất hiện trong video.",
};
const DAI = new Set(["ghi_chu", "bat_buoc_co", "khong_duoc_co"]), FILE = new Set(["voice", "logo"]);
const khung = noi => noi === "TikTok" ? "9:16" : noi === "YouTube" ? "16:9" : null;
const O_CB = {
  source: ["Source", "M3 7h6l2 2h10v10H3z", ["source", "da_sao_luu"]], font: ["Font chữ", "M5 19L12 5l7 14M7.500 14h9", ["font"]],
  may: ["Máy quay", "M3 8h4l2-3h6l2 3h4v11H3zM12 17a3.500 3.500 0 1 0 0-7a3.500 3.500 0 0 0 0 7z", ["may_quay", "lut"]], phude: ["Phụ đề", "M3 5h18v14H3zM6.500 14.500h6M15 14.500h2.500", ["phu_de", "file_phu_de"]],
  lang: ["Khoảng lặng", "M3 12h3l2-6 3 12 3-9 2 3h5", ["khoang_lang"]], nhac: ["Nhạc", "M9 18V6l10-2v12M9 18a2.500 2.500 0 1 1-5 0a2.500 2.500 0 0 1 5 0zM19 16a2.500 2.500 0 1 1-5 0a2.500 2.500 0 0 1 5 0z", ["nhac"]],
  khac: ["Yêu cầu khác", "M4 6h16M4 12h16M4 18h9", ["phan_mem", "muc_duyet", "ty_le", "thuong_mai"]],
};
const CHON_CB = {
  may_quay: [["thuong", "Màu thường", "Điện thoại, máy chụp"], ["slog3", "S-Log3", "Sony"], ["vlog", "V-Log", "Panasonic"], ["clog3", "C-Log3", "Canon"], ["lut", "LUT của tôi", "Chọn file .cube"], ["khong_ro", "Không rõ", "AI xem rồi đoán"]],
  phu_de: [["nghe", "Nghe và chép lời", "faster-whisper, chạy trên máy bạn"], ["kich_ban", "Lấy từ kịch bản", "Khi lời nói đúng kịch bản"], ["file", "File .srt của tôi", "Đã có sẵn phụ đề"], ["khong", "Không phụ đề", "Phim không cần chữ"]],
  khoang_lang: [["khong", "Không cắt", "Giữ nguyên nhịp nói"], ["vua", "Vừa", "Bỏ chỗ ngừng dài, giữ hơi thở"], ["gat", "Gắt", "Cắt sát, nhanh như TikTok"]],
  nhac: [[AI, "AI gợi ý", "Đưa danh sách để bạn nghe"], ["co", "Tôi có nhạc", "Chọn file trên máy"], ["khong", "Không nhạc", "Chỉ dùng tiếng thật"]],
};
const HS = { b: { source: [], kb: { kieu: "khong", chu: "" } }, tab: "kb", da: undefined, doi: {}, hen: null, hang: Promise.resolve(), gui: 0, thieu: [], sua: false, lan: 0, dem: null, bs: null };
const nhanhKb = () => D?.ho_so || { tt: "chua", kq: null, loi: "", cu: false, so: "chua", viec: [] };
const dangSoan = () => !D || D.trang_thai === "nhap", suaKb = () => !D || D.ho_so.sua_duoc;
const thieuKb = ds => dangSoan() && ds.some(k => HS.thieu.includes(k));

const kbTu = (chu, tep = HS.b.kb.tep || []) => ({ kieu: chu.trim() || tep.length ? "co" : "khong", chu, ...(tep.length ? { tep } : {}) }), coKb = () => HS.b.kb.kieu === "co" && (!!HS.b.kb.chu.trim() || !!HS.b.kb.tep?.length); // có file hoặc có chữ là có kịch bản, không phải chọn
function nhanHS(b, da) {
  Object.assign(HS, { b: { source: [], ...b, kb: { kieu: "khong", chu: "", ...b.kb } }, da, doi: {}, thieu: [], sua: false, dem: null, lan: HS.lan + 1 });
  const kb = kbTu(HS.b.kb.chu); if (dangSoan() && kb.kieu !== HS.b.kb.kieu) HS.b.kb = HS.doi.kb = kb; // bản nháp cũ từng phải chọn có hay không
  HS.tab = !coKb() && HS.b.source.length ? "source" : "kb";
}
function sangTab(t) { HS.tab = t; HS.sua = false; veKichBan(); $("#kb-doi [aria-pressed=true]")?.focus(); }
async function trangMoi() {
  await luuHS(); // chữ vừa gõ phải kịp vào bản nháp trước khi đọc lại
  const b = await goi("nhap"); if (!b) return;
  xem = { trang: "moi" }; D = null; khoa = {}; nhanHS({ da_sao_luu: false, ...b }, null);
  veTren(); veKichBan(); vaoKb();
  const t = await goi("kiem_brief", { b: HS.b }); if (t && xem.trang === "moi") { HS.thieu = t; veKichBan(); }
}
function vaoKb() { if (dangSoan() && HS.b.source.length) demSource(); if (!HS.bs) taiBoSung(); }

// Chỉ gửi phần vừa đổi; chữ đang gõ thì chờ ngừng tay
function datHS(doi, cham = false) {
  Object.assign(HS.b, doi); Object.assign(HS.doi, doi);
  HS.b.ai_the = (HS.b.ai_the || []).filter(k => !(k in doi));
  clearTimeout(HS.hen);
  if (cham) { HS.hen = setTimeout(luuHS, 450); return HS.hang; }
  veKichBan(); return luuHS();
}
function luuHS() {
  clearTimeout(HS.hen);
  const doi = HS.doi, da = HS.da, b = { ...HS.b }; if (!Object.keys(doi).length) return HS.hang;
  HS.doi = {}; HS.gui++;
  return HS.hang = HS.hang.then(async () => {
    if (!da) await goi("luu_nhap", { b });
    const t = await (da ? goi("sua_ho_so", { ten: da, doi }) : goi("kiem_brief", { b }));
    HS.gui--;
    if (HS.da !== da || !hienKb()) return;
    if (t) { HS.thieu = t; if (da) { D.brief = { ...D.brief, ...doi, ai_the: (D.brief.ai_the || []).filter(k => !(k in doi)) }; D.ho_so = { ...D.ho_so, thieu: t }; } }
    else if (da) { for (const k in doi) if (!(k in HS.doi)) delete HS.b[k]; HS.lan++; } // máy không nhận: hiện lại đúng bản đang lưu
    if (da && (!t || "kb" in doi || "source" in doi)) await taiDuAn(); else veKichBan();
  });
}
const hienKb = () => xem.trang === "moi" || (xem.trang === "du_an" && D && laKb());
const laKb = () => buocXem() === "G0" && (!!xem.buoc || D.trang_thai === "nhap");
async function coDuAn() { // cần folder dự án thì tạo từ bản nháp
  await luuHS();
  if (D) return D.ten;
  if (!coKb() && !HS.b.source.length) { bao("Thêm source trước đã"); sangTab("source"); return null; }
  if (HS.thieu.includes("ten") || !HS.b.ten?.trim()) { bao("Đặt tên cho phim trước đã"); $("#kb-ten").focus(); return null; }
  const ten = await goi("tao_nhap", { b: HS.b }); if (!ten) return null;
  const tab = HS.tab; HS.doi = {}; await moDuAn(ten); if (HS.tab !== tab) sangTab(tab); return ten;
}
async function docNhanh(so = false) { // so: so các cảnh với source; không thì chỉ đọc kịch bản
  if (HS.tab === "kb" && !coKb()) { bao("Thêm file hoặc viết kịch bản trước đã"); return $("#kb-chu")?.focus(); }
  if (so && !HS.b.source.length) { bao("Thêm source trước đã"); return sangTab("source"); }
  if (!await canAI(!coKb() ? "xem source" : so ? "so với source" : "đọc kịch bản")) return;
  const ten = await coDuAn(); if (!ten) return;
  HS.sua = false; if (coKb() && HS.tab !== "kb") sangTab("kb"); // kết quả hiện theo từng cảnh của kịch bản
  await goi("doc_nhanh", { ten, so });
}
async function xacNhanKb() {
  if (!await canAI("dựng phim")) return;
  const ten = await coDuAn(); if (!ten) return;
  if (await goi("xac_nhan", { ten }) !== undefined) { xem.buoc = null; await taiDuAn(); }
}

// ---------- Màn ----------
function veKichBan() {
  const da = D ? D.ten : null;
  if (HS.da !== da) { luuHS(); nhanHS(D.brief, da); HS.thieu = D.ho_so.thieu; vaoKb(); }
  else if (D && !HS.gui) { HS.b = { ...HS.b, ...D.brief, ...HS.doi, kb: { kieu: "khong", chu: "", ...(HS.doi.kb || D.brief.kb) } }; if (!Object.keys(HS.doi).length) HS.thieu = D.ho_so.thieu; }
  const b = HS.b, n = nhanhKb(), s = suaKb();
  neuDoi("man", ["kb", da], () => { const m = khoa.man; khoa = { man: m }; thay($("#chinh"), h("div", { class: "kb" }, h("div", { class: "kb-cot" }, h("div", { id: "kb-dau" }), h("div", { id: "kb-giua" })), h("div", { class: "kb-cot", id: "kb-phai" }))); });
  neuDoi("kbd", [HS.lan, s], veKbDau);
  neuDoi("kbt", [HS.lan, s, HS.tab, coKb(), b.source.length, thieuKb(["source", "da_sao_luu"]), loiSource()], veKbTab);
  neuDoi("kbg", [HS.lan, HS.tab, b.kb.tep, n.viec, HS.tab === "source" && [coKb(), b.source, HS.dem], HS.sua, s, dangSoan(), n.tt, n.buoc, n.loi, n.kq, n.cu, n.so, b.source.length > 0, D?.canh.length, !HS.thieu.length], () => giuCho($("#kb-giua"), veKbGiua));
  neuDoi("kbp", [{ ...b, kb: 0 }, HS.thieu, HS.dem, HS.bs, s, D?.trang_thai, D?.canh.length, n.tt, n.cu, n.kq?.chuan_bi], veKbPhai);
}
function veKbDau() {
  const o = h("input", { type: "text", id: "kb-ten", "aria-label": "Tên phim", placeholder: "Đặt tên cho phim", autocomplete: "off", maxlength: "80", disabled: !suaKb(), oninput: () => datHS({ ten: o.value }, true) });
  o.value = HS.b.ten || "";
  thay($("#kb-dau"), o, h("div", { class: "kb-doi", id: "kb-doi", role: "group", "aria-label": "Phần đang nhập" }));
}
function veKbTab() { // hai thứ để làm phim: kịch bản có thì tốt, source thì phải có
  const can = thieuKb(["source", "da_sao_luu"]) || !!loiSource(), xong = { kb: coKb(), source: !can && HS.b.source.length > 0 };
  thay($("#kb-doi"), [["kb", "Kịch bản"], ["source", "Source"]].map(([k, chu]) =>
    h("button", { type: "button", class: k === "source" && can ? "can" : "", title: xong[k] ? "Đã có" : k === "kb" ? "Không bắt buộc" : "Bắt buộc", "aria-pressed": String(HS.tab === k), onclick: () => sangTab(k) }, chu, xong[k] && h("span", { class: "kb-tich", "aria-label": "đã có" }, "✓"))));
}
const BUOC_NHANH = { quet: "Đang quét source", nghe: "Đang nghe lời nói trong clip", kich_ban: "AI đang đọc kịch bản", doc: "AI đang xem source" };
function nutDoc(chu) {
  const n = nhanhKb();
  if (n.tt === "dang") return [h("span", { class: "kb-cho", role: "status" }, h("i", {}), h("i", {}), h("i", {}), BUOC_NHANH[n.buoc] || "Đang đọc"), nut("Dừng", () => goi("huy_doc_nhanh", { ten: D.ten }))];
  return dangSoan() && [n.loi && h("span", { class: "loi" }, n.loi), nut(n.loi ? "Thử lại" : chu, () => docNhanh(!!n.loi && !!n.so_source && !n.cu), "kb-doc" + ((n.tt === "xong" && !n.cu) || !HS.thieu.length ? "" : " chinh"))];
}
const nhe = () => CH.cd.che_do === "chat_luong" ? "" : ", dùng model nhẹ";
const GUI_KB = () => `Mebo gửi chữ và hình trong kịch bản tới hãng AI bạn chọn${nhe()}. Chưa cần source. Nhiều hình thì tốn thêm token.`;
const GUI_AI = () => `Mebo gửi kịch bản và ảnh nhỏ của từng clip tới hãng AI bạn chọn${nhe()}. Đây là bước xem nhanh nên có thể nhầm. Tab Phân tích sẽ kiểm kỹ hơn.`;
function anhClip(ids) {
  return h("div", { class: "kb-anhs" }, ids.map(i => D.canh.find(c => c.id === i)).filter(Boolean).slice(0, 3).map(c => Object.assign(nen(h("i", { class: "kb-anh" }, !c.anh && hinh(c.loai === "tieng" ? VE.nhac : HINH.G3)), D.ten, c.anh), { title: c.file })));
}
const khungNhanXet = x => h("div", { class: "kb-nx" }, h("b", {}, x.tom || "AI nhận xét kịch bản"), h("ul", {}, [["Hình", x.hinh ? [x.hinh] : []], ["Giữ", x.tot], ["Nên sửa", x.can_sua]].map(([chu, ds]) => ds.map(y => h("li", { class: chu === "Nên sửa" ? "" : "mo" }, h("strong", {}, chu), h("span", {}, y))))));
const coDeXuat = () => { const n = nhanhKb(); return dangSoan() && n.tt === "xong" && !n.cu && n.kq?.chuan_bi && Object.keys(n.kq.chuan_bi).length > 0; };
async function moDeXuat() {
  const kq = nhanhKb().kq, kho = kq.font.length ? await goi("cac_font", { thuong_mai: !!HS.b.thuong_mai }) || [] : []; // phim kiếm tiền thì bỏ font chỉ cho cá nhân
  const ds = deXuat(kq, kq.font.find(t => kho.some(f => f.ten === t)), HS.b); if (!ds.length) return bao("Bảng Chuẩn bị đã đúng như AI đề xuất");
  const TEN = { font: "Font chữ", may_quay: "Máy quay", phu_de: "Phụ đề", khoang_lang: "Khoảng lặng", nhac: "Nhạc", ty_le: "Khung hình" };
  const chu = (k, v) => v === AI && k !== "nhac" ? "AI chọn" : CHON_CB[k]?.find(([m]) => m === v)?.[1] ?? (k === "nhac" ? "Nhạc của bạn" : tenFile(String(v)));
  const o = ds.map(x => h("input", { type: "checkbox", checked: x.tich }));
  const v = await hop("AI đề xuất", h("div", { class: "luu-moc kb-dx" }, ds.map((x, i) => h("label", { class: "lc" }, o[i], h("span", {}, h("b", {}, `${TEN[x.k]}: ${chu(x.k, x.gia)}`), h("small", {}, [x.ly_do, HS.b[x.k] && !x.tich && `bạn đang chọn ${chu(x.k, HS.b[x.k])}`].filter(Boolean).join(", ")))))), ["Để sau", null], ["Dùng mục đã tích", true, "chinh"]);
  if (!v) return;
  const doi = Object.fromEntries(ds.filter((x, i) => o[i].checked).map(x => [x.k, x.gia])); if (!Object.keys(doi).length) return;
  await datHS({ ...doi, ...(doi.may_quay ? { lut: "" } : {}) });
  if (doi.phu_de === "nghe") await moiTai("whisper");
  if (["vua", "gat"].includes(doi.khoang_lang)) await moiTai("auto_editor");
}
const CAN_CO = { du: "Đủ", nghi: "Chưa chắc", thieu: "Thiếu" };
function giuCho(e, ve) { // vẽ lại khi đang gõ thì con trỏ ở nguyên chỗ
  const a = document.activeElement, o = a?.tagName === "TEXTAREA" && e.contains(a) && [a.selectionStart, a.selectionEnd, a.scrollTop];
  ve(); const m = o && $("textarea", e); if (m) { m.focus({ preventScroll: true }); m.setSelectionRange(o[0], o[1]); m.scrollTop = o[2]; }
}
const tepKb = () => HS.b.kb.tep || [];
function khungTep(s) { // file là file: chỉ hiện tên và những gì có bên trong, không đổ chữ ra màn hình
  const tep = tepKb(), ke = t => t.luu_y || [t.trang && `${t.trang} trang`, t.hinh && `${t.hinh} hình`, !t.trang && !t.hinh && `${so(t.chu)} chữ`].filter(Boolean).join(", ");
  const o = tep.map((t, i) => h("li", {}, h("i", {}, t.ten.split(".").pop().slice(0, 4)), h("div", {}, h("b", { title: t.ten }, t.ten), h("small", { class: "mo" }, ke(t))), s && h("button", { type: "button", class: "phang", title: "Bỏ file này", "aria-label": `Bỏ ${t.ten}`, onclick: () => { HS.lan++; datHS({ kb: kbTu(HS.b.kb.chu || "", tep.filter((_, j) => j !== i)) }); } }, "×")));
  return (s || tep.length > 0) && h("div", { class: "kb-file" }, tep.length > 0 && h("ul", { class: "kb-tep" }, o), s && nut(tep.length ? "Thêm file" : "Chọn file", async () => { const f = await goi("chon_file", { kich_ban: true }); if (f?.length) napKichBan(f); }), s && !tep.length && h("span", { class: "mo" }, "Word, PDF, Excel, PowerPoint, ảnh"),
    s && hoi("AI xem cả chữ lẫn hình minh họa trong file, kể cả PDF scan và ảnh storyboard. Mebo chép một bản vào dự án, file gốc không đổi. File có mật khẩu thì bỏ mật khẩu trước.", "Chọn file kịch bản"));
}
const khungViec = ds => h("ol", { class: "kb-viec" }, ds.map(v => h("li", { class: v.xong ? "" : "dang" }, v.xong ? h("i", { "aria-label": "xong" }, "✓") : h("i", {}), h("span", {}, v.chu))));
const hinhKb = i => `Project/Docs/kich-ban/hinh/hinh-${i}.jpg`;
const anhKb = ids => (ids || []).slice(0, 3).map(i => h("button", { type: "button", class: "kb-hinh", title: `Hình ${i} trong kịch bản`, "aria-label": `Xem hình ${i} trong kịch bản`, onclick: () => hop(`Hình ${i} trong kịch bản`, h("img", { class: "kb-to", src: media(D.ten, hinhKb(i)), alt: "" }), ["Đóng", null]) }, h("img", { src: media(D.ten, hinhKb(i)), alt: "", loading: "lazy" })));
function veKbGiua() {
  if (HS.tab === "source") return veTabSource();
  const n = nhanhKb(), s = suaKb(), g = $("#kb-giua"), q = n.kq, ds = coKb() && q?.canh, dang = n.tt === "dang", tep = tepKb();
  const lai = n.cu && !n.loi ? h("span", { class: "mo" }, "Kịch bản đã đổi") : null, dauFile = khungTep(s && !dang);
  if (dang) return thay(g, h("div", { class: "kb-giay" }, dauFile, h("div", { class: "kb-dang", role: "status" }, khungViec(n.viec)), h("div", { class: "kb-chan" }, h("span", { class: "kb-day" }), nut("Dừng", () => goi("huy_doc_nhanh", { ten: D.ten })))));
  if (ds?.length && !HS.sua) {
    const dem = k => ds.filter(c => c.can === k).length;
    return thay(g, h("div", { class: "kb-giay" }, dauFile, h("div", { class: "kb-kq" }, n.viec.length > 0 && h("details", { class: "kb-dalam", open: HS.moViec, ontoggle: e => { HS.moViec = e.target.open; } }, h("summary", {}, `AI đã làm ${n.viec.length} việc`), khungViec(n.viec)), q.nhan_xet && khungNhanXet(q.nhan_xet),
      h("ol", { class: "kb-ds" }, ds.map((c, i) => h("li", {}, h("span", { class: "so mo" }, String(i + 1)), h("div", {}, h("b", {}, c.ten), h("small", { class: "mo" }, c.ly_do), c.y_do && h("small", { class: "kb-ydo" }, c.y_do)), h("div", { class: "kb-anhs" }, anhKb(c.hinh), ...anhClip(c.clip).childNodes), c.can && h("strong", { class: "kb-" + c.can }, CAN_CO[c.can]))))),
      h("div", { class: "kb-chan" }, s && h("button", { type: "button", onclick: () => { HS.sua = true; veKichBan(); $("#kb-chu").focus(); } }, tep.length ? "Dặn thêm" : "Sửa kịch bản"),
        lai || h("span", { class: "mo" }, n.so === "chua" ? `${ds.length} cảnh` : [n.so === "cu" && "Source đã đổi", dem("du") + " cảnh đủ", dem("nghi") && dem("nghi") + " chưa chắc", dem("thieu") && dem("thieu") + " thiếu"].filter(Boolean).join(", ")), h("span", { class: "kb-day" }), n.cu || n.loi ? nutDoc("Đọc lại") : dangSoan() && n.so !== "dung" && [hoi(GUI_AI(), "So với source"), nut("So với source", () => docNhanh(true), "kb-so")])));
  }
  const o = h("textarea", { id: "kb-chu", "aria-label": tep.length ? "Dặn thêm cho AI" : "Kịch bản", placeholder: !s ? "Phim này không có kịch bản" : tep.length ? "Dặn thêm cho AI, không bắt buộc." : "Chọn file ở trên, thả file vào đây, hoặc viết thẳng kịch bản, mỗi cảnh một đoạn.\n\nKhông có kịch bản thì bỏ trống, AI tự nghĩ phim từ source.", readOnly: !s, maxlength: "200000", oninput: () => { HS.sua = true; datHS({ kb: kbTu(o.value) }, true); } }); // đang gõ thì ô chữ ở nguyên, không đổi sang danh sách cảnh
  o.value = coKb() || dangSoan() ? HS.b.kb.chu : "";
  thay(g, h("div", { class: "kb-giay" }, dauFile, o, s && h("div", { class: "kb-chan" },
      HS.sua && ds?.length > 0 && h("button", { type: "button", onclick: () => { HS.sua = false; luuHS(); veKichBan(); } }, "Xem các cảnh"), h("span", { class: "kb-day" }), dangSoan() && hoi(GUI_KB(), "AI đọc gì"), nutDoc(ds?.length ? "Đọc lại" : "AI đọc kịch bản"))));
}
function veTabSource() {
  const n = nhanhKb(), g = $("#kb-giua"), src = HS.b.source, d = HS.dem, soan = dangSoan(), loi = loiSource(), nhom = !coKb() && n.kq?.nhom;
  if (!src.length) return thay(g, h("div", { class: "kb-tha", id: "tha" }, hinh(VE.vao), h("h1", {}, "Thả source vào đây"), h("p", { class: "mo" }, "Video và âm thanh. Phải có source mới dựng được phim"), soan && h("div", { class: "hang" }, nutThemSource("chinh"))));
  const tin = !soan ? "Source đã chốt khi xác nhận." + (D.chon_lai_duoc ? "" : D.trang_thai === "dang_chay" ? " Tạm dừng AI để chọn lại." : " Phim đã dựng thì tạo dự án mới để đổi source.") : !d ? "Đang đếm file..." : d.khong_thay.length ? "Không thấy: " + d.khong_thay.join(", ") : !d.du_cho ? `Ổ chứa dự án chỉ còn ${gb(d.trong)}` : loi || `${d.so_file} file, ${gb(d.dung_luong)}` + (d.anh ? `. Có ${d.anh} ảnh, Mebo chưa dùng được ảnh` : "");
  const luu = h("label", { class: "lc" }, h("input", { type: "checkbox", checked: !!HS.b.da_sao_luu, disabled: !soan, onchange: e => { luu.classList.toggle("can", !e.target.checked); datHS({ da_sao_luu: e.target.checked }); } }), h("span", {}, "Tôi đã sao lưu source"),
    hoi("Mebo di chuyển source vào folder dự án sau khi bạn duyệt Phân loại. Nên có một bản sao ở ổ khác.", "Vì sao cần sao lưu"));
  luu.classList.toggle("can", soan && !HS.b.da_sao_luu);
  thay(g, h("div", { class: "kb-giay" }, h("div", { class: "kb-nguon" }, soan && h("div", { class: "tha", id: "tha" }, h("span", {}, "Thả thêm vào đây"), nutThemSource("")),
    h("ul", { class: "ds-file" }, src.map(p => h("li", {}, h("span", {}, p), soan && nut("Đổi", () => doiSource(p), "phang"), soan && (src.length > 1 || !D) && nut("Bỏ", () => { datHS({ source: src.filter(x => x !== p) }); demSource(); }, "phang")))),
    h("p", { class: loi ? "loi" : "mo" }, tin, soan && d && !loi && hoi(d.cung_o ? "Source cùng ổ với dự án nên di chuyển ngay, không tốn thêm chỗ." : `Source ở ổ khác: Mebo chép sang, so khớp từng file rồi mới xóa bản cũ. Ổ đích còn ${gb(d.trong)}.`, "Cách di chuyển")), !soan && D.chon_lai_duoc && h("div", { class: "hang-nut" }, nut("Chọn lại source", chonLaiSource)), luu,
    nhom?.length > 0 && h("ol", { class: "kb-ds kb-nhom" }, nhom.map(c => h("li", {}, h("span", {}), h("div", {}, h("b", {}, c.ten), h("small", { class: "mo" }, `${c.clip.length} clip`)), anhClip(c.clip))))),
  h("div", { class: "kb-chan" }, n.tt !== "dang" && h("span", { class: "mo" }, coKb() ? "" : n.cu && nhom?.length ? "Kết quả cũ, nên xem lại" : "Chưa có kịch bản nên AI tự nghĩ phim, bạn duyệt dàn ý ở tab Phân tích"), h("span", { class: "kb-day" }), n.tt !== "dang" && soan && hoi(GUI_AI(), "AI xem gì"),
    coKb() && n.tt !== "dang" && !n.loi ? soan && nut("So với kịch bản", () => docNhanh(true), "kb-so") : nutDoc(nhom?.length ? "Xem lại" : "Xem nhanh source"))));
}
async function napKichBan(files) { // nhận nguyên file, Mebo chỉ mở thử để biết bên trong có gì
  bao("Đang mở file"); const ds = await goi("xem_kich_ban", { duong: xepFile(files) }); if (!ds) return;
  const duoc = ds.filter(t => !t.loi), hong = ds.filter(t => t.loi), cu = (HS.b.kb.tep || []).filter(t => !duoc.some(x => x.ten === t.ten)), tep = [...cu, ...duoc];
  if (tep.length > 20) return bao("Mỗi phim tối đa 20 file kịch bản", true);
  if (duoc.length) { HS.tab = "kb"; HS.sua = false; HS.lan++; datHS({ kb: kbTu(HS.b.kb.chu || "", tep) }); }
  if (hong.length) hop(duoc.length ? "Có file chưa đọc được" : "Chưa đọc được file", h("ul", { class: "luu-moc" }, hong.map(t => h("li", {}, `${t.ten}: ${t.loi}`))), ["Đã hiểu", null, "chinh"]); else bao(`Đã nhận ${duoc.length > 1 ? duoc.length + " file" : duoc[0].ten}`);
}
const nutThemSource = lop => [nut("Chọn folder", async () => { const f = await goi("chon_folder"); if (f?.length) themSource(f); }, lop), nut("Chọn file", async () => { const f = await goi("chon_file"); if (f?.length) themSource(f); })];
async function doiSource(cu) { // giữ đúng chỗ trong danh sách, chọn được folder hoặc file
  const v = await hop("Đổi source", h("p", { class: "mo" }, tenFile(cu)), ["Hủy", null], ["Chọn file", "chon_file"], ["Chọn folder", "chon_folder", "chinh"]);
  const f = v && await goi(v); if (!f?.length || !dangSoan()) return;
  datHS({ source: [...new Set(HS.b.source.flatMap(x => x === cu ? f : [x]))], da_sao_luu: null }); demSource();
}
async function chonLaiSource() {
  const ten = D.ten;
  if (!await hop("Chọn lại source?", h("p", {}, (D.da_di_chuyen ? "Video gốc trở về chỗ cũ, rồi dự án quay lại bước soạn. " : "Dự án quay lại bước soạn. ") + "Kịch bản và brief vẫn còn. AI sẽ phân loại lại từ đầu với source mới."), ["Hủy", null], ["Chọn lại", true, "chinh"])) return;
  if (await goi("chon_lai_source", { ten }) !== undefined) { await moDuAn(ten); sangTab("source"); }
}
function themSource(f) { if (!dangSoan()) return bao("Source đã chốt khi xác nhận", true); datHS({ source: [...new Set([...HS.b.source, ...f])] }); demSource(); }
async function demSource() {
  const src = JSON.stringify(HS.b.source); HS.dem = null; if (!HS.b.source.length) return;
  const d = await goi("dem_source", { duong_dan: HS.b.source });
  if (d && JSON.stringify(HS.b.source) === src) { HS.dem = d; if (hienKb()) veKichBan(); }
}
function thaHS(files) { // thả vào đâu trong tab cũng được, Mebo nhìn đuôi file
  if (!suaKb()) return;
  const duoi = d => files.filter(f => f.toLowerCase().endsWith(d)), chu = files.filter(f => laKichBan(f, HS.tab === "kb")), srt = duoi(".srt"), cube = duoi(".cube"), src = files.filter(f => ![...chu, ...srt, ...cube].includes(f));
  if (src.length) { themSource(src); if (dangSoan() && HS.tab !== "source") bao("Đã thêm vào tab Source"); }
  if (srt.length) datHS({ phu_de: "file", file_phu_de: srt[0] });
  if (cube.length) datHS({ may_quay: "lut", lut: cube[0] });
  if (chu.length) napKichBan(chu);
}

// ---------- Phải: thẻ và phần chuẩn bị ----------
function chuO(k) {
  const b = HS.b, ten = (x, v) => CHON_CB[x].find(([m]) => m === v)?.[1] ?? v, ai = v => v === AI ? "AI chọn" : v;
  if (k === "source") { const v = (D?.canh || []).filter(c => c.loai !== "tieng").length, a = (D?.canh || []).length - v;
    return v + a ? [v && v + " video", a && a + " âm thanh"].filter(Boolean).join(", ") : HS.dem ? `${HS.dem.so_file} file` : b.source.length ? tenFile(b.source[0]) : ""; }
  if (k === "font") return b.font && /[\\/]/.test(b.font) ? tenFile(b.font) : ai(b.font);
  if (k === "may") return b.may_quay === "lut" && b.lut ? tenFile(b.lut) : ai(ten("may_quay", b.may_quay));
  if (k === "phude") return b.phu_de === "file" && b.file_phu_de ? tenFile(b.file_phu_de) : ai(ten("phu_de", b.phu_de));
  if (k === "lang") return ai(ten("khoang_lang", b.khoang_lang));
  if (k === "nhac") return b.nhac && ![AI, "khong"].includes(b.nhac) ? tenFile(String(b.nhac).split("\n")[0]) : ten("nhac", b.nhac);
  return [b.thuong_mai === undefined ? "" : b.thuong_mai ? "Kiếm tiền" : "Cá nhân", CHIP.phan_mem.find(([v]) => v === b.phan_mem)?.at(-1) || b.phan_mem, b.ty_le !== AI && b.ty_le].filter(Boolean).join(", ");
}
const loiSource = () => !dangSoan() || !HS.dem ? "" : HS.dem.khong_thay.length ? "Không thấy folder" : !HS.dem.so_file ? "Không có file nào" : HS.dem.anh === HS.dem.so_file ? "Chỉ có ảnh, cần thêm video" : !HS.dem.du_cho ? "Ổ dự án không đủ chỗ" : "";
const thieuCongCu = k => HS.bs && suaKb() && ((k === "phude" && HS.b.phu_de === "nghe" && !HS.bs.whisper.co) || (k === "lang" && ["vua", "gat"].includes(HS.b.khoang_lang) && !HS.bs.auto_editor.co));
const TU_DIEN = { the_loai: AI, noi_dang: AI, thoi_luong: AI, ty_le: AI, font: AI, may_quay: "khong_ro", phu_de: AI, khoang_lang: AI, nhac: AI, muc_duyet: 6 };
function veKbPhai() {
  const b = HS.b, s = suaKb(), soan = dangSoan(), e = $("#kb-phai"), cuon = $(".kb-cuon", e)?.scrollTop || 0, o = document.activeElement?.dataset?.o;
  const the = Object.keys(THE_PHIM).map(k => { const v = b[k], thieu = thieuKb([k]);
    return h("button", { type: "button", "data-o": k, class: thieu ? "can" : "", disabled: !s, title: NHAN[k], onclick: () => moO(k) }, !v || v === AI ? NHAN[k] : h("b", {}, v), v === AI ? h("small", {}, "AI chọn") : v && (b.ai_the || []).includes(k) && h("small", {}, "AI")); });
  const cb = Object.entries(O_CB).map(([k, [ten, ve, can]]) => { const loi = k === "source" ? loiSource() : thieuCongCu(k) ? "Chưa tải công cụ" : "", thieu = thieuKb(can);
    return h("button", { type: "button", "data-o": k, class: `kb-o${thieu || (loi && k === "source") ? " can" : ""}${k === "khac" ? " kb-rong" : ""}`, disabled: !s, onclick: () => moO(k) }, h("span", {}, hinh(ve), ten), h("b", { title: chuO(k) || null }, chuO(k) || "Chọn"), loi && h("small", { class: "loi" }, loi)); });
  const con = Object.keys(THE_PHIM).filter(k => thieuKb([k])).length + Object.values(O_CB).filter(x => thieuKb(x[2])).length + thieuKb(["ten"]), dien = Object.keys(TU_DIEN).filter(k => HS.thieu.includes(k));
  const san = !con && !HS.thieu.length && !loiSource();
  const thieuGi = [thieuKb(["ten"]) && "tên phim"].filter(Boolean);
  thay(e, h("div", { class: "kb-cuon" }, h("h2", {}, "Video này là"), h("div", { class: "kb-the" }, the), h("h2", {}, "Chuẩn bị"), coDeXuat() && nut("AI đề xuất phần chuẩn bị", moDeXuat, "kb-nut-dx"), h("div", { class: "kb-luoi-o" }, cb)),
    h("div", { class: "nut" }, soan ? [
      con > 0 && h("p", { class: "mo" }, thieuGi.length === con ? `Còn thiếu ${thieuGi.join(" và ")}` : `Còn ${con} mục` + (thieuGi.length ? `, có cả ${thieuGi.join(" và ")}` : " viền đỏ")),
      dongUoc(), dien.length > 0 && nut("Để AI chọn phần còn lại", () => datHS(Object.fromEntries(dien.map(k => [k, k === "ty_le" ? khung(b.noi_dang) || AI : TU_DIEN[k]])))),
      Object.assign(nut("Xác nhận", xacNhanKb, "lon" + (san ? " chinh" : "")), { disabled: !san })]
      : [h("p", { class: "mo" }, s ? "Phần bạn sửa được gửi cho AI ở lượt kế tiếp." : "Phim đã dựng nên ở đây chỉ để xem."), h("button", { type: "button", class: "chinh lon", onclick: () => { xem.buoc = null; khoa = {}; veDuAn(); } }, "Về việc hiện tại")]));
  $(".kb-cuon", e).scrollTop = cuon; if (o) $(`[data-o="${o}"]`, e)?.focus({ preventScroll: true });
}

// ---------- Hộp chọn ----------
const luoiChon = (ds, v, dong) => h("div", { class: "kb-luoi" }, ds.map(([ma, ten, phu]) => h("button", { type: "button", "aria-pressed": String(ma === v), onclick: () => dong(ma) }, h("b", {}, ten), phu && h("small", {}, phu))));
const chonMot = (tieu_de, k) => hop(tieu_de, dong => luoiChon(CHON_CB[k], HS.b[k], dong), ["Đóng", null]);
async function chonDuoi(duoi) { const f = await goi("chon_file", { nhieu: false }); if (!f?.length) return null; if (!f[0].toLowerCase().endsWith(duoi)) { bao(`Hãy chọn file ${duoi}`, true); return null; } return f[0]; }
async function moO(k) {
  if (THE_PHIM[k]) await chonThe(k); else await MO_O[k]();
  $(`[data-o="${k}"]`)?.focus();
}
async function chonThe(k) {
  const kieu = k === "the_loai", co = HS.b[k], hai = kieu && coHai(co);
  const v = await hop(NHAN[k], dong => { const l = luoiChon([...THE_PHIM[k].map(x => [x, x]), [AI, "AI chọn", "Theo source và kịch bản"], [KHAC, "Khác", "Tự ghi"]], kieu ? gocKieu(co) : co, dong);
    if (kieu) l.append(h("button", { type: "button", class: "kb-hai", "aria-pressed": String(hai), onclick: () => dong(HAI) }, h("b", {}, "Hài"), h("small", {}, hai ? "Đang bật, bấm để tắt" : "Bấm để thêm vào kiểu video ở trên")));
    return l; }, ["Đóng", null]);
  const y = v === KHAC ? await hoiCau(NHAN[k], "Ghi ngắn gọn", "Dùng") : v; if (!y) return;
  const x = y === HAI ? doiHai(co) : kieu ? doiKieu(co, y) : y;
  datHS({ [k]: x, ...(k === "noi_dang" && khung(x) && (!HS.b.ty_le || HS.b.ty_le === AI) ? { ty_le: khung(x) } : {}) });
}
const MO_O = {
  source() { sangTab("source"); },
  async font() {
    const ds = await goi("cac_font", { thuong_mai: !!HS.b.thuong_mai }); if (!ds) return;
    const goiY = (nhanhKb().kq?.font || []).map(t => ds.find(f => f.ten === t)).filter(Boolean);
    const the = (f, dong) => { const m = h("span", { class: "kb-mau" }, "Ngày về quê"); mauFont(f, m); return h("button", { type: "button", "aria-pressed": String(HS.b.font === f.ten), onclick: () => dong(f.ten) }, m, h("small", {}, f.ten)); };
    let v = goiY.length ? await hop("Font chữ", dong => h("div", { class: "kb-luoi" }, goiY.map(f => the(f, dong)), luoiChon([[AI, "AI chọn", "Theo cảm xúc của phim"]], HS.b.font, dong).firstChild), ["Đóng", null], ["Font của tôi", "file"], [`Xem cả ${ds.length} font`, "het"]) : "het";
    if (v === "het") v = await hop("Font chữ", dong => h("div", { class: "kb-luoi kb-kho-font" }, luoiChon([[AI, "AI chọn", "Theo cảm xúc của phim"]], HS.b.font, dong).firstChild, ds.map(f => the(f, dong))), ["Đóng", null], ["Font của tôi", "file"]);
    if (v === "file") { const f = await goi("chon_file", { nhieu: false }); if (!f?.length) return; if (!/\.(ttf|otf)$/i.test(f[0])) return bao("Hãy chọn file .ttf hoặc .otf", true); v = f[0]; }
    if (v) datHS({ font: v });
  },
  async may() {
    const v = await chonMot("Màu máy quay", "may_quay"); if (!v) return;
    if (v !== "lut") return datHS({ may_quay: v, lut: "" });
    const f = await chonDuoi(".cube"); if (f) datHS({ may_quay: "lut", lut: f });
  },
  async phude() {
    const v = await chonMot("Phụ đề lấy từ đâu?", "phu_de"); if (!v) return;
    if (v === "file") { const f = await chonDuoi(".srt"); if (f) datHS({ phu_de: v, file_phu_de: f }); return; }
    datHS({ phu_de: v }); if (v === "nghe") await moiTai("whisper");
  },
  async lang() { const v = await chonMot("Cắt khoảng lặng khi nói", "khoang_lang"); if (!v) return; datHS({ khoang_lang: v }); if (v !== "khong") await moiTai("auto_editor"); },
  async nhac() {
    const v = await chonMot("Nhạc", "nhac"); if (!v) return;
    if (v !== "co") return datHS({ nhac: v });
    const f = await goi("chon_file"); if (f?.length) datHS({ nhac: f.join("\n") });
  },
  async khac() {
    const truong = Object.fromEntries(CH.truong.flatMap(([, ds]) => ds.map(t => [t[0], t]))), chinh = Object.keys(CHIP), them = ["bat_buoc_co", "khong_duoc_co", "video_mau", "muc_dich", "chu", "voice", "logo", "han", "ghi_chu"];
    const tm = HS.b.thuong_mai;
    await hop("Yêu cầu khác", h("div", { class: "form kb-form" }, chinh.map(k => oNhap(truong[k])), h("details", { open: them.some(k => HS.b[k] && HS.b[k] !== AI) }, h("summary", {}, "Thêm yêu cầu"), h("div", {}, them.map(k => oNhap(truong[k]))))), ["Xong", null, "chinh"]);
    await luuHS();
    if (HS.b.thuong_mai && !tm && HS.b.font && HS.b.font !== AI && !/[\\/]/.test(HS.b.font)) { // font chỉ cho dùng cá nhân thì phải chọn lại
      const ds = await goi("cac_font", { thuong_mai: true });
      if (ds && !ds.some(f => f.ten === HS.b.font)) { bao(`Font ${HS.b.font} không cho dùng để kiếm tiền, hãy chọn font khác`); datHS({ font: "" }); }
    }
  },
};
function oNhap([k, nhanGoc, , deXuat]) {
  const id = "o-" + k, nhan = NHAN[k] || nhanGoc; let than, o;
  if (CHIP[k]) than = h("div", { class: "chip", role: "radiogroup", "aria-label": nhan }, CHIP[k].map(([v, chu]) => h("label", {}, h("input", { type: "radio", name: id, checked: HS.b[k] === v, onchange: () => datHS({ [k]: v }) }), chu ?? v)));
  else {
    o = h(DAI.has(k) ? "textarea" : "input", { id, type: DAI.has(k) ? null : "text", autocomplete: "off", placeholder: deXuat ? "Bỏ trống thì AI chọn" : null, oninput: () => datHS({ [k]: o.value }, true) });
    o.value = HS.b[k] === AI ? "" : HS.b[k] ?? "";
    than = FILE.has(k) ? h("div", { class: "co-nut" }, o, nut("Chọn", async () => { const f = await goi("chon_file", { nhieu: false }); if (f?.length) { o.value = f[0]; datHS({ [k]: f[0] }); } })) : o;
  }
  return h("div", { class: "o" }, h("div", { class: "nhan" }, o ? h("label", { for: id }, nhan) : nhan, GHI[k] && hoi(GHI[k], nhan)), than);
}
const nhinFont = new IntersectionObserver(ds => { for (const x of ds) if (x.isIntersecting) { nhinFont.unobserve(x.target); x.target.napFont?.(); } });
function mauFont(f, e) { // chỉ nạp font đang nhìn thấy
  e.napFont = async () => { const ten = "kb-" + f.ma; try { if (![...document.fonts].some(x => x.family.includes(ten))) document.fonts.add(await new FontFace(ten, `url("../font/${f.ma}")`).load()); e.style.fontFamily = `"${ten}"`; } catch { /* font hỏng thì vẫn hiện tên */ } };
  nhinFont.observe(e);
}

// ---------- Phần bổ sung: tải và gỡ ----------
let dangTai = null;
const TEN_BS = { whisper: "faster-whisper", auto_editor: "Auto Editor" }, coMb = mb => mb >= 1000 ? so(Math.round(mb / 100) / 10) + " GB" : mb + " MB";
async function taiBoSung() { const d = await goi("bo_sung"); if (d) { HS.bs = d; if (hienKb()) veKichBan(); veBoSung(); } return d; }
async function moiTai(ten) {
  const d = await taiBoSung(); if (!d || d[ten].co || dangTai) return;
  const w = ten === "whisper", mb = d[ten].mb;
  const v = await hop(`Tải ${TEN_BS[ten]}?`, h("div", { class: "luu-moc" }, h("p", {}, w ? "Nghe lời nói và chép thành chữ, chạy ngay trên máy này. Âm thanh không gửi đi đâu." : "Tìm chỗ lặng chính xác hơn. Không tải thì Mebo dùng FFmpeg, kém tinh hơn một chút."),
    h("p", { class: "mo" }, w ? "Từ PyPI và Hugging Face, miễn phí. Tải một lần, gỡ được trong Cài đặt." : "Từ GitHub, miễn phí. Gỡ được trong Cài đặt.")),
  ["Để sau", null], w && !d.nvidia && [`Bản nhẹ ${coMb(mb.nhe)}, dễ sai hơn`, "nhe", d.yeu ? "chinh" : ""], [`${w && d.yeu && !d.nvidia ? "Bản thường, chậm trên máy này," : "Tải"} ${coMb(w ? mb[d.nvidia ? "nvidia" : "cpu"] : mb.chuan)}`, w ? (d.nvidia ? "nvidia" : "cpu") : "chuan", w && d.yeu && !d.nvidia ? "" : "chinh"]);
  if (v) await goi("tai_bo_sung", { ten, kieu: v });
}
async function doiTai(moi) { // gọi mỗi khi máy báo tin; vừa tải xong thì nói kết quả
  const cu = dangTai; dangTai = moi; if (!cu === !moi) return;
  const d = await taiBoSung(); if (moi || !d) return;
  const x = d[cu.ten]; if (x.co) bao(`Đã cài ${TEN_BS[cu.ten]}`); else if (x.loi) bao(x.loi, true);
}
function veBoSung() {
  const e = $("#bo-sung"), d = HS.bs; if (!e || !d) return;
  thay(e, Object.keys(TEN_BS).map(k => h("div", { class: "bs-hang" }, h("div", {}, h("b", {}, TEN_BS[k]), h("small", { class: "mo" }, dangTai?.ten === k ? "Đang tải" : d[k].co ? (d[k].go_duoc ? "Đã cài trong Mebo" : "Dùng bản có sẵn trên máy") : k === "whisper" ? "Chép lời thành chữ" : "Tìm khoảng lặng")),
    d[k].go_duoc ? nut("Gỡ", async () => { if (await hop(`Gỡ ${TEN_BS[k]}?`, h("p", {}, "Phần này bị xóa khỏi máy. Cần lại thì tải lại."), ["Hủy", null], ["Gỡ", true, "chinh"]) && await goi("go_bo_sung", { ten: k }) !== undefined) taiBoSung(); })
      : !d[k].co && Object.assign(nut("Tải", () => moiTai(k)), { disabled: !!dangTai }))));
}
