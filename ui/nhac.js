"use strict";
// Hai màn hình chốt nhạc trong mục Dựng phim: chọn nhạc, rồi nghe 3 phương án.
let boNhac = {}, ganNhac = {}, ngheThu = null; // theo từng dự án: file bị bỏ chọn, phần đã tick cho mỗi bài; phương án đang nghe
const loaNhac = new Audio(); let baiNghe = null; loaNhac.onended = () => veBaiNghe(null);

const dangChonNhac = () => !xem.buoc && D.trang_thai === "cho_duyet" && ["goi_y", "nghe"].includes(D.nhac.buoc);
const svg = (the, tt, ...con) => { const e = document.createElementNS("http://www.w3.org/2000/svg", the); for (const k in tt) e.setAttribute(k, tt[k]); e.append(...con); return e; };

// Các điểm [x, y] từ 0 đến 1 thành đường cong mềm trong khung 1000 x 100, y càng lớn càng cao.
function duongCong(ds) {
  const p = ds.map(([x, y]) => [x * 1000, 94 - Math.min(1, Math.max(0, y)) * 86]);
  return p.map(([x, y], i) => { if (!i) return `M${x.toFixed(1)} ${y.toFixed(1)}`; const [a, b] = p[i - 1], m = (a + x) / 2; return `C${m.toFixed(1)} ${b.toFixed(1)} ${m.toFixed(1)} ${y.toFixed(1)} ${x.toFixed(1)} ${y.toFixed(1)}`; }).join("");
}
function diemCam(c) {
  const g = c.doan.map(d => [(d.tu + d.den) / 2 / c.dai, d.lang ? .04 : (d.muc - .5) / 5]);
  return [[0, g[0][1]], ...g, [1, g.at(-1)[1]]];
}
function diemNhac(ds) { // độ to từng giây; 30 dB dưới chỗ to nhất coi như im
  const to = Math.max(...ds), k = Math.max(1, Math.ceil(ds.length / 160)), ra = [];
  for (let i = 0; i < ds.length; i += k) { const x = ds.slice(i, i + k); ra.push([(i + (x.length - 1) / 2) / Math.max(1, ds.length - 1), (x.reduce((a, b) => a + b) / x.length - to + 30) / 30]); }
  return ra;
}
function veDuong(c, nhac) {
  const s = svg("svg", { viewBox: "0 0 1000 100", preserveAspectRatio: "none", "aria-hidden": "true", class: "duong" });
  if (c) { const d = duongCong(diemCam(c)); s.append(svg("path", { d: d + "L1000 100L0 100Z", class: "vung" }), svg("path", { d, class: nhac ? "cam" : "cam chinh-net" })); }
  if (nhac?.length > 1) s.append(svg("path", { d: duongCong(diemNhac(nhac)), class: "tieng" }));
  return s;
}

function veNhac() {
  const nghe = D.nhac.buoc === "nghe";
  neuDoi("man", ["nhac", D.nhac.buoc], () => { const m = khoa.man; khoa = { man: m }; ngheThu = null;
    khungDung(nghe ? h("div", { class: "hai nghe" }, h("div", { id: "nghe-video" }), h("div", { id: "nghe-the" })) : h("div", { class: "chon-nhac" }, h("div", { id: "nhac-tren" }), h("div", { id: "nhac-duoi", class: "chan" }))); });
  neuDoi("nhac", [D.nhac, D.dang_hoi, D.ket_qua?.tom_tat], nghe ? veNghe : veChonNhac);
}
async function hoiCau(tieu_de, goiY, nutChu) { // hộp có một ô nhập; trả null nếu hủy
  const o = h("textarea", { "aria-label": tieu_de, placeholder: goiY, autofocus: true });
  return await hop(tieu_de, h("div", { class: "luu-moc" }, o), ["Hủy", null], [nutChu, true, "chinh"]) ? o.value.trim() : null;
}

// ---------- Chọn nhạc ----------
async function themNhac(files) {
  const ten = D.ten; let xac_nhan = false;
  if (!files?.length) return;
  if (D.brief.thuong_mai) {
    if (!await hop("Bạn có quyền dùng nhạc này?", h("p", {}, "Dự án này có thu tiền hoặc quảng cáo. Chỉ thêm nhạc bạn đã mua hoặc được cấp phép."), ["Hủy", null], ["Tôi có quyền dùng", true, "chinh"])) return;
    xac_nhan = true;
  }
  bao("Đang thêm nhạc...");
  const r = await goi("them_nhac", { ten, files, xac_nhan }); if (!r) return;
  if (r.loi.length) { bao(r.xong.length ? `Đã thêm ${r.xong.length} bài` : "Chưa thêm được bài nào", !r.xong.length);
    hop(`${r.loi.length} file không dùng được`, h("ul", { class: "nhac-loi" }, r.loi.map(([f, ly]) => h("li", {}, h("b", {}, f), h("span", { class: "mo" }, ly)))), ["Đóng", null]); }
  else bao(`Đã thêm ${r.xong.length} bài`);
}
const ngungBai = () => { loaNhac.pause(); veBaiNghe(null); };
function veBaiNghe(f) { baiNghe = f; for (const b of document.querySelectorAll(".bai .nghe-bai")) { const x = b.closest(".bai").dataset.f === f; thay(b, hinh(x ? VE.dung : VE.phat, "dac")); b.ariaPressed = String(x); } }
const nutBai = f => h("button", { type: "button", class: "nghe-bai", "aria-label": `Nghe ${f.ten}`, "aria-pressed": String(baiNghe === f.file), onclick: () => {
  if (baiNghe === f.file) return ngungBai(); loaNhac.src = media(D.ten, f.file); veBaiNghe(f.file); loaNhac.play().catch(() => { ngungBai(); bao("Không phát được dạng file này trong app", true); }); } }, hinh(baiNghe === f.file ? VE.dung : VE.phat, "dac"));
function veChonNhac() {
  const { cam_xuc: c, goi_y, file } = D.nhac, ten = D.ten, bo = boNhac[ten] ||= new Set(), cuon = $("#nhac-tren").scrollTop, chan = D.dang_hoi;
  const phan = D.nhac.phan || [], gan = ganNhac[ten] ||= Object.fromEntries(Object.entries(D.nhac.gan || {}).map(([k, v]) => [k, new Set(v)]));
  const chon = () => file.filter(f => !bo.has(f.file)).map(f => f.file);
  const dung = nut("", async () => { ngungBai(); await goi("dung_nhac", { ten, files: chon(), gan: Object.fromEntries(chon().map(f => [f, [...gan[f] || []]])) }); }, "chinh"), dem = () => { const n = chon().length; dung.textContent = n ? `Dùng ${n} bài này` : "Thêm nhạc để đi tiếp"; dung.disabled = !n || chan; dung.hidden = !file.length; };
  const nhom = new Map(); for (const b of goi_y) { const k = b.nhom || "Khác"; nhom.set(k, [...nhom.get(k) || [], b]); }
  thay($("#nhac-tren"), h("div", { class: "khoi" },
    h("div", { class: "nhac-dau" }, h("h1", {}, "Chọn nhạc cho phim"), hoi("Nghe thử các bài bên dưới, lấy file bạn muốn rồi thả vào đây. Nên có 3 đến 5 bài. Mebo chép file vào dự án, bản gốc của bạn giữ nguyên. Mebo không tải nhạc thay bạn.", "Cách làm")),
    c && h("div", { class: "cam-xuc" }, h("div", { class: "o-duong" }, veDuong(c), dat(h("i", { class: "dinh", title: `Đỉnh cảm xúc ở ${phut(c.dinh)}` }), c.dinh / c.dai)),
      h("div", { class: "ten-doan" }, c.doan.map(d => { const e = h("span", { title: `${phut(d.tu)}: ${d.ten}, ${d.cam_giac}` }, h("b", {}, d.ten), h("small", {}, d.lang ? "lặng" : d.cam_giac)); e.style.left = d.tu / c.dai * 100 + "%"; e.style.width = (d.den - d.tu) / c.dai * 100 + "%"; return e; }))),
    h("div", { class: "tha", id: "tha" }, h("span", {}, file.length ? "Thả thêm nhạc vào đây" : "Thả file nhạc của bạn vào đây"), nut("Chọn file", async () => themNhac(await goi("chon_file")), file.length ? "" : "chinh")),
    file.length > 0 && phan.length > 1 && h("div", { class: "nhac-dau" }, h("h2", {}, "Bài nào cho phần nào?"), hoi("Bấm những phần bạn muốn dùng bài đó, chọn nhiều phần cũng được. Không bấm phần nào thì AI tự tìm chỗ hợp.", "Chọn phần")),
    file.length > 0 && h("div", { class: "nhac-file" + (phan.length > 1 ? " co-phan" : "") }, file.map(f => h("div", { class: "bai" + (bo.has(f.file) ? " bo" : ""), "data-f": f.file }, h("div", { class: "bai-dau" }, nutBai(f), h("label", { class: "lc" }, h("input", { type: "checkbox", checked: !bo.has(f.file), onchange: e => { e.target.checked ? bo.delete(f.file) : bo.add(f.file); e.target.closest(".bai").classList.toggle("bo", !e.target.checked); dem(); } }), h("span", {}, f.ten), h("small", { class: "so" }, phut(f.dai)))),
      phan.length > 1 && h("div", { class: "bai-phan", role: "group", "aria-label": `Phần dùng ${f.ten}` }, h("small", { class: "ai-chon" }, "AI chọn"), phan.map(p => h("button", { type: "button", "aria-pressed": String(!!gan[f.file]?.has(p.ten)), title: `${p.canh.length} cảnh, ${phut(p.giay)}`, onclick: e => {
        const s = gan[f.file] ||= new Set(); s.has(p.ten) ? s.delete(p.ten) : s.add(p.ten); e.currentTarget.ariaPressed = String(s.has(p.ten)); } }, p.ten)))))),
    goi_y.length > 0 && h("div", { class: "goi-y" }, [...nhom].map(([k, ds]) => h("section", {}, h("h2", {}, k), h("ul", {}, ds.map(b => h("li", {}, h("div", {}, h("b", {}, b.ten), h("small", {}, [b.nguoi, b.giay_phep].filter(Boolean).join(", "))), h("span", { class: "mo" }, b.hop),
      b.link ? h("button", { type: "button", title: b.link, "aria-label": `Nghe ${b.ten}`, onclick: () => goi("mo_link", { url: b.link }) }, "Nghe ↗") : h("small", { class: "mo" }, "Tìm theo tên")))))))));
  $("#nhac-tren").scrollTop = cuon;
  const phu = (chu, viec) => Object.assign(nut(chu, viec), { disabled: chan });
  thay($("#nhac-duoi"), h("div", { class: "khoi" }, dung,
    phu(goi_y.length ? "Gợi ý bài khác" : "Gợi ý nhạc cho tôi", async () => { const v = await hoiCau("Bạn muốn nhạc thế nào?", "Ví dụ: vui hơn, có tiếng guitar, nhạc Việt", "Tìm bài"); if (v !== null) await goi("goi_y_lai", { ten, them: v }); }),
    phu("Phim này không dùng nhạc", async () => { if (await hop("Dựng không có nhạc?", h("p", {}, "Phim chỉ dùng tiếng thật và hiệu ứng. Sau này bạn vẫn làm lại nhạc được."), ["Hủy", null], ["Không dùng nhạc", true, "chinh"])) await goi("khong_nhac", { ten }); }),
    h("span", { class: "day" }), nut(CH.ai, moChat)));
  dem();
}
const dat = (e, phan) => { e.style.left = Math.min(100, Math.max(0, phan * 100)) + "%"; return e; };

// ---------- Nghe 3 phương án ----------
function veNghe() {
  const ds = D.nhac.phuong_an.filter(a => a.video), ten = D.ten, chan = D.dang_hoi, cu = $("#nghe-video video");
  if (!ds.some(a => a.id === ngheThu)) ngheThu = ds[0]?.id;
  if (!cu) dungTrinhPhat();
  const v = $("#nghe-video video");
  const doi = id => {
    if (id === ngheThu) return v.paused ? v.play().catch(() => {}) : undefined;
    const giay = v.currentTime, chay = !v.paused; ngheThu = id; danhDau();
    v.src = media(ten, ds.find(a => a.id === id).video);
    v.addEventListener("loadedmetadata", () => { v.currentTime = Math.min(giay, v.duration - .05); if (chay) v.play().catch(() => {}); }, { once: true });
  };
  const danhDau = () => { for (const e of document.querySelectorAll(".the")) e.setAttribute("aria-pressed", String(e.dataset.id === ngheThu)); v.veKim?.(); };
  thay($("#nghe-the"), h("div", { class: "nhac-dau" }, h("h1", {}, "Bản nào đúng cảm xúc?"), hoi("Ba bản chung hình, chỉ khác nhạc. Bấm thẻ khác thì phim chạy tiếp ở đúng giây đang xem. Phím 1, 2, 3 cũng đổi bản. Hình còn thô, sẽ cắt kỹ theo nhạc bạn chọn.", "Cách nghe")),
    h("div", { class: "cac-the" }, ds.map((a, i) => h("button", { type: "button", class: "the", "data-id": a.id, "aria-pressed": "false", onclick: () => doi(a.id) },
      h("span", { class: "the-so", "aria-hidden": "true" }, String(i + 1)), h("b", {}, a.ten), h("small", {}, a.bai.join(", "), a.ghi && `. ${a.ghi}`), h("div", { class: "o-duong" }, veDuong(D.nhac.cam_xuc, a.duong), h("i", { class: "kim" })),
      a.deu.length > 0 && h("small", { class: "loi" }, `${a.deu.join(", ")} đều từ đầu tới cuối, khó lên cao trào`)))),
    h("div", { class: "nut doi" }, Object.assign(nut("Chọn bản này", async () => { v.pause(); await goi("chon_phuong_an", { ten, id: ngheThu }); }, "chinh"), { disabled: chan || !ds.length }),
      Object.assign(nut("Chưa bản nào hợp", async () => { v.pause(); const x = await hoiCau("Chưa hợp ở đâu?", "Ví dụ: buồn quá, muốn lên cao trào sớm hơn. Bỏ trống để tự chọn lại bài.", "Quay lại chọn nhạc"); if (x !== null) await goi("chua_hop", { ten, them: x }); }), { disabled: chan })),
    h("div", { class: "nut" }, nut(CH.ai, moChat)));
  if (!cu && ds.length) v.src = media(ten, ds[0].video);
  danhDau();
}
function dungTrinhPhat(noi = "#nghe-video") {
  const v = h("video", { preload: "auto" }), day = h("b"), gio = h("span", { class: "gio" }), phat = h("button", { type: "button", onclick: () => v.onclick() });
  const tua = h("div", { class: "tua", role: "slider", tabindex: "0", "aria-label": "Tua video", "aria-valuemin": "0" }, h("i", {}, day)), khung = h("div", { class: "khung" }, v, h("div", { class: "dk" }, tua, h("div", { class: "dk-hang so" }, phat, gio))), san = h("div", { class: "san" }, khung);
  const nhip = () => { const n = v.duration || 0, p = n ? v.currentTime / n : 0; day.style.width = p * 100 + "%"; gio.textContent = `${phut(v.currentTime)} / ${phut(n)}`; tua.setAttribute("aria-valuenow", String(Math.round(v.currentTime))); v.veKim(); if (!v.paused && v.isConnected) requestAnimationFrame(nhip); };
  v.veKim = () => { const e = $(".the[aria-pressed=true] .kim"); if (e) dat(e, v.duration ? v.currentTime / v.duration : 0); };
  const veNut = () => { thay(phat, hinh(v.paused ? VE.phat : VE.dung, v.paused ? "dac" : "dam")); phat.title = phat.ariaLabel = v.paused ? "Phát (phím cách)" : "Dừng (phím cách)"; };
  v.onclick = () => v.paused ? v.play().catch(() => {}) : v.pause();
  v.onplay = () => { veNut(); nhip(); }; v.onpause = veNut; v.onseeked = nhip;
  v.onerror = () => v.getAttribute("src") && bao("Không phát được bản này. Bấm Mở folder để xem trong Export/Preview/nhac.", true);
  const toi = e => { const r = tua.getBoundingClientRect(); if (v.duration) v.currentTime = Math.min(1, Math.max(0, (e.clientX - r.left) / r.width)) * v.duration; };
  tua.onpointerdown = e => { tua.setPointerCapture(e.pointerId); toi(e); tua.onpointermove = toi; }; tua.onpointerup = tua.onpointercancel = () => (tua.onpointermove = null);
  const xep = () => { const W = san.clientWidth, H = san.clientHeight, r = v.videoWidth ? v.videoWidth / v.videoHeight : 9 / 16, w = Math.min(W, H * r); if (w > 0) { khung.style.width = Math.floor(w) + "px"; khung.style.height = Math.floor(w / r) + "px"; } };
  v.onloadedmetadata = () => { v.volume = am.muc; v.muted = am.tat; tua.setAttribute("aria-valuemax", String(Math.round(v.duration))); xep(); nhip(); };
  new ResizeObserver(xep).observe(san); veNut(); thay($(noi), san);
}
document.addEventListener("keydown", e => {
  if (!"123".includes(e.key) || !e.key || e.ctrlKey || e.altKey || e.metaKey || $("dialog[open]")) return;
  const t = document.querySelectorAll(".the")[+e.key - 1]; if (t && t.dataset.id !== ngheThu) { t.click(); e.preventDefault(); }
});

// ---------- Tab Nhạc khi phim đã dựng ----------
function veTabNhac() {
  neuDoi("man", ["tab-nhac", D.ten], () => { const m = khoa.man; khoa = { man: m }; khungDung(h("div", { class: "chon-nhac" }, h("div", { id: "nhac-tren" }), h("div", { id: "nhac-duoi", class: "chan" }))); });
  neuDoi("nhac", [D.nhac, daiNay(), D.trang_thai, D.dang_hoi], () => {
    const lop = daiNay()?.lop || {}, ma = tenTrack(lop).filter(t => t.ten === "Nhạc").map(t => t.ma), ds = ma.flatMap(m => lop[m]).sort((a, b) => a.dau - b.dau);
    thay($("#nhac-tren"), h("div", { class: "khoi" }, h("div", { class: "nhac-dau" }, h("h1", {}, "Nhạc trong phim"), hoi("Tự đổi thì chỗ cắt hình giữ nguyên và không tốn hạn mức. AI phối lại thì chỗ cắt hình đổi theo bài mới.", "Hai cách đổi nhạc")),
      ds.length ? h("ul", { class: "nhac-dung" }, ds.map(c => h("li", {}, hinh(VE.nhac), h("b", {}, c.ten), h("span", { class: "mo so" }, `${phut(c.dau)} đến ${phut(c.dau + c.dai)}`)))) : h("p", { class: "mo" }, "Phim chưa có nhạc."),
      h("div", { class: "tha", id: "tha" }, h("span", {}, D.nhac.file.length ? "Thả thêm nhạc vào đây" : "Thả file nhạc của bạn vào đây"), nut("Chọn file", async () => themNhac(await goi("chon_file")))),
      D.nhac.file.length > 0 && h("div", { class: "nhac-file" }, D.nhac.file.map(f => h("div", { class: "bai", "data-f": f.file }, h("div", { class: "bai-dau" }, nutBai(f), h("b", {}, f.ten), h("small", { class: "so mo" }, phut(f.dai))))))));
    thay($("#nhac-duoi"), h("div", { class: "khoi" }, Object.assign(nut("Tự đổi trong Timeline", () => { ngungBai(); xem.khoDau = "m"; veDungPhim_("tl"); }, "chinh"), { disabled: !daiNay() }), coTheLamLai() && Object.assign(nut("Nhờ AI phối lại", lamLaiNhac), { disabled: D.dang_hoi }), h("span", { class: "day" }), nut(CH.ai, moChat)));
  });
}

// ---------- Làm lại nhạc ----------
const coTheLamLai = () => ["cho_duyet", "xong"].includes(D.trang_thai) && "G3G4G5".includes(D.giai_doan) && D.video.length > 0 && !["goi_y", "nghe"].includes(D.nhac.buoc);
async function lamLaiNhac() {
  if (await hop("Làm lại nhạc cho phim này?", h("p", {}, "Mebo gợi ý nhạc, bạn nghe 3 phương án rồi chọn. Kết quả là một bản dựng mới, bản hiện tại giữ nguyên."), ["Hủy", null], ["Làm lại nhạc", true, "chinh"])) { ngungBai(); if (await goi("lam_lai_nhac", { ten: D.ten }) !== undefined) xem.buoc = xem.tab = null; }
}
