"use strict";
// Màn làm việc: công cụ bên trái, thứ cần xem ở giữa, quyết định bên phải. Bàn dựng chỉ xếp lại các khối này.

const nutLon = (ve, chu, viec, phim = "") => Object.assign(nut([hinh(ve), h("span", {}, chu)], viec, "cc"), { title: phim ? `${chu} (phím ${phim})` : chu, ariaLabel: chu });
const daiNay = () => D?.dai.plan[D.dai.ban[video]]; // các đoạn của đúng bản đang xem, không biết chắc thì không có
const laPhim = g => "G3G4".includes(g) && D.video.length > 0;

// ---------- Dựng phim: một màn, bốn tab ----------
const TAB_DUNG = { phim: "Xem phim", tl: "Timeline", nhac: "Nhạc", mau: "Màu" };
const tabDung = () => dangChonNhac() ? "nhac" : xem.tab || (D.giai_doan === "G4" ? "mau" : "phim"); // AI vừa làm màu xong thì mở luôn tab Màu
const dangTl = () => xem.trang === "du_an" && !!D && laPhim(buocXem()) && tabDung() === "tl" && (!!xem.buoc || ["cho_duyet", "xong"].includes(D.trang_thai));
function veDungPhim_(tab) { xem.buoc = "G3G4".includes(D.giai_doan) ? null : "G3"; xem.tab = tab; veDuAn(); }
function khungDung(than) { thay($("#chinh"), h("div", { class: "dung" }, h("div", { class: "dung-dau" }, h("div", { id: "dung-tab", class: "bp-tab", role: "group", "aria-label": "Phần của Dựng phim" }), h("div", { id: "dung-phai" })), than)); }
function veTabs() {
  const e = $("#dung-tab"); if (!e) return; const t = tabDung(), cho = dangChonNhac();
  neuDoi("tabs", [t, cho, !!daiNay(), D.chua_mau.length], () => thay(e, Object.entries(TAB_DUNG).map(([k, chu]) => h("button", { type: "button", "aria-pressed": String(k === t), disabled: cho ? k !== "nhac" : k === "tl" && !daiNay(), title: cho && k !== "nhac" ? "Chọn nhạc xong rồi AI mới dựng" : k === "tl" && !daiNay() ? "Bản này không có kế hoạch dựng đi kèm" : null, onclick: () => { ngungBai(); veDungPhim_(k); } }, chu, k === "mau" && D.chua_mau.length > 0 && h("i", { class: "cham" })))));
}
function chonBanDung(g) {
  const ds = cacBan(); if (banXem[g]?.moi !== ds[0] || !ds.includes(banXem[g].chon)) banXem[g] = { moi: ds[0], chon: ds[0] }; // có bản mới thì chuyển sang
  video = banXem[g].chon; return ds;
}
function veDungPhim(g) {
  chonBanDung(g); const t = tabDung();
  if (t === "nhac") return veTabNhac();
  if (t !== "tl" || !daiNay()) { if (t === "tl") xem.tab = "phim"; return veMan(g); }
  neuDoi("man", ["tl", D.ten], () => { const m = khoa.man; khoa = { man: m }; const o = h("div", { id: "cho-tl" }); khungDung(o); new ResizeObserver(() => requestAnimationFrame(datTl)).observe(o); });
  if (!TD) moDung();
}
function datTl() { const o = $("#cho-tl"), d = $("#tu-chinh"); if (!o || !d.open) return; const r = o.getBoundingClientRect(); for (const [k, v] of [["left", r.left], ["top", r.top], ["width", r.width], ["height", r.height]]) d.style[k] = v + "px"; }
async function taoTuNhap() { // phần đang chỉnh chưa thành phim thì tạo, không cần mở Timeline
  const ten = D.ten, m = await goi("mo_dung", { ten, video: D.nhap }); if (!m?.ban) return false;
  const v = await goi("xong_dung", { ten, ban: { ...m.ban, tep: {} } }); if (v === undefined) return false;
  await taiDuAn(); if (D?.ten === ten) bao(`Đã tạo ${tenFile(v)}`); return true;
}

function veMan(g) {
  const mau = laMau(g), phim = laPhim(g) && !mau, bc = phim ? (CH.cd.bo_cuc === "ban_dung" ? "phim ban-dung" : "phim rap-phim") : "";
  neuDoi("man", ["man", g, bc, mau], () => { const m = khoa.man; khoa = { man: m };
    (phim || mau ? khungDung : x => thay($("#chinh"), x))(h("div", { class: `man ${bc}` + (mau && xem.mauTo ? " mau-to" : "") }, h("div", { id: "cong-cu" }), h("div", { id: "giua-man" }), h("div", { id: "quyet" }), phim && h("div", { id: "duoi" }))); });
  if (phim || mau) {
    const ds = chonBanDung(g);
    if (mau) { neuDoi("giua", ["mau", video, D.video], () => thay($("#giua-man"), chonBanXem(ds), khungMau())); neuDoi("moc", [D.ghi_chu, video], () => MAU.khoa && MAU.ghi === null && veMauLon()); }
    else { neuDoi("giua", ["video", video, D.video, daiNay()], veVideo); neuDoi("moc", [D.ghi_chu, video], veMoc); }
  } else if (g === "G1" && D.canh.length) neuDoi("giua", ["kho", D.ten], () => thay($("#giua-man"), khungKho()));
  else neuDoi("giua", ["doc", g, D.giai_doan, D.ket_qua], veDoc);
  neuDoi("cong-cu", [mau, D.trang_thai, D.dang_hoi, g, D.timeline, D.canh.map(c => c.chon), KHO.tab, KHO.loc, D.da_di_chuyen, D.nhac.buoc, !!daiNay(), !!dangChep, D.video.length, chuaDoc(), D.phu_de], () => veCongCu(g));
  neuDoi("quyet", [g === "G1" && [tomKho(), loiDoi(), D.canh_kb], D.bo_ma_dung, D.trang_thai, D.dang_hoi, g, D.ket_qua, D.ghi_chu, D.di_chuyen_du, D.bang, D.thong_bao, go.chon, canSoat(), D.lech_canh, D.mat_chinh, D.soat, D.chua_mau], () => veQuyet(g));
}

// ---------- Trái: công cụ ----------
const TEN_PM = () => /davinci/i.test(D.brief.phan_mem || "") ? "DaVinci" : /premiere/i.test(D.brief.phan_mem || "") ? "Premiere" : "";
function veCongCu(g) {
  const phim = laPhim(g), mau = laMau(g), ten = D.ten;
  const cl = nutLon(VE.ai, CH.ai, moChat); if (chuaDoc()) cl.append(h("i", { class: "cham", title: "Có lời mới" }));
  thay($("#cong-cu"),
    g === "G1" && D.canh.length > 0 && nutLoc("cc"),
    phim && !mau && Object.assign(nutLon(VE.ghi, "Ghi chú", () => $("#giua-man video")?.ghi(), "M"), { id: "cc-ghi" }),
    "G3G4".includes(g) && D.phu_de && D.trang_thai === "cho_duyet" && !xem.buoc && nutLon(O_CB.phude[1], "Phụ đề", moPhuDe),
    g === "G3" && phim && !mau && daiNay() && nutLon(VE.mic, "Lọc giọng", moLocGiong), cl,
    phim && !daiNay() && D.timeline.length > 0 && nutLon(VE.mo, TEN_PM() ? `Mở trong ${TEN_PM()}` : "Mở timeline", () => D.timeline.length === 1 ? goi("hien_file", { ten, duong_dan: D.timeline[0] }) : hop("Timeline", cacFile(D.timeline), ["Đóng", null])),
    g === "G1" && D.da_di_chuyen && D.trang_thai !== "dang_chay" && nutLon(VE.ve, "Đưa source về chỗ cũ", duaVe));
}

// ---------- Phải: quyết định ----------
const traLoi = () => Object.fromEntries(Object.entries(go.chon).filter(([, v]) => v?.trim()));
const xongGui = r => { if (r !== undefined) go = {}; return r; }; // gửi được rồi thì bỏ nháp cũ
const guiTraLoi = async duyet => xongGui(await goi("tra_loi", { ten: D.ten, tra_loi: traLoi(), them: go.them, duyet }));
const guiGhiChu = async () => xongGui(await goi("gui_ghi_chu", { ten: D.ten, tra_loi: D.trang_thai === "xong" ? {} : traLoi(), them: go.them }));
const canDi = () => D.giai_doan === "G1" && !D.di_chuyen_du, hetClip = () => D.giai_doan === "G1" && loaiKho("v").length > 0 && loaiKho("v").every(c => c.chon === false),
  bangHong = () => hetClip() || (canDi() && (!D.bang || !!D.bang.loi || D.bang.ngoai.length > 0));
async function duyet(kem) { // còn lời nhắn chưa gửi thì mở ra cho thấy, không lặng lẽ gửi kèm
  if (go.them.trim() && kem !== true) return moSua();
  if ("G3G4".includes(D.giai_doan) && D.nhap) {
    const v = await hop("Phần bạn chỉnh chưa có trong phim", h("p", {}, "Tạo phim từ phần đang chỉnh rồi duyệt, hay duyệt bản đang có?"), ["Hủy", null], ["Duyệt bản đang có", "cu"], ["Tạo phim rồi duyệt", "tao", "chinh"]);
    if (!v || v === "tao" && !await taoTuNhap()) return;
  }
  if (canDi()) {
    const chua = !D.brief.da_sao_luu, canh_ = h("p", { class: "loi", hidden: go.sao_luu }, "Nên chép source sang ổ khác trước.");
    if (!await hop(`Di chuyển ${D.bang.dong.length} file vào dự án?`, h("div", { class: "luu-moc" }, bangTen(),
      h("label", { class: "lc" }, h("input", { type: "checkbox", checked: go.sao_luu, onchange: e => { go.sao_luu = e.target.checked; canh_.hidden = go.sao_luu; } }), h("span", {}, "Tôi đã sao lưu source")), canh_), ["Hủy", null], ["Di chuyển", true, "chinh"])) return;
    bao("Đang di chuyển source...");
    const n = await goi("duyet_source", { ten: D.ten, xac_nhan: chua });
    if (n === undefined) return;
    bao(`Đã di chuyển ${n} file vào dự án`);
  }
  await guiTraLoi(true);
}
function bangTen() { // tên cũ và tên mới, để thấy trước khi đổi thật
  const ds = xepKho(D.canh.filter(c => c.ma_day), "canh", false, D.canh_kb.map(c => c.ma)); if (!ds.length) return h("p", {}, "Tên file giữ nguyên. Bạn đưa về chỗ cũ được sau này.");
  return [h("p", {}, `${ds.length} video đổi tên theo mã cảnh. Đưa về chỗ cũ thì tên cũ trở lại.`), h("div", { class: "bang-ten" }, ds.map(c => h("p", {}, h("span", { class: "mo" }, c.file), h("b", {}, c.ma_day + c.file.slice(c.file.lastIndexOf("."))))))];
}
const tinThieu = () => { const t = canhThieu(); return t.length > 0 && h("p", { class: "mo" }, `Còn ${t.length} cảnh chưa có clip`, hoi(t.map(c => `${c.ma} ${c.ten}`.trim()).join(", "), "Cảnh nào")); };
const tinKho = g => g === "G1" && D.canh.length > 0 && [h("h1", {}, tomKho()), h("p", { class: "mo" }, loiDoi()), tinThieu()];
function veQuyet(g) {
  const k = D.ket_qua, xong = D.trang_thai === "xong", ds = chuaGui(), chan = D.dang_hoi, b = D.bang, e = $("#quyet"), phimCa = "G3G4G5".includes(D.giai_doan) && "G3G4".includes(g);
  if (xem.buoc && !(["cho_duyet", "xong"].includes(D.trang_thai) && phimCa))
    return thay(e, h("div", { class: "tin-q" }, tinKho(g), h("p", { class: "mo" }, g === "G1" && D.doi_kho && D.canh.length ? "Thay đổi được gửi cho AI ở lần duyệt tới." : "Bạn đang xem lại bước đã xong.")), h("div", { class: "nut" }, h("button", { type: "button", class: "chinh lon", onclick: () => { xem.buoc = null; khoa = {}; veDuAn(); } }, "Về việc hiện tại")));
  const cau = xong ? [] : k.cau_hoi, con = conHoi(cau, go.chon), q = nutChinh({ trang_thai: D.trang_thai, soHoi: con.length, soGhi: ds.length });
  if (canSoat()) { if (q.do === "duyet") q.do = "soat"; else if (q.xam === "duyet_khong_sua") q.xam = "soat"; }
  const LAM = {
    soat: ["Soát phụ đề", moPhuDe],
    hoi: ["Trả lời câu hỏi", moCauHoi], duyet: [DUYET[D.giai_doan], duyet], duyet_khong_sua: ["Duyệt, không sửa", duyet], gui_ghi: [`Sửa theo ${ds.length} ghi chú`, guiGhiChu],
    can_sua: ["Cần sửa", moSua], sang_xuat: ["Sang Xuất file", () => { xem.buoc = "G5"; veDuAn(); }] };
  const lam = (viec, lop) => { const [chu, f] = LAM[viec], khoa_ = (chan && !["hoi", "sang_xuat"].includes(viec)) || (viec.startsWith("duyet") && bangHong());
    return Object.assign(nut([h("span", {}, chu), viec === "hoi" && h("b", { class: "dem" }, String(con.length))], f, lop + " lon"), { disabled: khoa_ }); };
  thay(e, h("div", { class: "tin-q" }, xong && h("h1", {}, "Phim đã dựng xong"), tinKho(g) || (!laPhim(g) && !xong && h("h1", {}, XEM[D.giai_doan])),
      phimCa && D.soat && h("p", { class: "soat" }, h("span", {}, tomSoat(D.soat)), D.soat.loi.length > 0 && h("button", { type: "button", onclick: moSoat }, "Xem")),
      phimCa && D.bo_ma_dung.length > 0 && h("p", { class: "loi" }, `Bản này còn ${D.bo_ma_dung.length} clip bạn đã bỏ`, hoi(D.bo_ma_dung.join(", ") + ". Bấm Cần sửa để AI thay clip khác.", "Clip nào")),
      phimCa && D.chua_mau.length > 0 && h("div", { class: "chua-mau" }, h("p", {}, `${D.chua_mau.length} clip chưa chỉnh màu`, hoi(D.chua_mau.join(", ") + ". Bạn thêm các clip này sau khi AI làm màu.", "Clip nào")), Object.assign(nut("Nhờ AI chỉnh màu", () => goi("gui_ghi_chu", { ten: D.ten, them: `Chỉnh màu các clip này cho khớp phim, mọi thứ khác giữ nguyên: ${D.chua_mau.join(", ")}` })), { disabled: chan })),
      phimCa && D.mat_chinh.length > 0 && h("p", { class: "loi" }, `Bản này đổi ${D.mat_chinh.length} đoạn bạn đã tự chỉnh`, hoi(D.mat_chinh.join(", ") + ". Bấm Cần sửa để AI giữ lại như bạn đã chỉnh.", "Đoạn nào")),
      phimCa && D.lech_canh.length > 0 && h("p", { class: "loi" }, "Bản này lệch danh sách cảnh", hoi(D.lech_canh.join(". ") + ". Bấm Cần sửa nếu bạn muốn AI dựng lại cho đúng.", "Lệch chỗ nào")),
      D.thong_bao && h("p", { class: "loi" }, D.thong_bao), D.trang_thai === "cho_duyet" && dongUoc(), chan && h("p", { class: "mo" }, `${CH.ai} đang trả lời bạn...`),
      !xong && hetClip() && h("p", { class: "loi" }, "Chọn ít nhất một video để dựng"),
      canDi() && b?.loi && h("p", { class: "loi" }, b.loi),
      canDi() && b?.ngoai?.length > 0 && h("p", { class: "loi" }, "Có file ngoài source đã khai", hoi(b.ngoai.map(tenFile).join(", ") + ". Hãy bấm Cần sửa và nhờ AI sửa.", "File nào")),
      canDi() && b?.bo_sot?.length > 0 && h("p", { class: "mo" }, `${b.bo_sot.length} file sẽ ở lại chỗ cũ`, hoi("AI không đưa các file này vào bảng: " + b.bo_sot.slice(0, 12).map(tenFile).join(", ") + (b.bo_sot.length > 12 ? "..." : ""), "File ở lại")),
      !xong && k.thieu_file.length > 0 && h("p", { class: "mo" }, `AI nhắc tới ${k.thieu_file.length} file không có thật`, hoi(k.thieu_file.join(", "), "File nào"))),
    h("div", { class: "nut" }, cau.length > 0 && !con.length && h("button", { type: "button", onclick: moCauHoi }, "Đổi câu trả lời"), lam(q.do, "chinh"), lam(q.xam, ""),
      ds.length > 0 && !xong && !con.length && h("button", { type: "button", onclick: moSua }, "Xem ghi chú")));
}
function dongUoc() { // bước sau tốn bao nhiêu, theo các lần chạy trước trên máy này
  const u = chuUoc(D?.uoc, hanMuc); return u && h("p", { class: "mo uoc" }, u.chu, hoi(u.trong ? "Mebo ghi lại sau mỗi lần chạy. Làm xong một phim cỡ này thì lần sau có số." : u.san ? "Ước chừng theo phim thử 11 clip của Mebo. Làm vài phim thì số này theo đúng máy bạn." : "Theo các lần chạy trước trên máy này, với số clip gần giống.", "Tốn bao nhiêu"));
}
// Những chỗ AI khác thấy khi soát; bấm vào thì phim nhảy tới đúng giây
const TT_SOAT = { da_sua: "Đã sửa", giu: "Giữ nguyên", chua_sua: "Chưa sửa", nen_xem: "Nên xem" };
const moSoat = () => hop("AI đã soát phim", dong => h("div", { class: "luu-moc" }, D.soat.chua && h("p", { class: "loi" }, D.soat.chua[0].toUpperCase() + D.soat.chua.slice(1)),
  h("ul", { class: "gc ds-soat" }, D.soat.loi.map(x => h("li", {}, h("span", { class: "mo" }, phut(x.giay)),
    h("button", { type: "button", class: "toi", title: x.vi_sao || null, onclick: () => { dong(null); toiGiay({ giay: x.giay }); } }, x.thay, x.ly_do && h("small", { class: "mo" }, `AI dựng: ${x.ly_do}`)), h("span", { class: "tt " + x.tt }, TT_SOAT[x.tt]))))), ["Đóng", null]);
// Tấm lớn để nói cần sửa gì: các ghi chú trên phim và một lời nhắn chung
async function moSua() {
  const xong = D.trang_thai === "xong", ten = D.ten, ul = h("ul", { class: "gc" }), nhan = h("textarea", { "aria-label": "Lời nhắn", placeholder: "Bạn muốn sửa gì?", autofocus: true, oninput: e => (go.them = e.target.value) });
  nhan.value = go.them;
  const v = await hop("Cần sửa gì?", dong => {
    const ve = () => thay(ul, chuaGui().map((x, i) => h("li", {}, h("span", { class: "sohieu" }, String(i + 1)), h("button", { type: "button", class: "toi", title: x.den ? `Đoạn ${tcMs(x.giay)} đến ${tcMs(x.den)}` : `Tới ${tcMs(x.giay)}`, onclick: () => { dong(null); toiGiay(x); } }, x.loi),
      h("button", { type: "button", class: "bo", "aria-label": `Xóa ghi chú ${i + 1}`, title: "Xóa", onclick: async () => { if (await goi("xoa_ghi_chu", { ten, id: x.id }) !== undefined) { D.ghi_chu = D.ghi_chu.filter(y => y.id !== x.id); ve(); } } }, "×"))));
    ve();
    return h("div", { class: "luu-moc" }, ul, D.video.length > 0 && !chuaGui().length && h("p", { class: "mo" }, "Muốn chỉ đúng chỗ thì dừng phim rồi bấm Ghi chú. Muốn chỉ cả đoạn thì đánh dấu Đầu đoạn và Cuối đoạn."), nhan);
  }, ["Đóng", null], !xong && !conHoi(D.ket_qua.cau_hoi, go.chon).length && !bangHong() && ["Duyệt kèm lời nhắn", "duyet"], ["Gửi yêu cầu sửa", "gui", "chinh"]);
  if (v === "duyet") return duyet(true);
  if (v === "gui") return chuaGui().length || xong ? guiGhiChu() : guiTraLoi(false);
  veDuAn();
}

// ---------- Giữa: phim ----------
let ghiDo = null; // ghi chú đang gõ, chưa lưu
function veVideo() {
  const v = h("video", { preload: "metadata", src: media(D.ten, video) }), nutVe = (id, viec, nhan) => h("button", { type: "button", id, "aria-label": nhan, title: nhan, onclick: viec });
  const phat = nutVe("nut-phat", () => v.onclick(), "Phát (phím cách)"), loa = nutVe("nut-loa", () => { am.tat = !am.tat; datAm(); }, "Tắt tiếng"), to = nutVe("nut-to", () => document.fullscreenElement ? document.exitFullscreen() : khung.requestFullscreen(), "Toàn màn hình (phím F)");
  const muc = h("input", { type: "range", min: "0", max: "1", step: "0.05", "aria-label": "Âm lượng", oninput: () => { am = { muc: +muc.value, tat: +muc.value === 0 }; datAm(); } });
  const gio = h("span", { class: "gio" }), day = h("b"), tua = h("div", { class: "tua", role: "slider", tabindex: "0", "aria-label": "Tua video", "aria-valuemin": "0" }, h("i", {}, day));
  const hang = h("div", { class: "dk-hang so" }), dk = h("div", { class: "dk" }, tua, hang), mo = h("button", { type: "button", class: "mo-dau", "aria-label": "Phát", onclick: () => v.onclick() }, hinh(VE.phat, "dac"));
  const khung = h("div", { class: "khung" }, v, mo, dk), san = h("div", { class: "san" }, khung), ban = cacBan(buocXem());
  const dai = h("div", { class: "dai", id: "dai", "aria-hidden": "true" }), kim = h("div", { class: "kim" }), moc = h("div", { id: "moc" }), choLop = h("div", { class: "cho-lop" }), banDung = CH.cd.bo_cuc === "ban_dung";
  const thanh = thanhDoan(v), thuoc = h("div", { class: "thuoc", "aria-hidden": "true" }), vung = h("div", { class: "vung", hidden: true });
  let khuc = [], nay = -1, henAn;

  const datAm = () => { v.volume = am.muc; v.muted = am.tat; muc.value = am.tat ? 0 : am.muc; muc.style.setProperty("--p", muc.value * 100 + "%"); thay(loa, hinh(am.tat ? VE.tat : VE.loa)); loa.title = am.tat ? "Bật tiếng" : "Tắt tiếng"; loa.ariaLabel = loa.title; };
  const veDk = () => { khung.classList.remove("ghi"); thay(hang, phat, h("div", { class: "am" }, loa, muc), gio, to); };
  v.ghi = cu => { // cu: ghi chú đang gõ dở
    v.pause(); const dd = cu ? null : doanDu(), giay = cu?.giay ?? dd?.vao ?? v.currentTime, den = cu ? cu.den : dd?.ra, o = h("input", { type: "text", "aria-label": "Nội dung ghi chú", placeholder: `${den ? `Từ ${phut(giay)} đến ${phut(den)}` : `Tại ${phut(giay)}`}, bạn muốn sửa gì?`, oninput: () => (ghiDo = { ten: D.ten, video, giay, den, chu: o.value }) }), xongGhi = () => { ghiDo = null; veDk(); };
    o.value = cu?.chu ?? "";
    khung.classList.add("ghi"); khung.classList.remove("an");
    thay(hang, h("form", { onsubmit: async e => { e.preventDefault(); if (await goi("them_ghi_chu", { ten: D.ten, video, giay, den: den ?? null, loi: o.value }) !== undefined) { if (den) { Object.assign(doanNay(), { vao: null, ra: null }); capDoan(v); } xongGhi(); } } }, o,
      h("button", { class: "chinh" }, "Lưu"), h("button", { type: "button", onclick: xongGhi }, "Bỏ")));
    o.onkeydown = e => { if (e.key === "Escape") { e.stopPropagation(); xongGhi(); } }; o.focus();
  };
  // Đang phát mà chuột đứng yên thì thanh điều khiển tự ẩn
  const hien = () => { khung.classList.remove("an"); clearTimeout(henAn); if (!v.paused) henAn = setTimeout(() => khung.classList.add("an"), 2500); };
  khung.onpointermove = khung.onfocusin = hien; khung.onpointerleave = () => { if (!v.paused) khung.classList.add("an"); };
  khung.onfullscreenchange = () => { const co = !!document.fullscreenElement; goi("toan_man_hinh", { bat: co }); thay(to, hinh(co ? VE.nho : VE.to)); to.title = to.ariaLabel = co ? "Thoát toàn màn hình (phím F)" : "Toàn màn hình (phím F)"; xep(); };

  const nhip = v.nhip = () => {
    const n = v.duration || 0, t = v.currentTime, p = n ? t / n * 100 + "%" : "0%";
    gio.textContent = `${phut(t)} / ${phut(n)}`; day.style.width = kim.style.left = p; tua.setAttribute("aria-valuenow", String(Math.round(t))); tua.setAttribute("aria-valuetext", phut(t));
    const i = khuc.length ? doanTai(daiNay().lop.V1, t) : -1;
    if (i !== nay) { khuc[nay]?.classList.remove("nay"); khuc[nay = i]?.classList.add("nay"); }
    nhipLayer(v); thanh.nhip();
    if (!v.paused && v.isConnected) requestAnimationFrame(nhip);
  };
  v.onclick = () => v.paused ? v.play().catch(() => {}) : v.pause();
  v.ondblclick = () => to.click();
  const veNut = () => { thay(phat, hinh(v.paused ? VE.phat : VE.dung, v.paused ? "dac" : "dam")); phat.title = phat.ariaLabel = v.paused ? "Phát (phím cách)" : "Dừng (phím cách)"; hien(); nhipLayer(v); };
  v.onplay = () => { mo.hidden = true; veNut(); nhip(); }; v.onpause = veNut; v.onseeked = nhip;
  v.onerror = () => bao("Không phát được video này. Bấm Mở folder để xem bằng trình phát khác.", true);

  const xep = () => { // khung ôm sát video
    const W = san.clientWidth, H = san.clientHeight, r = v.videoWidth ? v.videoWidth / v.videoHeight : 16 / 9, w = Math.min(W, H * r);
    if (w > 0) { khung.style.width = Math.floor(w) + "px"; khung.style.height = Math.floor(w / r) + "px"; }
  };
  new ResizeObserver(xep).observe(san);
  v.onloadedmetadata = () => {
    tua.setAttribute("aria-valuemax", String(Math.round(v.duration))); xep();
    if (khopBan(v) && !banDung) {
      const n = v.duration, ds = daiNay().lop.V1;
      khuc = ds.map(c => { const e = nen(h("div", { class: "khuc", title: c.ten }), D.ten, c.anh); e.style.left = c.dau / n * 100 + "%"; e.style.width = c.dai / n * 100 + "%"; return e; });
      dai.prepend(...khuc); const thieu = ds.map((c, i) => [c, khuc[i]]).filter(([c]) => !c.anh);
      chupKhung(v.src, thieu.map(([c]) => c.dau + c.dai / 2), (i, a) => traiHinh(thieu[i][1], a), () => dai.isConnected);
    }
    if (banDung) veLayer(choLop, v);
    veMoc(); capDoan(v); nhip(); if (!banDung) new ResizeObserver(() => veThuoc(thuoc, v, thuoc.clientWidth)).observe(thuoc);
    if (ghiDo?.ten === D.ten && ghiDo.video === video) { v.currentTime = ghiDo.giay; v.ghi(ghiDo); } // vào Cài đặt rồi quay lại thì chữ đang gõ còn nguyên
  };
  const phan = o => e => { const r = o.getBoundingClientRect(); return (e.clientX - r.left) / r.width; };
  keoTua(dai, v, phan(dai)); keoTua(tua, v, phan(tua)); dai.append(vung, kim, moc); thay(to, hinh(VE.to)); veDk(); datAm(); veNut(); khoa.moc = null;
  thay($("#giua-man"), chonBanXem(ban), san); doKhung(v);
  thay($("#duoi"), thanh, banDung ? choLop : [dai, thuoc]);
}
const chonBanXem = ban => ban.length > 1 && h("select", { class: "ban", "aria-label": "Chọn bản để xem", onchange: e => chonBan(e.target.value) },
  ban.map((p, i) => h("option", { value: p, selected: p === video }, (p.startsWith("Export/Final/") ? "Bản cuối: " : "Bản dựng: ") + tenFile(p) + (i ? "" : " (mới nhất)"))));
function toiGiay(g) { if (!laPhim(buocXem()) || tabDung() !== "phim") veDungPhim_("phim"); if (g.video !== video && D.video.includes(g.video)) chonBan(g.video); const v = $("#giua-man video"); if (!v) return;
  const dat = () => (v.currentTime = g.giay); v.readyState ? dat() : v.addEventListener("loadedmetadata", dat, { once: true }); }
function veMoc() { // số ghi chú trên dải cảnh và trên hàng đầu của các layer
  const v = $("#giua-man video"); if (!v?.duration) return;
  for (const m of document.querySelectorAll("#moc, .l-ghi .l-day")) thay(m, chuaGui().map((g, i) => { if (g.video !== video) return null;
    const e = h("button", { type: "button", class: "sohieu", title: g.loi, "aria-label": `Ghi chú ${i + 1}: ${g.loi}`, onclick: () => toiGiay(g) }, String(i + 1)); e.style.left = g.giay / v.duration * 100 + "%"; if (!g.den) return e;
    const k = h("i", { class: "khoang" }); k.style.left = e.style.left; k.style.width = (g.den - g.giay) / v.duration * 100 + "%"; return [k, e]; }));
}
document.addEventListener("keydown", e => {
  if (TD || $(".xuat-phim")) { if (!TD && e.key === " " && !e.target.closest?.("button, input, select, textarea") && !$("dialog[open]")) { e.preventDefault(); $("#xp-xem video")?.onclick(); } return; }
  if (e.key.toLowerCase() === "m" && $("#mau") && !$("dialog[open]") && !e.ctrlKey && !e.altKey && !e.metaKey && !e.target.closest?.("input, textarea, select")) { e.preventDefault(); return ghiMau(); }
  const v = $("video"); if (!v || e.ctrlKey || e.altKey || e.metaKey || $("dialog[open]") || e.target.closest?.("input:not([type=range]), textarea, select") || (e.target.type === "range" && e.key.startsWith("Arrow"))) return;
  if (e.key === " " && e.target.closest?.("button, summary")) return;
  const p = e.key.length === 1 ? e.key.toLowerCase() : e.key, nhay = { ArrowLeft: -1, ArrowRight: 1, j: -5, l: 5 }[p]; // Caps Lock vẫn dùng được phím tắt
  if (e.repeat && !nhay) return; // giữ phím thì chỉ tua là lặp
  if (p === " " || p === "k") v.onclick(); else if (nhay && v.duration) v.currentTime = Math.min(v.duration, Math.max(0, v.currentTime + nhay));
  else if (p === "v") daiNay() && veDungPhim_("tl"); else if (p === "m") $("#cc-ghi")?.click(); else if ("io,.".includes(p) && $(".thanh-doan")) p === "i" || p === "o" ? danhDau(v, p === "i" ? "vao" : "ra") : buocKhung(v, p === "," ? -1 : 1); else if (p === "f" && !lop) $("#nut-to")?.click(); else return;
  e.preventDefault();
});
