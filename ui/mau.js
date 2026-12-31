"use strict";
// Tab Chỉnh màu: một cảnh lớn kéo vạch so trước và sau, bên dưới là dải mọi cảnh.

const MAU = { khoa: "", canh: [], so: 0, phan: 50, ghi: null };
const laMau = g => "G3G4".includes(g) && tabDung() === "mau" && D.video.length > 0;
const mauVideo = () => D.trang_thai === "dang_chay" ? "" : video; // đang chạy thì xem kế hoạch AI vừa viết

const chuaMau = () => D.trang_thai === "dang_chay" ? "Chưa chỉnh màu" : "Giữ màu gốc";

function khungMau() {
  if (MAU.ten !== D.ten) Object.assign(MAU, { ten: D.ten, canh: [], so: 0, phan: 50, ghi: null });
  MAU.khoa = "";
  setTimeout(taiMau);
  return h("div", { id: "mau" }, h("div", { class: "mau-lon" }), h("div", { class: "mau-ten" }), h("div", { class: "mau-dai", role: "group", "aria-label": "Các cảnh", onkeydown: e => {
    const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (!d) return; e.preventDefault(); chonMau(MAU.so + d); $(`.mau-dai [aria-pressed=true]`)?.focus(); } }));
}
async function taiMau() {
  if (!$("#mau") || !D) return;
  const ten = D.ten, d = await goiThang("mau_canh", { ten, video: mauVideo() }).catch(() => null);
  if (!d || D?.ten !== ten || !$("#mau")) return;
  const k = JSON.stringify(d); if (k === MAU.khoa) return;
  MAU.khoa = k; MAU.canh = d.canh; MAU.dang_lam = d.dang_lam; MAU.so = Math.max(0, Math.min(MAU.so, d.canh.length - 1)); veMauDai(); veMauLon();
}
function chonMau(i) { if (!MAU.canh[i]) return; MAU.so = i; MAU.ghi = null; veMauDai(); veMauLon(); }
function veMauDai() {
  const dai = $(".mau-dai"), cu = dai.scrollLeft;
  thay(dai, MAU.canh.map((c, i) => { const a = c.sau || c.truoc, e = h("button", { type: "button", "aria-pressed": String(i === MAU.so), title: c.ten, "aria-label": `Cảnh ${c.so}, ${c.ten}, ${c.da_chinh ? "đã chỉnh màu" : chuaMau().toLowerCase()}`, onclick: () => chonMau(i) }, h("b", { class: "so" }, String(c.so)), c.da_chinh && hinh("M5 12.5l4.5 4.5L19 7", "tich"));
    if (a) e.style.backgroundImage = `url("${media(D.ten, a)}")`; return e; }));
  dai.scrollLeft = cu; $("[aria-pressed=true]", dai)?.scrollIntoView({ block: "nearest", inline: "nearest" });
}
function veMauLon() {
  const lon = $(".mau-lon"), ten = $(".mau-ten"), c = MAU.canh[MAU.so], anh = (p, chu) => h("img", { src: media(D.ten, p), alt: chu, draggable: "false" });
  if (!c) { thay(ten); return thay(lon, h("p", { class: "mo" }, MAU.khoa ? "Chưa có cảnh nào để so màu." : "Đang lấy hình...")); }
  if (!c.truoc && !c.sau) thay(lon, h("p", { class: "mo" }, MAU.dang_lam ? "Đang lấy hình..." : "Không lấy được hình của cảnh này."));
  else if (c.sau && c.truoc) {
    const tr = h("div", { class: "mau-truoc" }, anh(c.truoc, "Trước khi chỉnh")), vach = h("div", { class: "mau-vach", role: "slider", tabindex: "0", "aria-label": "Kéo để so trước và sau", "aria-valuemin": "0", "aria-valuemax": "100" }, h("i"));
    const khung = h("div", { class: "mau-khung" }, anh(c.sau, "Sau khi chỉnh"), tr, h("span", { class: "nhan-m trai" }, "Trước"), h("span", { class: "nhan-m phai" }, "Sau"), vach);
    const dat = p => { MAU.phan = Math.max(0, Math.min(100, p)); tr.style.clipPath = `inset(0 ${100 - MAU.phan}% 0 0)`; vach.style.left = MAU.phan + "%"; vach.setAttribute("aria-valuenow", String(Math.round(MAU.phan))); };
    const theo = e => { const r = khung.getBoundingClientRect(); dat((e.clientX - r.left) / r.width * 100); };
    khung.onpointerdown = e => { if (e.button) return; khung.setPointerCapture(e.pointerId); theo(e); }; khung.onpointermove = e => { if (khung.hasPointerCapture(e.pointerId)) theo(e); };
    vach.onkeydown = e => { const d = { ArrowLeft: -5, ArrowRight: 5, Home: -100, End: 100 }[e.key]; if (d) { e.preventDefault(); dat(MAU.phan + d); } };
    dat(MAU.phan); thay(lon, khung);
  } else thay(lon, h("div", { class: "mau-khung" }, anh(c.truoc || c.sau, c.ten), h("span", { class: "nhan-m trai" }, c.da_chinh ? "Đang lấy hình sau khi chỉnh" : chuaMau())));
  const ghiChu = D.ghi_chu.filter(g => !g.da_gui && g.video === video && Math.abs(g.giay - c.giua) < .05);
  if (MAU.ghi !== null) {
    const o = h("input", { type: "text", "aria-label": "Nội dung ghi chú", placeholder: `Cảnh ${c.so} cần sửa gì? Ví dụ: da hơi xanh`, oninput: () => (MAU.ghi = o.value) }), bo = () => { MAU.ghi = null; veMauLon(); }; o.value = MAU.ghi;
    thay(ten, h("form", { class: "ghi", onsubmit: async e => { e.preventDefault(); if (await goi("them_ghi_chu", { ten: D.ten, video, giay: c.giua, loi: `Màu cảnh ${c.so}: ${o.value.trim()}` }) !== undefined) { bao("Đã lưu ghi chú"); bo(); } } }, o, h("button", { class: "chinh" }, "Lưu"), h("button", { type: "button", onclick: bo }, "Bỏ")));
    o.onkeydown = e => { if (e.key === "Escape") { e.stopPropagation(); bo(); } }; o.focus();
  } else thay(ten, h("b", {}, `Cảnh ${c.so}`), h("span", {}, c.ten), ghiChu.length > 0 && h("small", { class: "mo", title: ghiChu.map(g => g.loi).join("\n") }, `${ghiChu.length} ghi chú`), h("button", { type: "button", onclick: ghiMau, title: "Phím M" }, "Ghi chú cảnh này"),
    $(".man") && h("button", { type: "button", "aria-pressed": String(!!xem.mauTo), onclick: () => { xem.mauTo = !xem.mauTo; $(".man").classList.toggle("mau-to", xem.mauTo); veMauLon(); } }, xem.mauTo ? "Thu lại" : "Phóng to"));
}
function ghiMau() { if (MAU.canh[MAU.so]) { MAU.ghi ??= ""; veMauLon(); } }
