"use strict";
// Mọi chữ đưa vào trang đều là nút chữ (textContent), không bao giờ là HTML.
const $ = (s, g = document) => g.querySelector(s);
function h(the, tt = {}, ...con) {
  const e = document.createElement(the);
  for (const [k, v] of Object.entries(tt)) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k in e && typeof v !== "string") e[k] = v;
    else e.setAttribute(k, v === true ? "" : v);
  }
  e.append(...con.flat(3).filter(c => c !== null && c !== undefined && c !== false));
  return e;
}
const hinh = (d, lop = "") => { // biểu tượng nét, vẽ từ một đường
  const s = document.createElementNS("http://www.w3.org/2000/svg", "svg"), p = s.appendChild(document.createElementNS(s.namespaceURI, "path"));
  s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("aria-hidden", "true"); s.setAttribute("class", "hinh " + lop); p.setAttribute("d", d);
  return s;
};
const thay = (e, ...con) => (e.replaceChildren(...con.flat(3).filter(Boolean)), e);

let hen;
function bao(chu, loi = false) {
  const b = $("#bao");
  b.textContent = chu; b.className = loi ? "loi" : "";
  clearTimeout(hen); hen = setTimeout(() => (b.textContent = ""), loi ? 9000 : 4000);
}
async function goiThang(ham, ts = {}) {
  const r = await fetch(`../api/${ham}`, { method: "POST", headers: { "X-Mebo": "1", "Content-Type": "application/json" }, body: JSON.stringify(ts) });
  if (!r.ok) throw new Error("App không trả lời");
  const d = await r.json();
  if (!d.ok) throw new Error(d.loi);
  return d.du_lieu;
}
// Báo lỗi cho người dùng rồi trả undefined, để chỗ gọi chỉ cần kiểm một chỗ.
async function goi(ham, ts) {
  try { return (await goiThang(ham, ts)) ?? null; } catch (e) { bao(e.message, true); return undefined; }
}
// Nút chạy việc lâu: khóa trong lúc chờ để không bấm hai lần.
const nut = (chu, viec, lop = "") => h("button", { type: "button", class: lop, onclick: async e => {
  const n = e.currentTarget; n.disabled = true;
  try { await viec(e); } finally { n.disabled = false; }
} }, chu);

const TT = { moi: "Chưa bắt đầu", dang_chay: "Đang chạy", cho_duyet: "Cần bạn duyệt", tam_dung: "Tạm dừng", loi: "Có lỗi", xong: "Đã xong" };
const BUOC = { G0: "Brief", G1: "Phân loại", G2: "Phân tích", G3: "Dựng phim", G4: "Chỉnh màu", G5: "Xuất file" };
const HINH = { G0: "M6 3h9l4 4v14H6zM9 12h7M9 16h5", G1: "M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z", G2: "M10.5 4a6.5 6.5 0 1 0 0 13a6.5 6.5 0 0 0 0-13zM15.5 15.5L21 21",
  G3: "M3 6h10v4H3zM11 14h10v4H11zM12 2v20", G4: "M12 3s6.5 7 6.5 11.5a6.5 6.5 0 0 1-13 0C5.5 10 12 3 12 3z", G5: "M12 15V3M7 8l5-5l5 5M4 15v6h16v-6" };
const VE = { phat: "M7 4.5v15l12.5-7.5z", dung: "M8.5 5v14M15.5 5v14", loa: "M4 9.5v5h3.5L12 18.5v-13L7.500 9.5zM15.500 9a4.200 4.200 0 0 1 0 6M18 6.500a7.800 7.800 0 0 1 0 11", tat: "M4 9.5v5h3.5L12 18.500v-13L7.500 9.500zM16 9.500l5 5M21 9.500l-5 5",
  to: "M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5", nho: "M9 4v5H4M20 9h-5V4M15 20v-5h5M4 15h5v5", ghi: "M4 5h16v11H10l-5 4v-4H4z", luu: "M5 4h11l3 3v13H5zM8 4v5h7V4M8 20v-6h8v6", vao: "M3 6h6l2 2h10v11H3zM12 11v5M9.500 13.500L12 16l2.500-2.500",
  copy: "M9 9h11v11H9zM5 15H4V4h11v1", lui: "M15 5l-7 7l7 7", moi: "M20 11a8 8 0 0 0-14.300-4L3.500 9.500M3.500 4.500v5h5M4 13a8 8 0 0 0 14.300 4l2.200-2.500M20.500 19.500v-5h-5" };
const THICH = "M7 10v11H3V10zM9 21h8.5a2 2 0 0 0 2-1.6l1.4-7A2 2 0 0 0 18.9 10H14l.8-4.2A2.3 2.3 0 0 0 12.6 3L9 10z";
const DANG = { G0: "Đang đọc brief", G1: "Đang phân loại source", G2: "Đang phân tích cảnh", G3: "Đang dựng", G4: "Đang chỉnh màu", G5: "Đang xuất video" };
const XEM = { G0: "Xem lại kế hoạch", G1: "Xem lại phân loại", G2: "Xem phân tích", G3: "Xem bản dựng", G4: "Xem màu", G5: "Xem bản cuối" };
const DUYET = { G0: "Duyệt kế hoạch", G1: "Duyệt phân loại", G2: "Duyệt, bắt đầu dựng", G3: "Duyệt bản dựng", G4: "Duyệt màu", G5: "Duyệt bản cuối" };
const gb = n => n >= 1e9 ? (n / 1e9).toFixed(1).replace(".", ",") + " GB" : Math.max(n / 1e6, 0.1).toFixed(1).replace(".", ",") + " MB";
const so = n => n.toLocaleString("vi-VN", { maximumFractionDigits: 2 });
const tenFile = p => p.split(/[\\/]/).pop();
const phut = s => { const t = Math.max(0, Math.floor(s || 0)), g = Math.floor(t / 3600), p = Math.floor(t / 60) % 60;
  return (g ? `${g}:${String(p).padStart(2, "0")}` : p) + `:${String(t % 60).padStart(2, "0")}`; };
const media = (ten, p) => `../du-an/${encodeURIComponent(ten)}/${p.split("/").map(encodeURIComponent).join("/")}`;
const nen = (e, ten, p) => { if (p) e.style.backgroundImage = `url("${media(ten, p)}")`; return e; }; // ảnh quét là lưới 3x3, CSS lấy ô giữa

let CH, xem = { trang: "dau" }, dangChay = null, hanMuc = null, D = null, dangChep = null;

// ---------- Dấu hỏi ----------
const giai = $("#giai");
const hoi = (chu, nhan = "Giải thích") => h("button", { type: "button", class: "hoi", "aria-label": nhan, "aria-description": chu, "data-g": chu });
// Link trong lời AI thành nút ngắn; rê chuột thấy địa chỉ đầy đủ.
const coLink = chu => chu.split(/(https?:\/\/[^\s|<>"]+)/).map((x, i) => {
  if (!(i % 2)) return x;
  let t; try { t = new URL(x).hostname.replace(/^www[.]/, ""); } catch { return x; }
  return h("button", { type: "button", class: "link", title: x, onclick: e => { e.preventDefault(); goi("mo_link", { url: x }); } }, t + " ↗");
});
function hienGiai(b) {
  giai.textContent = b.dataset.g;
  (b.closest("dialog") || document.body).append(giai); // hộp thoại nằm trên mọi thứ khác, nên phải đưa vào trong nó
  giai.hidden = false;
  const r = b.getBoundingClientRect(), g = giai.getBoundingClientRect();
  giai.style.left = Math.max(8, Math.min(innerWidth - g.width - 8, r.left + r.width / 2 - g.width / 2)) + "px";
  giai.style.top = (r.bottom + g.height + 8 > innerHeight ? r.top - g.height - 6 : r.bottom + 6) + "px";
}
for (const [s, bat] of [["pointerover", true], ["focusin", true], ["pointerout", false], ["focusout", false], ["scroll", false]])
  document.addEventListener(s, e => { const b = e.target.closest?.(".hoi"); if (bat && b) hienGiai(b); else if (!bat) giai.hidden = true; }, true);
document.addEventListener("click", e => { const b = e.target.closest?.(".hoi"); if (b) { e.preventDefault(); hienGiai(b); } });

function hop(tieu_de, than, ...nutBam) { // than là hàm thì nhận cách đóng hộp
  const d = $("#hop");
  return new Promise(xong => {
    const dong = v => { d.close(); xong(v); };
    d.oncancel = e => { e.preventDefault(); dong(null); };
    thay(d, h("h2", {}, tieu_de), typeof than === "function" ? than(dong) : than,
      h("div", { class: "hang" }, nutBam.map(([chu, v, lop]) => h("button", { type: "button", class: lop || "", onclick: () => dong(v) }, chu))));
    if (d.open) d.close();
    d.showModal();
  });
}

// ---------- Thanh trên ----------
const giu = {}; // những phần không vẽ lại khi đổi mục
function datO() { // ô sáng trượt tới mục đang xem
  const o = $("#buoc .o-sang"), n = $("#buoc [aria-pressed=true]"); if (!o) return;
  o.hidden = !n; if (!n) return;
  o.classList.toggle("lai", !n.classList.contains("dang"));
  o.style.width = n.offsetWidth + "px"; o.style.height = n.offsetHeight + "px"; o.style.transform = `translate(${n.offsetLeft}px, ${n.offsetTop}px)`;
}
new ResizeObserver(datO).observe($("#buoc"));
function veTren() {
  const da = xem.trang === "du_an" && D;
  $("#ten").textContent = da ? D.brief.ten || D.ten : ""; $("#ten").title = da ? D.ten : "";
  const i = da ? +D.giai_doan[1] : -1, xong = da && D.trang_thai === "xong";
  $("#buoc").hidden = !da;
  neuDoi("tren", [da && [i, xong, buocXem()]], () => { // chỉ vẽ lại khi đổi mục, để ô sáng trượt được
    const o = $("#buoc .o-sang") || h("i", { class: "o-sang" });
    thay($("#buoc"), da ? [o, Object.entries(BUOC).map(([g, chu], n) => {
      if (!n && i) return null; // Brief chỉ hiện khi đang ở bước đó
      const qua = xong || n < i;
      return h("button", { type: "button", class: qua ? "xong" : n === i ? "dang" : "", disabled: !qua && n !== i, "aria-current": n === i ? "step" : null,
        "aria-pressed": qua || n === i ? String(buocXem() === g) : null, title: qua ? "Xem lại mục này" : n === i ? null : "Chưa tới mục này", onclick: () => { xem.buoc = n === i && !xong ? null : g; khoa = {}; veDuAn(); } }, hinh(HINH[g]), h("span", {}, chu), qua && hinh("M5 12.5l4.5 4.5L19 7", "tich"));
    })] : []);
    datO();
  }, giu);
  const ban = da && (D.trang_thai === "dang_chay" || D.dang_hoi || !!dangChep);
  neuDoi("luu", [da && D.ten, ban], () => thay($("#luu"), da && [[VE.luu, "Lưu", moLuu, "Lưu một mốc để quay lại (Ctrl+S)"], [VE.vao, "Lưu vào…", () => saoChep(true), "Chép dự án tới nơi bạn chọn rồi làm tiếp ở đó"], [VE.copy, "Lưu bản copy", () => saoChep(false), "Tạo một bản riêng, vẫn ở lại dự án này"]]
    .map(([ve, chu, viec, g]) => h("button", { type: "button", class: "phang luu", disabled: ban, title: ban ? "Chờ việc đang chạy xong" : g, "aria-label": chu, onclick: viec }, hinh(ve), h("span", {}, chu)))), giu);
  const v = hanMuc?.five_hour, t = hanMuc?.seven_day, con = x => `${Math.max(0, Math.round(100 - x.utilization * 100))}%`;
  const giaiThich = [v && `Hạn mức AI còn lại trong 5 giờ này${t ? `. Tuần này còn ${con(t)}` : ""}.`, da && chuToken(D.token)].filter(Boolean).join("\n");
  thay($("#han-muc"), v ? `AI còn ${con(v)}` : giaiThich && "Token", giaiThich && hoi(giaiThich, "Hạn mức và token"));
}
function chuToken(t) {
  const x = t.tong, n = x.moi + x.ghi_cache + x.doc_cache + x.ra;
  return n ? `Dự án đã dùng ${so(Math.round(n / 1000))} nghìn token` + (x.usd ? `, bằng khoảng ${so(x.usd)} USD theo giá API` : "") + ". Gói tháng thì không bị trừ số tiền này." : "";
}

// ---------- Lưu ----------
async function moLuu() {
  const ten = D.ten, moc = await goi("cac_moc", { ten }); if (!moc) return;
  const o = h("input", { type: "text", "aria-label": "Tên mốc", placeholder: "Đặt tên, ví dụ: bản khách thích", maxlength: "120", autofocus: true });
  const v = await hop("Lưu dự án", dong => { o.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); dong("luu"); } };
    return h("div", { class: "luu-moc" }, o, h("p", { class: "mo" }, "Mebo vẫn tự lưu khi bạn làm.", hoi("Mốc giữ timeline, kế hoạch dựng và ghi chú ở lúc này để bạn quay lại được. Mốc không chép video nên rất nhẹ.", "Mốc là gì")),
      moc.length > 0 && h("ul", {}, moc.map(m => h("li", {}, h("span", {}, m.ghi || "Không đặt tên", h("small", { class: "mo" }, `${new Date(m.luc * 1000).toLocaleString("vi-VN", { dateStyle: "short", timeStyle: "short" })}, ${BUOC[m.giai_doan] || ""}`)), h("button", { type: "button", onclick: () => dong(m) }, "Quay lại mốc này"))))); },
    ["Đóng", null], ["Lưu", "luu", "chinh"]);
  if (v === "luu") { if (await goi("luu", { ten, ghi: o.value }) !== undefined) bao("Đã lưu mốc"); return; }
  if (!v || !await hop(`Quay lại “${v.ghi || "mốc không đặt tên"}”?`, h("p", {}, "Timeline, kế hoạch dựng và ghi chú trở về lúc đó. Mebo lưu mốc hiện tại trước nên bạn đổi lại được. Các video đã xuất vẫn còn nguyên."), ["Hủy", null], ["Quay lại", true, "chinh"])) return;
  if (await goi("ve_moc", { ten, id: v.id }) !== undefined) { bao("Đã quay lại mốc"); moDuAn(ten); }
}
async function saoChep(vao) {
  const ten = D.ten; let dich = null;
  if (vao) { const f = await goi("chon_folder"); if (!f?.length) return; dich = f[0]; }
  const d = await goi("do_chep", { ten, dich }); if (!d) return;
  const co = `${d.so_file} file, ${gb(d.dung_luong)}. Ổ đích còn ${gb(d.trong)}.`;
  if (!d.du_cho) return hop("Ổ đích không đủ chỗ", h("p", {}, co), ["Đóng", null]);
  if (!await hop(vao ? "Lưu dự án vào nơi mới?" : "Tạo bản copy?", h("div", { class: "luu-moc" }, h("p", {}, co), vao && h("p", { class: "mo" }, dich),
    h("p", {}, vao ? "Chép xong, Mebo mở bản ở nơi mới. Bản cũ vẫn còn." : "Bản copy nằm cạnh dự án này. Bạn vẫn ở lại bản đang mở."),
    d.source_ngoai > 0 && h("p", { class: "loi" }, `${d.source_ngoai} file source chưa nằm trong dự án, nên hai bản dùng chung các file đó.`)), ["Hủy", null], [vao ? "Lưu vào đây" : "Tạo bản copy", true, "chinh"])) return;
  const moi = await goi("chep", { ten, dich }); if (!moi) return;
  if (vao && xem.ten === ten) await moDuAn(moi);
  bao(vao ? "Đã lưu vào nơi mới" : `Đã tạo bản copy ${moi}`);
}
function veChep() {
  const e = $("#chep"); e.hidden = !dangChep; if (!dangChep) return thay(e);
  if (!e.firstChild) thay(e, h("span", {}), h("i", {}, h("b")), h("button", { type: "button", class: "phang", onclick: () => goi("huy_chep") }, "Hủy"));
  const p = Math.round(dangChep.phan * 100); e.firstChild.textContent = `Đang chép và so khớp dự án, ${p}%`; $("b", e).style.width = p + "%";
}
document.addEventListener("keydown", e => { if (e.ctrlKey && !e.altKey && !e.shiftKey && e.key.toLowerCase() === "s") { e.preventDefault(); if (!$("dialog[open]")) $("#luu button:not(:disabled)")?.click(); } });

// ---------- Danh sách dự án ----------
async function trangDau() { xem = { trang: "dau" }; D = null; veTren(); await veDanhSach(true); }
async function veDanhSach(moi = false) {
  let ds, loi;
  try { ds = await goiThang("danh_sach"); } catch (e) { loi = e.message; ds = []; }
  if (xem.trang !== "dau") return;
  const k = JSON.stringify([ds, loi]);
  if (!moi && xem.khoa === k) return;
  xem.khoa = k;
  const cho = d => ["cho_duyet", "loi", "tam_dung"].includes(d.trang_thai);
  thay($("#chinh"), h("div", { class: "giua" }, h("div", { class: "rong" },
    h("div", { class: "dau" }, h("h1", {}, "Dự án"), h("button", { type: "button", class: "chinh", onclick: trangMoi }, "Dự án mới")),
    loi && h("p", { class: "loi" }, loi),
    !loi && !ds.length && h("p", { class: "mo" }, "Chưa có dự án nào."),
    ds.map(d => h("button", { type: "button", class: "da", title: d.duong, onclick: () => moDuAn(d.ten) }, nen(h("div", { class: "anh" }), d.ten, d.anh),
      h("b", {}, d.ten_goi, d.noi && h("small", {}, d.noi)), h("span", { class: d.trong_app && cho(d) ? "cho" : "" }, d.trong_app ? TT[d.trang_thai] : "Tạo ngoài app"))))));
}

// ---------- Dự án mới ----------
const KHAC = Symbol("khác"), AI = "de_xuat";
const CHIP = {
  the_loai: [["Vlog"], ["MV"], ["Recap"], ["Quảng cáo"], [AI, "AI chọn"], [KHAC, "Khác"]],
  noi_dang: [["TikTok"], ["YouTube"], ["Facebook"], [AI, "AI chọn"], [KHAC, "Khác"]],
  thoi_luong: [["30 giây"], ["60 giây", "1 phút"], ["3 phút"], [AI, "AI chọn"], [KHAC, "Khác"]],
  phan_mem: [["Premiere"], ["DaVinci Resolve", "DaVinci"]],
  thuong_mai: [[false, "Cá nhân"], [true, "Kiếm tiền"]],
  ty_le: [[AI, "Theo nơi đăng"], ["9:16"], ["16:9"], ["1:1"], ["4:5"]],
  muc_duyet: [[6, "Từng bước"], [3, "Ba lần"]],
  da_sao_luu: [[false, "Chưa"], [true, "Rồi"]],
  phu_de: [["Không cần", "Không"], ["Tiếng Việt"], ["Tiếng Việt và tiếng Anh", "Việt và Anh"], [AI, "AI chọn"]],
};
const NHAN = { ten: "Tên", the_loai: "Kiểu video", noi_dang: "Đăng ở", thoi_luong: "Độ dài", phan_mem: "Mở bằng", thuong_mai: "Dùng để", ty_le: "Khung hình",
  muc_duyet: "Số lần duyệt", da_sao_luu: "Đã sao lưu source", phu_de: "Phụ đề", bat_buoc_co: "Bắt buộc có", khong_duoc_co: "Không được có", muc_dich: "Cho ai xem", cam_xuc: "Cảm xúc",
  may_quay: "Máy quay", source: "Source" };
const GHI = {
  phan_mem: "Mebo xuất timeline để bạn mở và sửa tiếp trong phần mềm này.",
  thuong_mai: "Có kiếm tiền hoặc quảng cáo thì Mebo không dùng nhạc, font và hiệu ứng chỉ cho phép dùng cá nhân.",
  muc_duyet: "Từng bước: dừng ở cả 6 bước. Ba lần: chỉ dừng ở phân loại, bản dựng và bản cuối.",
  da_sao_luu: "Mebo di chuyển source vào folder dự án sau khi bạn duyệt phân loại. Nên có một bản sao ở ổ khác.",
  may_quay: "Ví dụ: Sony A7 IV, S-Log3. Không rõ thì bỏ trống.",
  khong_duoc_co: "Người hoặc cảnh không được xuất hiện trong video.",
};
const CHINH = ["ten", "the_loai", "noi_dang", "thoi_luong", "phan_mem", "thuong_mai"];
const DAI = new Set(["ghi_chu", "bat_buoc_co", "khong_duoc_co"]), FILE = new Set(["kich_ban", "voice", "nhac", "logo"]);
const khung = noi => noi === "TikTok" ? "9:16" : noi === "YouTube" ? "16:9" : AI;
const briefMoi = () => ({ source: [], the_loai: AI, noi_dang: AI, thoi_luong: AI, ty_le: AI, muc_duyet: 6, da_sao_luu: false });
let nhap = briefMoi(), them = () => {};

function trangMoi() {
  xem = { trang: "moi" }; D = null; veTren();
  const truong = Object.fromEntries(CH.truong.flatMap(([, ds]) => ds.map(t => [t[0], t])));
  const thieu = h("p", { class: "mo" });
  const gui = () => { // mục bỏ trống mà AI được chọn thì ghi rõ là để AI đề xuất
    const b = { ...nhap };
    for (const [k, , , deXuat] of Object.values(truong)) if (deXuat && !String(b[k] ?? "").trim()) b[k] = AI;
    if (b.ty_le === AI) b.ty_le = khung(b.noi_dang);
    return b;
  };
  const batDau = nut("Bắt đầu", async () => {
    const ten = await goi("tao", { b: gui() });
    if (ten === undefined) return;
    nhap = briefMoi();
    await goi("chay", { ten });
    moDuAn(ten);
  }, "chinh");
  const kiem = async () => {
    const t = await goi("kiem_brief", { b: gui() });
    if (!t) return;
    batDau.disabled = t.length > 0;
    thieu.textContent = t.length ? "Còn thiếu: " + t.map(k => NHAN[k] || truong[k][1]).join(", ") : "";
  };
  const phu = Object.keys(truong).filter(k => !CHINH.includes(k) && k !== "source");
  thay($("#chinh"), h("div", { class: "giua" }, h("div", { class: "form" }, dauTrang("Dự án mới", trangDau), oSource(kiem), CHINH.map(k => oNhap(truong[k], kiem)),
    h("details", {}, h("summary", {}, "Thêm yêu cầu"), h("div", {}, phu.map(k => oNhap(truong[k], kiem)))), batDau, thieu)));
  kiem();
}
function oNhap([k, nhanGoc, , deXuat], kiem) {
  const id = "o-" + k, nhan = NHAN[k] || nhanGoc, dat = v => { nhap[k] = v; kiem(); };
  let than, o;
  if (CHIP[k]) {
    const san = CHIP[k].some(([v]) => v === nhap[k]) || nhap[k] === undefined;
    const khac = CHIP[k].some(([v]) => v === KHAC) && h("input", { type: "text", "aria-label": nhan + " khác", placeholder: "Ghi rõ", hidden: san, oninput: e => dat(e.target.value) });
    if (khac && !san) khac.value = nhap[k];
    than = h("div", { class: "chip", role: "radiogroup", "aria-label": nhan }, CHIP[k].map(([v, chu]) => h("label", {}, h("input", { type: "radio", name: id,
      checked: v === KHAC ? !san : nhap[k] === v, onchange: () => { if (khac) khac.hidden = v !== KHAC; if (v === KHAC) { dat(khac.value); khac.focus(); } else dat(v); } }), chu ?? v)), khac);
  } else {
    let doi; const tre = e => { nhap[k] = e.target.value; clearTimeout(doi); doi = setTimeout(kiem, 250); };
    o = h(DAI.has(k) ? "textarea" : "input", { id, type: DAI.has(k) ? null : "text", autocomplete: "off", placeholder: deXuat ? "Bỏ trống thì AI đề xuất" : null, oninput: tre });
    o.value = nhap[k] ?? "";
    than = FILE.has(k) ? h("div", { class: "co-nut" }, o, nut("Chọn", async () => { const f = await goi("chon_file", { nhieu: false }); if (f?.length) { o.value = f[0]; dat(f[0]); } })) : o;
  }
  return h("div", { class: "o" }, h("div", { class: "nhan" }, o ? h("label", { for: id }, nhan) : nhan, GHI[k] && hoi(GHI[k], nhan)), than);
}
function oSource(kiem) {
  const ds = h("ul", { class: "ds-file" }), tin = h("p", { class: "mo" });
  const ve = async () => {
    thay(ds, nhap.source.map(p => h("li", {}, h("span", {}, p), nut("Bỏ", () => { nhap.source = nhap.source.filter(x => x !== p); ve(); }, "phang"))));
    ds.hidden = !nhap.source.length; kiem();
    if (!nhap.source.length) return thay(tin);
    tin.textContent = "Đang đếm file...";
    const d = await goi("dem_source", { duong_dan: nhap.source });
    if (!d) return thay(tin);
    const hong = d.khong_thay.length || !d.du_cho;
    tin.className = hong ? "loi" : "mo";
    thay(tin, d.khong_thay.length ? "Không thấy: " + d.khong_thay.join(", ") : !d.du_cho ? `Ổ chứa dự án không đủ chỗ, chỉ còn ${gb(d.trong)}` : `${d.so_file} file, ${gb(d.dung_luong)}`,
      !hong && hoi(d.cung_o ? "Source cùng ổ với dự án nên di chuyển ngay, không tốn thêm chỗ." : `Source ở ổ khác: Mebo chép sang, so khớp từng file rồi mới xóa bản cũ. Ổ đích còn ${gb(d.trong)}.`, "Cách di chuyển"));
  };
  them = moi => { nhap.source = [...new Set([...nhap.source, ...moi])]; ve(); };
  ve();
  return h("div", {}, h("div", { class: "tha", id: "tha" }, h("span", {}, "Kéo folder source vào đây"),
    nut("Chọn folder", async () => { const f = await goi("chon_folder"); if (f?.length) them(f); }), nut("Chọn file", async () => { const f = await goi("chon_file"); if (f?.length) them(f); }, "phang")), ds, tin);
}
// Thả file ra ngoài ô không được làm trang nhảy sang file đó.
for (const s of ["dragover", "drop"]) document.addEventListener(s, e => { e.preventDefault(); $("#tha")?.classList.toggle("vao", s === "dragover" && !!e.target.closest?.("#tha")); });
document.addEventListener("dragleave", () => $("#tha")?.classList.remove("vao"));

// ---------- Dự án ----------
let khoa = {}, video = null, banXem = {}, go = {}, moLop = false, am = { muc: 1, tat: false };
async function moDuAn(ten) { xem = { trang: "du_an", ten, buoc: null }; khoa = {}; video = null; banXem = {}; D = null; await taiDuAn(); }
async function taiDuAn() {
  const ten = xem.ten, d = await goi("du_an", { ten });
  if (!d || xem.ten !== ten || xem.trang !== "du_an") return;
  if (D && D.giai_doan !== d.giai_doan) xem.buoc = null;
  D = d; veDuAn();
}
// Chỉ vẽ lại phần có dữ liệu đổi, để chữ đang gõ và video đang xem không bị mất.
function neuDoi(ten, gia_tri, ve, noi = khoa) { const k = JSON.stringify(gia_tri); if (noi[ten] !== k) { noi[ten] = k; ve(); } }
const buocXem = () => xem.buoc || D.giai_doan;
// Xuất file xem bản cuối, các bước trước xem bản dựng. Máy trả về bản mới nhất trước.
const cacBan = g => { const cuoi = p => p.startsWith("Export/Final/") === (g === "G5"); return [...D.video.filter(cuoi), ...D.video.filter(p => !cuoi(p))]; };
const chonBan = p => { banXem[buocXem()] = { moi: cacBan(buocXem())[0], chon: p }; veDuAn(); };
const chuaGui = () => D.ghi_chu.filter(g => !g.da_gui).sort((a, b) => a.video.localeCompare(b.video) || a.giay - b.giay);
function veDuAn() {
  veTren();
  const lan = D.ten + JSON.stringify(D.ket_qua);
  if (go.lan !== lan) go = { lan, chon: Object.fromEntries((D.ket_qua?.cau_hoi || []).map(c => [c.id, c.lua_chon[c.de_xuat] ?? ""])), khac: {}, them: "", sua: false, sao_luu: !!D.brief.da_sao_luu };
  const g = buocXem(), hai = xem.buoc || ["cho_duyet", "xong"].includes(D.trang_thai);
  if (dangChonNhac()) veNhac();
  else if (!hai) neuDoi("man", ["giua", D.trang_thai, D.giai_doan, D.nhac.buoc, D.luot_bat_dau, D.thong_bao], veGiua);
  else {
    neuDoi("man", ["hai", g], () => { const m = khoa.man; khoa = { man: m }; thay($("#chinh"), h("div", { class: "hai" }, h("div", { id: "trai-xem" }), h("div", { id: "viec" }))); });
    const coVideo = "G3G4G5".includes(g) && D.video.length, ds = coVideo ? cacBan(g) : [];
    if (coVideo && (banXem[g]?.moi !== ds[0] || !ds.includes(banXem[g].chon))) banXem[g] = { moi: ds[0], chon: ds[0] }; // có bản mới thì chuyển sang
    if (coVideo) video = banXem[g].chon;
    if (coVideo) { neuDoi("trai", ["video", video, D.video, D.dai], veVideo); neuDoi("moc", [D.ghi_chu, video], veMoc); }
    else if (g === "G1" && D.canh.length) neuDoi("trai", ["canh", D.canh, xem.nhom, D.da_di_chuyen, D.trang_thai], veCanh);
    else neuDoi("trai", ["doc", g, D.giai_doan, D.ket_qua, D.timeline], veDoc);
    neuDoi("viec", [D.trang_thai, D.dang_hoi, g, D.ket_qua, D.ghi_chu, D.di_chuyen_du, D.bang, D.thong_bao, D.timeline, go.sua, D.video], veViec);
  }
  neuDoi("nk", D.nhat_ky, () => { const n = $("#nk"); if (!n) return; const cuoi = n.scrollTop + n.clientHeight >= n.scrollHeight - 30;
    thay(n, D.nhat_ky.length ? D.nhat_ky.map(x => h("div", {}, x)) : h("div", {}, "Chưa có gì")); if (cuoi) n.scrollTop = n.scrollHeight;
    const v = $("#viec-nay"); if (v) v.textContent = D.nhat_ky.at(-1) || "Đang mở AI"; });
  neuDoi("chat", [D.hoi_dap, D.dang_hoi, D.trang_thai], () => { if ($("#chat").open) veChat(); });
}
const nutPhu = () => h("div", { class: "phu" }, nut(`Hỏi ${CH.ai}`, moChat, "phang"), nut("Mở folder", () => goi("hien_file", { ten: D.ten }), "phang"));
function dongHo() { const e = $("#dong-ho"); if (e && D) e.textContent = phut(Date.now() / 1000 - D.luot_bat_dau); }
setInterval(dongHo, 1000);

// Đang chạy, tạm dừng, lỗi, chưa bắt đầu
function veGiua() {
  khoa.nk = null;
  const ten = D.ten, tt = D.trang_thai, nk = h("details", {}, h("summary", {}, "Xem nhật ký"), h("div", { id: "nk" }));
  const nhan = h("textarea", { "aria-label": `Nhắn ${CH.ai}`, placeholder: "Nhắn thêm nếu cần, ví dụ: source nằm ở ổ E" });
  thay($("#chinh"), h("div", { class: "giua" }, h("div", { class: "chay" }, tt === "dang_chay" ? [
    h("div", { class: "song", "aria-hidden": "true" }, Array.from({ length: 7 }, () => h("i"))),
    h("h1", {}, { goi_y: "Đang tìm nhạc", nghe: "Đang ghép nhạc để nghe thử" }[D.nhac.buoc] || DANG[D.giai_doan]), h("p", { id: "viec-nay", class: "mo" }), h("p", { id: "dong-ho", class: "mo so" }),
    h("div", { class: "hang" }, nut("Tạm dừng", () => goi("tam_dung", { ten }))), nk] : [
    h("h1", {}, tt === "moi" ? "Sẵn sàng" : TT[tt]), D.thong_bao && h("p", { class: tt === "loi" ? "loi" : "mo" }, D.thong_bao),
    tt === "loi" && nhan,
    h("div", { class: "hang" }, nut(tt === "moi" ? "Bắt đầu" : "Chạy tiếp",
      () => nhan.value.trim() ? goi("tra_loi", { ten, tra_loi: {}, them: nhan.value, duyet: false }) : goi("chay", { ten }), "chinh"),
      tt !== "moi" && D.nhac.buoc === "nghe" && nut("Chọn lại nhạc", () => goi("chua_hop", { ten })),
      D.da_di_chuyen && nut("Đưa source về chỗ cũ", duaVe), nut("Mở folder", () => goi("hien_file", { ten }), "phang")), tt !== "moi" && nk])));
  dongHo();
}
async function duaVe() {
  const v = await hop("Đưa source về chỗ cũ?", h("p", {}, "Các file trong Video raw quay lại đúng vị trí ban đầu." + (D.giai_doan !== "G1" ? " Timeline đã tạo sẽ mất liên kết với source." : "")), ["Hủy", null], ["Đưa về", true, "chinh"]);
  if (!v) return;
  const n = await goi("dua_ve", { ten: D.ten });
  if (n !== undefined) bao(`Đã đưa ${n} file về chỗ cũ`);
}

// Trái: chữ và file AI gửi
async function moFile(p) {
  if (/\.mp4$/i.test(p) && D.video.includes(p)) { $("#hop").close(); if (!"G3G4G5".includes(buocXem())) xem.buoc = "G3"; return chonBan(p); }
  if (/\.(jpg|png)$/i.test(p)) return hop(tenFile(p), h("img", { src: media(D.ten, p), alt: tenFile(p) }), ["Đóng", null]);
  if (!/\.(md|csv|txt)$/i.test(p)) return goi("hien_file", { ten: D.ten, duong_dan: p });
  const c = await goi("doc_chu", { ten: D.ten, duong_dan: p });
  if (c !== undefined) hop(tenFile(p), h("p", { class: "chu" }, gonChu(c)), ["Đóng", null]);
}
const gonChu = c => c.replace(/^#+ /gm, "").replace(/\*\*|`/g, "");
const cacFile = ds => h("div", { class: "tep" }, ds.map(p => h("button", { type: "button", onclick: () => moFile(p) },
  /\.(jpg|png)$/i.test(p) && h("img", { src: media(D.ten, p), alt: "", loading: "lazy" }), h("span", {}, tenFile(p)))));
async function veDoc() {
  const g = buocXem(), k = D.ket_qua, e = h("div", { class: "doc" });
  thay($("#trai-xem"), e);
  if (g === D.giai_doan && k) return thay(e, h("p", { class: "chu" }, k.tom_tat), k.xem.length > 0 && cacFile(k.xem));
  const f = { G0: "Project/Docs/brief.md", G1: "Project/Docs/bang.csv", G2: "Project/Docs/kiem-source.md" }[g];
  let chu = "";
  if (f) try { chu = await goiThang("doc_chu", { ten: D.ten, duong_dan: f }); } catch { /* bước này không để lại file chữ */ }
  thay(e, h("p", { class: chu ? "chu" : "mo" }, chu ? gonChu(chu) : "Bước này chưa có gì để xem."));
}

// Trái: các cảnh
const NHOM = [["chon", "Dùng"], ["du_phong", "Dự phòng"], ["loai", "Loại"], ["chua", "Chưa xếp"]];
function veCanh() {
  const co = NHOM.filter(([k]) => D.canh.some(c => c.nhom === k)), nay = co.some(([k]) => k === xem.nhom) ? xem.nhom : co[0][0];
  const loai = Object.fromEntries((D.bang?.dong || []).map(d => [tenFile(d[0]), d[1]]));
  thay($("#trai-xem"), h("div", { class: "tab", role: "tablist", "aria-label": "Nhóm cảnh" }, co.map(([k, chu]) => h("button", { type: "button", role: "tab", "aria-selected": String(k === nay),
      onclick: () => { xem.nhom = k; veDuAn(); } }, `${chu} ${D.canh.filter(c => c.nhom === k).length}`)),
      hoi("Dự phòng: dùng được khi thiếu cảnh. Loại: mờ, hỏng hoặc trùng. Mebo không xóa file nào. Bấm vào cảnh để xem lớn.", "Các nhóm cảnh"),
      D.da_di_chuyen && D.trang_thai !== "dang_chay" && nut("Đưa source về chỗ cũ", duaVe, "phang")),
    h("div", { class: "luoi" }, D.canh.filter(c => c.nhom === nay).map(c => h("button", { type: "button", class: "canh", title: c.file, onclick: () => hop(c.ten, h("div", {},
      c.anh ? h("img", { src: media(D.ten, c.anh), alt: "9 khung hình của cảnh này" }) : h("p", { class: "mo" }, "Không có ảnh cho file này."),
      h("p", { class: "mo" }, [c.file, c.giay && `${so(c.giay)} giây`, loai[c.file], c.ly_do].filter(Boolean).join(", "))), ["Đóng", null]) },
      nen(h("div", { class: "anh" }), D.ten, c.anh), h("span", {}, c.ten)))));
}

// Trái: bản dựng
function veVideo() {
  const v = h("video", { preload: "metadata", src: media(D.ten, video) }), nutVe = (id, viec, nhan) => h("button", { type: "button", id, "aria-label": nhan, title: nhan, onclick: viec });
  const phat = nutVe("nut-phat", () => v.onclick(), "Phát (phím cách)"), loa = nutVe("nut-loa", () => { am.tat = !am.tat; datAm(); }, "Tắt tiếng"), to = nutVe("nut-to", () => document.fullscreenElement ? document.exitFullscreen() : khung.requestFullscreen(), "Toàn màn hình (phím F)");
  const muc = h("input", { type: "range", min: "0", max: "1", step: "0.05", "aria-label": "Âm lượng", oninput: () => { am = { muc: +muc.value, tat: +muc.value === 0 }; datAm(); } });
  const gio = h("span", { class: "gio" }), day = h("b"), tua = h("div", { class: "tua", role: "slider", tabindex: "0", "aria-label": "Tua video", "aria-valuemin": "0" }, h("i", {}, day));
  const hang = h("div", { class: "dk-hang so" }), dk = h("div", { class: "dk" }, tua, hang), mo = h("button", { type: "button", class: "mo-dau", "aria-label": "Phát", onclick: () => v.onclick() }, hinh(VE.phat, "dac"));
  const khung = h("div", { class: "khung" }, v, mo, dk), ds = h("div", { class: "ds-canh", hidden: true, "aria-label": "Các cảnh và ghi chú" }), san = h("div", { class: "san" }, khung, ds);
  const dai = h("div", { class: "dai", id: "dai", "aria-hidden": "true" }), kim = h("div", { class: "kim" }), moc = h("div", { id: "moc" });
  const lop = h("div", { class: "lop", hidden: !moLop }), cach = () => { const co = !lop.hidden; moNut.textContent = co ? "Ẩn chữ và âm thanh" : "Hiện chữ và âm thanh"; moNut.setAttribute("aria-expanded", String(co)); };
  const moNut = h("button", { type: "button", class: "phang mo-lop", hidden: true, onclick: () => { moLop = lop.hidden; lop.hidden = !moLop; cach(); } });
  let hang_ = [], dong = [], nay = -1, henAn;

  const datAm = () => { v.volume = am.muc; v.muted = am.tat; muc.value = am.tat ? 0 : am.muc; muc.style.setProperty("--p", muc.value * 100 + "%"); thay(loa, hinh(am.tat ? VE.tat : VE.loa)); loa.title = am.tat ? "Bật tiếng" : "Tắt tiếng"; loa.ariaLabel = loa.title; };
  const veDk = () => { khung.classList.remove("ghi"); thay(hang, phat, h("div", { class: "am" }, loa, muc), gio, h("button", { type: "button", id: "nut-ghi", title: "Ghi chú tại đây (phím M)", "aria-label": "Ghi chú tại đây", onclick: ghi }, hinh(VE.ghi), h("span", {}, "Ghi chú tại đây")), to); };
  function ghi() {
    v.pause(); const giay = v.currentTime, o = h("input", { type: "text", "aria-label": "Nội dung ghi chú", placeholder: `Tại ${phut(giay)}, bạn muốn sửa gì?` });
    khung.classList.add("ghi");
    thay(hang, h("form", { onsubmit: async e => { e.preventDefault(); if (await goi("them_ghi_chu", { ten: D.ten, video, giay, loi: o.value }) !== undefined) veDk(); } }, o,
      h("button", { class: "chinh" }, "Lưu"), h("button", { type: "button", onclick: veDk }, "Bỏ")));
    o.onkeydown = e => { if (e.key === "Escape") { e.stopPropagation(); veDk(); } }; o.focus();
  }
  // Đang phát mà chuột đứng yên thì thanh điều khiển tự ẩn
  const hien = () => { khung.classList.remove("an"); clearTimeout(henAn); if (!v.paused) henAn = setTimeout(() => khung.classList.add("an"), 2500); };
  khung.onpointermove = khung.onfocusin = hien; khung.onpointerleave = () => { if (!v.paused) khung.classList.add("an"); };
  khung.onfullscreenchange = () => { const co = !!document.fullscreenElement; goi("toan_man_hinh", { bat: co }); thay(to, hinh(co ? VE.nho : VE.to)); to.title = to.ariaLabel = co ? "Thoát toàn màn hình (phím F)" : "Toàn màn hình (phím F)"; xep(); };

  const nhip = () => {
    const n = v.duration || 0, t = v.currentTime, p = n ? t / n * 100 + "%" : "0%";
    gio.textContent = `${phut(t)} / ${phut(n)}`; day.style.width = kim.style.left = p; tua.setAttribute("aria-valuenow", String(Math.round(t))); tua.setAttribute("aria-valuetext", phut(t));
    const i = hang_.findIndex(c => t >= c.dau - .01 && t < c.dau + c.dai - .01);
    if (i !== nay) { dong[nay]?.parentNode.classList.remove("nay"); nay = i; const e = dong[i]?.parentNode; if (e) { e.classList.add("nay"); if (!ds.matches(":hover")) ds.scrollTo({ top: e.offsetTop - ds.clientHeight / 2 + e.offsetHeight / 2, behavior: v.paused ? "smooth" : "auto" }); } }
    if (!v.paused && v.isConnected) requestAnimationFrame(nhip);
  };
  v.onclick = () => v.paused ? v.play().catch(() => {}) : v.pause();
  v.ondblclick = () => to.click();
  const veNut = () => { thay(phat, hinh(v.paused ? VE.phat : VE.dung, v.paused ? "dac" : "dam")); phat.title = phat.ariaLabel = v.paused ? "Phát (phím cách)" : "Dừng (phím cách)"; hien(); };
  v.onplay = () => { mo.hidden = true; veNut(); nhip(); }; v.onpause = veNut; v.onseeked = nhip;
  v.onerror = () => bao("Không phát được video này. Bấm Mở folder để xem bằng trình phát khác.", true);

  // Khung ôm sát video. Còn chỗ trống bên cạnh thì đặt danh sách cảnh vào đó.
  const xep = () => {
    const W = san.clientWidth, H = san.clientHeight, r = v.videoWidth ? v.videoWidth / v.videoHeight : 16 / 9, can = 240;
    if (!W || !H) return;
    let w = Math.min(W, H * r); const co = ds.childElementCount > 0 && (W - w >= can || (r < 1 && W >= can + 200));
    if (co) w = Math.min(w, W - can);
    khung.style.width = Math.floor(w) + "px"; khung.style.height = Math.floor(w / r) + "px"; ds.hidden = !co; ds.style.height = Math.floor(w / r) + "px";
  };
  new ResizeObserver(xep).observe(san);
  v.xepGhiChu = () => { // cảnh và ghi chú nằm chung một danh sách theo thời gian
    const cuon = ds.scrollTop, gc = chuaGui().map((g, i) => ({ g, i, dau: g.giay })).filter(x => x.g.video === video);
    const canh = hang_.map((c, i) => ({ dau: c.dau, e: h("button", { type: "button", class: "d-canh" + (i === nay ? " nay" : ""), title: c.ten, onclick: () => { v.currentTime = c.dau + .02; nhip(); } }, dong[i], h("span", {}, c.ten), h("small", { class: "so" }, phut(c.dau))) }));
    const nhan = gc.map(x => ({ dau: x.dau + .001, e: h("button", { type: "button", class: "d-ghi", onclick: () => toiGiay(x.g) }, h("span", { class: "sohieu" }, String(x.i + 1)), h("span", {}, x.g.loi), h("small", { class: "so" }, phut(x.dau))) }));
    thay(ds, [...canh, ...nhan].sort((a, b) => a.dau - b.dau).map(x => x.e)); ds.scrollTop = cuon; xep();
  };
  v.onloadedmetadata = () => {
    const n = v.duration, d = D.dai; tua.setAttribute("aria-valuemax", String(Math.round(n)));
    if (d && Math.abs(d.dai - n) <= Math.max(1, n * .03)) { // plan.csv không phải của bản này thì chỉ hiện thanh trơn
      const dat = (e, c) => { e.style.left = c.dau / n * 100 + "%"; e.style.width = c.dai / n * 100 + "%"; e.title = c.ten; return e; };
      const khuc = d.lop.V1.map(c => nen(dat(h("div", { class: "khuc" }), c), D.ten, c.anh));
      hang_ = d.lop.V1; dong = hang_.map(c => nen(h("div", { class: "anh" }), D.ten, c.anh));
      dai.prepend(...khuc); layHinh(v.src, khuc, d.lop.V1, dong);
      const khac = Object.entries(d.lop).filter(([k]) => k !== "V1");
      thay(lop, khac.map(([, ds]) => h("div", {}, ds.map(c => dat(h("span", {}, c.ten), c))))); moNut.hidden = !khac.length; cach();
    }
    veMoc(); xep(); nhip();
  };
  const keo = o => {
    const toi = e => { const r = o.getBoundingClientRect(); if (v.duration) { v.currentTime = Math.min(1, Math.max(0, (e.clientX - r.left) / r.width)) * v.duration; nhip(); } };
    o.onpointerdown = e => { if (e.target.closest(".sohieu")) return; o.setPointerCapture(e.pointerId); toi(e); o.onpointermove = toi; };
    o.onpointerup = o.onpointercancel = () => (o.onpointermove = null);
  };
  keo(dai); keo(tua); dai.append(kim, moc); thay(to, hinh(VE.to)); veDk(); datAm(); veNut(); khoa.moc = null;
  const ban = cacBan(buocXem());
  thay($("#trai-xem"), ban.length > 1 && h("select", { class: "ban", "aria-label": "Chọn bản để xem", onchange: e => chonBan(e.target.value) },
    ban.map((p, i) => h("option", { value: p, selected: p === video }, (p.startsWith("Export/Final/") ? "Bản cuối: " : "Bản dựng: ") + tenFile(p) + (i ? "" : " (mới nhất)")))), san, dai, lop, moNut);
}
// Cảnh không ghép được ảnh quét (AI đã đổi tên clip) thì lấy hình ngay từ bản xem thử.
async function layHinh(src, khuc, ds, dong) {
  const thieu = ds.map((c, i) => [c, khuc[i], dong[i]]).filter(([c]) => !c.anh);
  if (!thieu.length) return;
  const v = h("video", { preload: "auto", src }), cho = ten => new Promise((xong, hong) => { v.addEventListener(ten, xong, { once: true }); setTimeout(hong, 8000); });
  v.muted = true;
  try {
    if (v.readyState < 1) await cho("loadedmetadata");
    for (const [c, e, o] of thieu) {
      if (!e.isConnected) break;
      const den = cho("seeked"); v.currentTime = Math.min(c.dau + c.dai / 2, v.duration - .05); await den;
      const a = h("canvas", { "aria-hidden": "true" }); a.height = 92; a.width = Math.max(1, Math.round(92 * v.videoWidth / v.videoHeight));
      a.getContext("2d").drawImage(v, 0, 0, a.width, a.height); e.append(a);
      const nho = a.cloneNode(); nho.getContext("2d").drawImage(a, 0, 0); o.append(nho);
      for (let i = Math.min(12, Math.ceil(e.clientWidth / (a.width / 2))); i > 1; i--) { const b = a.cloneNode(); b.getContext("2d").drawImage(a, 0, 0); e.append(b); }
    }
  } catch { /* không lấy được hình thì ô để trơn, vẫn dùng được */ }
  v.removeAttribute("src"); v.load();
}
function toiGiay(g) { if (g.video !== video && D.video.includes(g.video)) chonBan(g.video); const v = $("video"); if (!v) return;
  const dat = () => (v.currentTime = g.giay); v.readyState ? dat() : v.addEventListener("loadedmetadata", dat, { once: true }); }
function veMoc() {
  const v = $("video"), m = $("#moc"); if (!m || !v?.duration) return;
  v.xepGhiChu?.();
  thay(m, chuaGui().map((g, i) => { if (g.video !== video) return null; const e = h("button", { type: "button", class: "sohieu", title: g.loi, "aria-label": `Ghi chú ${i + 1}: ${g.loi}`, onclick: () => toiGiay(g) }, String(i + 1)); e.style.left = g.giay / v.duration * 100 + "%"; return e; }));
}
document.addEventListener("keydown", e => {
  const v = $("video"); if (!v || e.ctrlKey || e.altKey || e.metaKey || $("dialog[open]") || e.target.closest?.("input:not([type=range]), textarea, select") || (e.target.type === "range" && e.key.startsWith("Arrow"))) return;
  if (e.key === " " && e.target.closest?.("button, summary")) return;
  const nhay = { ArrowLeft: -1, ArrowRight: 1, j: -5, l: 5 }[e.key];
  if (e.key === " " || e.key === "k") v.onclick(); else if (nhay && v.duration) v.currentTime = Math.min(v.duration, Math.max(0, v.currentTime + nhay));
  else if (e.key === "m") $("#nut-ghi")?.click(); else if (e.key === "f") $("#nut-to")?.click(); else return;
  e.preventDefault();
});

// Phải: việc của bạn
function veViec() {
  const g = buocXem(), k = D.ket_qua, xong = D.trang_thai === "xong", ds = chuaGui(), chan = D.dang_hoi;
  const cot = (...x) => thay($("#viec"), ...x);
  const video_ = "G3G4G5".includes(g);
  const ghiChu = ds.length > 0 && h("div", {}, h("h2", {}, "Ghi chú của bạn"), h("ul", { class: "gc" }, ds.map((x, i) => h("li", {}, h("span", { class: "sohieu" }, String(i + 1)),
    h("button", { type: "button", class: "toi", title: `Tới ${phut(x.giay)}`, onclick: () => toiGiay(x) }, x.loi), h("button", { type: "button", class: "bo", "aria-label": "Xóa ghi chú " + (i + 1), title: "Xóa", onclick: () => goi("xoa_ghi_chu", { ten: D.ten, id: x.id }) }, "×")))));
  const traLoi = () => Object.fromEntries(Object.entries(go.chon).filter(([, v]) => v.trim()));
  const guiGhi = () => Object.assign(nut(`Sửa theo ${ds.length} ghi chú`, async () => { if (await goi("gui_ghi_chu", { ten: D.ten, tra_loi: xong ? {} : traLoi(), them: go.them }) !== undefined) go = {}; }, "chinh"), { disabled: chan || !["cho_duyet", "xong"].includes(D.trang_thai) });
  const timeline = D.timeline.length > 0 && nut("Mở timeline", () => D.timeline.length === 1 ? goi("hien_file", { ten: D.ten, duong_dan: D.timeline[0] }) : hop("Timeline", cacFile(D.timeline), ["Đóng", null]), "phang");

  if (xem.buoc && !(xong && g === "G5") && !(D.trang_thai === "cho_duyet" && video_ && "G3G4G5".includes(D.giai_doan)))
    return cot(h("div", { class: "than" }, h("h1", {}, BUOC[g]), h("p", { class: "mo" }, "Bạn đang xem lại bước đã xong."), video_ && ghiChu),
      h("div", { class: "nut" }, h("button", { type: "button", class: "chinh", onclick: () => { xem.buoc = null; khoa = {}; veDuAn(); } }, "Về việc hiện tại"), g === "G3" && nutLamLai()), nutPhu());
  if (xong) return cot(h("div", { class: "than" }, h("h1", {}, "Đã xong", hoi("Bản cuối nằm trong Export/Final. Muốn sửa thêm thì bấm Ghi chú tại đây dưới video.")), ghiChu),
    h("div", { class: "nut" }, ds.length > 0 && guiGhi(), nut("Mở bản cuối", () => goi("hien_file", { ten: D.ten, duong_dan: "Export/Final" }), ds.length ? "" : "chinh")), h("div", { class: "phu" }, timeline, [...nutPhu().childNodes]));

  const g1 = D.giai_doan === "G1", canDi = g1 && !D.di_chuyen_du, b = D.bang, bangHong = canDi && (!b || b.loi || b.ngoai.length > 0);
  const xongGui = r => { if (r !== undefined) go = {}; return r; }; // gửi được rồi thì bỏ nháp cũ
  const gui = async duyet => xongGui(await goi("tra_loi", { ten: D.ten, tra_loi: traLoi(), them: go.them, duyet }));
  const duyet = async () => {
    if (canDi) {
      const chua = !D.brief.da_sao_luu;
      if (!await hop(`Di chuyển ${b.dong.length} file vào dự án?`, h("p", { class: go.sao_luu ? "" : "loi" }, go.sao_luu ? "Tên file giữ nguyên. Bạn đưa về chỗ cũ được sau này." : "Bạn chưa đánh dấu là đã sao lưu. Nên chép source sang ổ khác trước."),
        ["Hủy", null], [go.sao_luu ? "Di chuyển" : "Vẫn di chuyển", true, "chinh"])) return;
      bao("Đang di chuyển source...");
      const n = await goi("duyet_source", { ten: D.ten, xac_nhan: chua });
      if (n === undefined) return;
      bao(`Đã di chuyển ${n} file vào dự án`);
    }
    await gui(true);
  };
  const cauHoi = k.cau_hoi.map((c, n) => {
    const khac = h("input", { type: "text", "aria-label": "Câu trả lời của bạn", placeholder: "Câu trả lời của bạn", hidden: c.lua_chon.length > 0 && !go.khac[c.id], oninput: e => (go.chon[c.id] = e.target.value) });
    if (!c.lua_chon.includes(go.chon[c.id])) khac.value = go.chon[c.id];
    const o = (v, chu, dau, chon) => h("label", { class: "lc" + (dau ? " de-xuat" : "") }, h("input", { type: "radio", name: "c" + n, checked: chon, onchange: () => { go.khac[c.id] = v === KHAC; go.chon[c.id] = v === KHAC ? khac.value : v; khac.hidden = v !== KHAC; if (v === KHAC) khac.focus(); } }), h("span", {}, chu, dau && h("small", {}, hinh(THICH, "thich"), dau)));
    return h("fieldset", {}, h("legend", {}, coLink(c.hoi), c.ly_do && hoi(c.ly_do, "Vì sao")), c.lua_chon.map((v, i) => o(v, v, i === c.de_xuat && `${CH.ai} đề xuất`, !go.khac[c.id] && go.chon[c.id] === v)),
      c.lua_chon.length > 0 && o(KHAC, "Khác", null, !!go.khac[c.id]), khac);
  });
  const nhan = h("textarea", { "aria-label": "Lời nhắn", placeholder: "Bạn muốn sửa gì?", oninput: e => (go.them = e.target.value) });
  nhan.value = go.them;
  const dat = v => { go.sua = v; veDuAn(); if (v) $("#viec textarea")?.focus(); };
  const conDoc = g1 || video_; // các bước khác đã hiện trọn lời AI ở bên trái
  const khoaNut = (e, dk) => Object.assign(e, { disabled: !!dk || chan });
  cot(h("div", { class: "than" }, h("h1", {}, XEM[D.giai_doan], g1 && hoi("Lướt qua các nhóm. Cảnh nào xếp sai thì bấm Yêu cầu sửa và nói với AI.", "Cần làm gì")),
      D.thong_bao && h("p", { class: "loi" }, D.thong_bao),
      conDoc && k.tom_tat && h("div", {}, h("p", { class: "tat" }, coLink(k.tom_tat)), h("div", { class: "phu" }, h("button", { type: "button", class: "phang", onclick: () => hop("Lời AI", h("div", {}, h("p", { class: "chu" }, k.tom_tat), k.xem.length > 0 && cacFile(k.xem)), ["Đóng", null]) }, k.xem.length ? `Đọc hết và xem ${k.xem.length} file` : "Đọc hết"))),
      cauHoi,
      canDi && b?.loi && h("p", { class: "loi" }, b.loi),
      canDi && b?.ngoai?.length > 0 && h("p", { class: "loi" }, "Bảng phân loại có file ngoài source đã khai: " + b.ngoai.map(tenFile).join(", ") + ". Hãy yêu cầu AI sửa."),
      canDi && b?.bo_sot?.length > 0 && h("p", { class: "mo" }, `${b.bo_sot.length} file sẽ ở lại chỗ cũ`, hoi("AI không đưa các file này vào bảng: " + b.bo_sot.slice(0, 12).map(tenFile).join(", ") + (b.bo_sot.length > 12 ? "..." : ""), "File ở lại")),
      canDi && !bangHong && h("label", { class: "lc" }, h("input", { type: "checkbox", checked: go.sao_luu, onchange: e => (go.sao_luu = e.target.checked) }), h("span", {}, "Tôi đã sao lưu source"),
        hoi(`Khi bạn duyệt, Mebo di chuyển ${b.dong.length} file vào folder dự án. Nên có một bản sao ở ổ khác trước.`, "Sao lưu")),
      k.thieu_file.length > 0 && h("p", { class: "mo" }, `AI nhắc tới ${k.thieu_file.length} file không có thật`, hoi(k.thieu_file.join(", "), "File nào")),
      ghiChu, go.sua && nhan),
    h("div", { class: "nut" }, go.sua ? [khoaNut(nut("Gửi yêu cầu sửa", () => gui(false), "chinh")), khoaNut(nut("Duyệt kèm lời nhắn", duyet), bangHong), h("button", { type: "button", class: "phang", onclick: () => dat(false) }, "Bỏ")]
      : ds.length ? [guiGhi(), khoaNut(nut("Duyệt, không sửa", duyet), bangHong)]
      : [khoaNut(nut(DUYET[D.giai_doan], duyet, "chinh"), bangHong), khoaNut(h("button", { type: "button", onclick: () => dat(true) }, "Yêu cầu sửa")), g === "G3" && nutLamLai()]),
    h("div", { class: "phu" }, timeline, [...nutPhu().childNodes]));
}

// ---------- Hỏi AI ----------
function moChat() { veChat(); $("#chat").showModal(); const t = $("#chat .tin"); t.scrollTop = t.scrollHeight; $("#chat textarea").focus(); }
function veChat() {
  const d = $("#chat"), o = h("textarea", { "aria-label": "Câu hỏi", placeholder: "Hỏi về dự án này" }), ban = D.dang_hoi || D.trang_thai === "dang_chay";
  o.value = $("textarea", d)?.value ?? "";
  thay(d, h("h2", {}, `Hỏi ${CH.ai}`, hoi("AI chỉ trả lời, không sửa file. Muốn sửa thì dùng Ghi chú hoặc Yêu cầu sửa.")),
    h("div", { class: "tin" }, D.hoi_dap.map(x => h("div", { class: x.ai }, x.chu)), D.dang_hoi && h("p", { class: "mo" }, "Đang trả lời...")), o,
    h("div", { class: "hang" }, h("button", { type: "button", onclick: () => d.close() }, "Đóng"),
      Object.assign(nut("Gửi", async () => { const c = o.value; if (await goi("hoi", { ten: D.ten, chu: c }) !== undefined) { const m = $("textarea", d); if (m) m.value = ""; } }, "chinh"), { disabled: ban })));
  const t = $(".tin", d); t.scrollTop = t.scrollHeight;
}

// ---------- Cài đặt ----------
const CHON_AI = [
  ["bo_may", "AI", [["claude", "Claude Code"], ["antigravity", "Gemini, thử nghiệm"]], "Ảnh trích từ source được gửi tới hãng AI bạn chọn. Với Gemini API key loại miễn phí, Google có thể dùng và cho người đọc dữ liệu đó: đừng dùng với hình người thật."],
  ["che_do", "Chế độ", [["tiet_kiem", "Tiết kiệm token"], ["chat_luong", "Chất lượng cao nhất"]], "Tiết kiệm: model nhẹ cho các bước nhẹ, model mạnh cho dựng và màu. Chất lượng cao nhất: model mạnh cho mọi bước."],
];
const DUONG = [["thu_vien", "Thư viện", true, "Folder nhạc, font, SFX dùng chung."], ["skill", "Quy trình dựng", true], ["claude", "Claude Code", false, "Để trống thì tự tìm."], ["agy", "Antigravity CLI", false, "Để trống thì tự tìm."],
  ["agy_nhe", "Gemini bước nhẹ", false, "Tên model Gemini. Để trống thì Antigravity tự chọn."], ["agy_nang", "Gemini bước nặng", false, "Tên model Gemini cho dựng và màu. Để trống thì Antigravity tự chọn."], ["ffmpeg", "FFmpeg"], ["python", "Python"]];
const dauTrang = (chu, ve) => h("div", { class: "dau-trang" }, h("button", { type: "button", class: "tron", id: "lui", "aria-label": "Quay lại", title: "Quay lại (Esc)", onclick: ve }, hinh(VE.lui)), h("h1", {}, chu));
document.addEventListener("keydown", e => { if (e.key === "Escape" && !$("dialog[open]")) $("#lui")?.click(); });
async function trangCaiDat() {
  const ve = xem.trang === "cai_dat" ? xem.ve : xem.trang === "du_an" ? moDuAn.bind(null, xem.ten) : xem.trang === "moi" ? trangMoi : trangDau;
  xem = { trang: "cai_dat", ve }; D = null; veTren();
  const o = {}, kq = h("div", {}, h("p", { class: "mo" }, "Đang kiểm tra máy..."));
  const kiem = async () => { const d = await goi("kiem_tra_may"); if (!d) return thay(kq);
    const hong = d.filter(x => !x.dat);
    thay(kq, h("p", { class: hong.length ? "loi" : "mo" }, hong.length ? `Thiếu ${hong.length} thứ` : "Máy đã sẵn sàng", !hong.length && hoi(d.map(x => `${x.ten}: ${x.chi_tiet}`).join("\n"), "Chi tiết")),
      hong.length > 0 && h("ul", { class: "may" }, hong.map(x => h("li", {}, h("span", { class: "loi", "aria-hidden": "true" }, "×"), h("span", {}, x.ten), h("small", { class: "mo" }, x.chi_tiet))))); };
  const dong = ([k, n, folder, ghi]) => { o[k] = h("input", { type: "text", id: "cd-" + k }); o[k].value = CH.cd[k];
    return h("div", { class: "o" }, h("div", { class: "nhan" }, h("label", { for: "cd-" + k }, n), ghi && hoi(ghi, n)), h("div", { class: "co-nut" }, o[k], folder && nut("Chọn", async () => { const r = await goi("chon_folder"); if (r?.length) o[k].value = r[0]; }))); };
  thay($("#chinh"), h("div", { class: "giua" }, h("div", { class: "form" }, dauTrang("Cài đặt", ve), kq,
    CHON_AI.map(([k, n, ds, ghi]) => { o[k] = h("select", { id: "cd-" + k }, ds.map(([v, c]) => h("option", { value: v }, c))); o[k].value = CH.cd[k];
      return h("div", { class: "o" }, h("div", { class: "nhan" }, h("label", { for: "cd-" + k }, n), hoi(ghi, n)), o[k]); }),
    dong(["goc", "Folder dự án", true, "Nơi Mebo tạo folder cho từng dự án."]),
    h("details", {}, h("summary", {}, "Đường dẫn khác"), h("div", {}, DUONG.map(dong))),
    nut("Lưu", async () => { if (await goi("luu_cai_dat", { cd: Object.fromEntries(Object.entries(o).map(([k, e]) => [k, e.value])) }) !== undefined) { CH = await goi("cau_hinh"); bao("Đã lưu"); kiem(); } }, "chinh"),
    h("div", { class: "phien mo" }, `Mebo ${CH.phien}`, hoi("Mebo tự cập nhật khi mở, và chỉ tải mã của app. Dự án, source, cài đặt và hồ sơ nằm trên máy này; Mebo không đồng bộ chúng với máy nào khác.", "Cập nhật và dữ liệu"),
      Object.assign(nut(hinh(VE.moi), async e => { const n = e.currentTarget; n.classList.add("quay"); try { if (!(await Promise.all([capNhat(), new Promise(r => setTimeout(r, 700))]))[0]) bao("Không thấy bản nào mới hơn"); } finally { n.classList.remove("quay"); } }, "tron"), { title: "Kiểm tra bản mới", ariaLabel: "Kiểm tra bản mới" })))));
  kiem();
}

// ---------- Cập nhật ----------
let daTai = null;
async function capNhat() { // tải sẵn bản mới rồi mời mở lại; trả về true nếu có bản mới
  const n = $("#nut-ban-moi");
  if (!daTai) {
    const moi = await goiThang("ban_moi").catch(() => null);
    if (!moi) return false;
    n.hidden = false; n.disabled = true; n.textContent = `Đang tải bản ${moi}`;
    try { daTai = await goiThang("cap_nhat"); } catch (e) {
      n.disabled = false; n.textContent = `Có bản mới ${moi}`; n.title = e.message;
      n.onclick = async () => { await capNhat(); if (!daTai) bao(n.title, true); };
      return true;
    }
    n.disabled = false; n.title = ""; n.textContent = `Mở lại để dùng bản ${daTai}`; n.onclick = moiMoLai;
  }
  if (!$("dialog[open]") && !["INPUT", "TEXTAREA"].includes(document.activeElement?.tagName)) moiMoLai(); // không chen ngang khi đang gõ
  return true;
}
async function moiMoLai() {
  if (await hop(`Đã tải xong Mebo ${daTai}`, h("p", {}, `Máy bạn đang chạy bản ${CH.phien}. Mở lại để dùng bản mới. Dự án và cài đặt giữ nguyên.`), ["Để sau", null], ["Mở lại ngay", true, "chinh"])) goi("mo_lai");
}

// ---------- Tin từ app ----------
async function hoiDong() {
  if (dangChep) { if (await hop("Đang chép dự án", h("p", {}, "Thoát bây giờ thì bản chép dở bị bỏ. Dự án gốc vẫn còn nguyên."), ["Quay lại", null], ["Bỏ chép và thoát", true, "chinh"])) goi("dong_app", { kieu: "thoat" }); return; }
  const v = await hop(`${CH.ai} đang làm việc`, h("p", {}, "Tạm dừng thì lần sau vẫn làm tiếp được."), ["Quay lại", null], ["Thu nhỏ, cứ chạy", "thu_nho"], ["Tạm dừng và thoát", "thoat", "chinh"]);
  if (v) goi("dong_app", { kieu: v });
}
async function nghe() {
  let v = -1;
  for (;;) {
    try {
      const d = await goiThang("cho_doi", { v });
      const doi = d.v !== v; v = d.v; dangChay = d.dang_chay; hanMuc = d.han_muc; dangChep = d.chep; veTren(); veChep();
      for (const t of d.tin) { if (t.loai === "tha_file" && xem.trang === "moi") them(t.du_lieu); else if (t.loai === "tha_file" && xem.trang === "du_an" && $("#tha") && !$("dialog[open]")) themNhac(t.du_lieu); if (t.loai === "hoi_dong") hoiDong(); }
      if (doi) { if (xem.trang === "du_an") await taiDuAn(); else if (xem.trang === "dau") await veDanhSach(); }
      await new Promise(r => setTimeout(r, 300)); // gộp các thay đổi dồn dập
    } catch { await new Promise(r => setTimeout(r, 2000)); }
  }
}
(async () => {
  CH = await goi("cau_hinh");
  if (!CH) return;
  $("#hieu").onclick = trangDau; $("#nut-cai-dat").onclick = trangCaiDat;
  await trangDau(); nghe();
  const t = await goiThang("tin_ban").catch(() => null);
  if (t) {
    await hop(`Mebo ${t.phien}`, h("div", { class: "moi" }, h("p", { class: "mo" }, t.tu ? `Đã cập nhật từ bản ${t.tu}` : "Có gì mới"), h("ul", {}, t.moi.map(x => h("li", {}, x)))), ["Bắt đầu dùng", null, "chinh"]);
    goiThang("da_xem_ban").catch(() => {});
  }
  capNhat(); setInterval(capNhat, 3 * 3600e3);
})();
