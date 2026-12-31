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
const oBao = $("#bao");
const lopTren = () => [...document.querySelectorAll("dialog[open]")].at(-1) || document.body; // hộp thoại nằm trên mọi thứ khác
function bao(chu, loi = false) {
  const b = oBao; lopTren().append(b);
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
  await KHO.hang; // lựa chọn vừa bấm phải tới nơi trước
  const con = nenHoiHan(hanMuc, CH?.cd.bo_may, ham, ts || {}, D);
  if (con !== null && !(await hop(`${TEN_AI[CH.cd.bo_may][1]} chỉ còn ${con}%`, h("p", {}, `${uocCho(ham, ts || {}, D)?.so ? chuUoc({ ...D.uoc, goi: "" }, {}).chu.replace("Bước sau", "Bước này") + "," : "Bước này tốn nhiều hạn mức"} nên có thể dừng giữa chừng. Phần đã làm vẫn được giữ${gioNap(hanMuc).replace(", ", ". Hạn mức ")}.`), ["Để sau", null], ["Chạy luôn", "chay", "chinh"]))) return undefined;
  try { return (await goiThang(ham, ts)) ?? null; } catch (e) { bao(e.message, true); return undefined; }
}
// Nút chạy việc lâu: khóa trong lúc chờ để không bấm hai lần.
const nut = (chu, viec, lop = "") => h("button", { type: "button", class: lop, onclick: async e => {
  const n = e.currentTarget; n.disabled = true;
  try { await viec(e); } finally { n.disabled = false; }
} }, chu);

const TT = { nhap: "Đang soạn", moi: "Chưa bắt đầu", dang_chay: "Đang chạy", cho_duyet: "Cần bạn duyệt", tam_dung: "Tạm dừng", loi: "Có lỗi", xong: "Đã xong" };
const BUOC = { G0: "Kịch bản", G1: "Phân loại", G2: "Phân tích", G3: "Dựng phim", G4: "Chỉnh màu", G5: "Xuất file" };
const HINH = { G0: "M6 3h9l4 4v14H6zM9 12h7M9 16h5", G1: "M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z", G2: "M10.5 4a6.5 6.5 0 1 0 0 13a6.5 6.5 0 0 0 0-13zM15.5 15.5L21 21",
  G3: "M3 6h10v4H3zM11 14h10v4H11zM12 2v20", G4: "M12 3s6.5 7 6.5 11.5a6.5 6.5 0 0 1-13 0C5.5 10 12 3 12 3z", G5: "M12 15V3M7 8l5-5l5 5M4 15v6h16v-6" };
const VE = { mic: "M12 3.500a3 3 0 0 1 3 3v5a3 3 0 0 1-6 0v-5a3 3 0 0 1 3-3zM6 11a6 6 0 0 0 12 0M12 17v3.500", phat: "M7 4.5v15l12.5-7.5z", dung: "M8.5 5v14M15.5 5v14", loa: "M4 9.5v5h3.5L12 18.5v-13L7.500 9.5zM15.500 9a4.200 4.200 0 0 1 0 6M18 6.500a7.800 7.800 0 0 1 0 11", tat: "M4 9.5v5h3.5L12 18.500v-13L7.500 9.500zM16 9.500l5 5M21 9.500l-5 5",
  to: "M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5", nho: "M9 4v5H4M20 9h-5V4M15 20v-5h5M4 15h5v5", ghi: "M4 5h16v11H10l-5 4v-4H4z", luu: "M5 4h11l3 3v13H5zM8 4v5h7V4M8 20v-6h8v6", vao: "M3 6h6l2 2h10v11H3zM12 11v5M9.500 13.500L12 16l2.500-2.500",
  lop: "M12 3l9 5l-9 5l-9-5zM4 12.500l8 4.500l8-4.500M4 16.500l8 4.500l8-4.500", nhac: "M9 18V6l10-2v12M9 18a2.500 2.500 0 1 1-5 0a2.500 2.500 0 0 1 5 0zM19 16a2.500 2.500 0 1 1-5 0a2.500 2.500 0 0 1 5 0z", ai: "M12 3l2.200 6.800L21 12l-6.800 2.200L12 21l-2.200-6.800L3 12l6.800-2.200z",
  mo: "M13 4h7v7M20 4l-9 9M18 14v6H4V6h6", folder: "M3 6h6l2 2h10v11H3z", but: "M4 20l1-4L16.500 4.500l3 3L8 19zM14 7l3 3", ve: "M9 14l-5-5l5-5M4 9h10a6 6 0 0 1 0 12h-3",
  xuat: "M12 15V4M7.5 8.5L12 4l4.500 4.500M5 13v7h14v-7", rac: "M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 11v5M14 11v5", copy: "M9 9h11v11H9zM5 15H4V4h11v1", lui: "M15 5l-7 7l7 7", moi: "M20 11a8 8 0 0 0-14.300-4L3.500 9.500M3.500 4.500v5h5M4 13a8 8 0 0 0 14.300 4l2.200-2.500M20.500 19.500v-5h-5" };
const THICH = "M7 10v11H3V10zM9 21h8.5a2 2 0 0 0 2-1.6l1.4-7A2 2 0 0 0 18.9 10H14l.8-4.2A2.3 2.3 0 0 0 12.6 3L9 10z";
const DANG = { G0: "Đang đọc brief", G1: "Đang phân loại source", G2: "Đang phân tích cảnh", G3: "Đang dựng", G4: "Đang chỉnh màu", G5: "Đang xuất video" };
const XEM = { G0: "Xem lại kế hoạch", G1: "Xem lại phân loại", G2: "Xem phân tích", G3: "Xem bản dựng", G4: "Xem màu", G5: "Xem bản cuối" };
const DUYET = { G0: "Duyệt kế hoạch", G1: "Duyệt phân loại", G2: "Duyệt, bắt đầu dựng", G3: "Duyệt bản cắt", G4: "Duyệt phim", G5: "Duyệt bản cuối" };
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
      h("div", { class: "hang" }, nutBam.filter(Boolean).map(([chu, v, lop]) => h("button", { type: "button", class: lop || "", onclick: () => dong(v) }, chu))));
    if (d.open) d.close();
    d.showModal();
  });
}

// ---------- Thanh trên ----------
const giu = {}; // những phần không vẽ lại khi đổi mục
let truot = false; // chỉ trượt khi người dùng bấm; đổi dự án hay đổi cỡ cửa sổ thì nằm đúng chỗ ngay
function datO() { // ô sáng ở mục đang xem
  const o = $("#buoc .o-sang"), n = $("#buoc [aria-pressed=true]"); if (!o) return;
  o.hidden = !n; if (!n) return;
  o.classList.toggle("truot", truot); truot = false;
  o.classList.toggle("lai", !n.classList.contains("dang"));
  o.style.width = n.offsetWidth + "px"; o.style.height = n.offsetHeight + "px"; o.style.transform = `translate(${n.offsetLeft}px, ${n.offsetTop}px)`;
}
new ResizeObserver(datO).observe($("#buoc"));
const NAC = ["G0", "G1", "G2", "G3", "G5"], nac = g => g === "G4" ? "G3" : g; // trên màn hình, cắt và màu là một bước Dựng phim
function veTren() {
  if (TD && !dangTl()) dongDung();
  const da = xem.trang === "du_an" && D, moi = xem.trang === "moi";
  $("#ten").textContent = da ? D.brief.ten || D.ten : ""; $("#ten").title = da ? D.ten : "";
  const i = da ? NAC.indexOf(nac(D.giai_doan)) : moi ? 0 : -1, dang = da ? nac(buocXem()) : "G0", xong = da && D.trang_thai === "xong";
  $("#buoc").hidden = !da && !moi; $("#nut-du-an").hidden = xem.trang === "dau";
  neuDoi("tren", [moi, da && [i, xong, dang, D.trang_thai, D.giai_doan, coXuat()]], () => { // chỉ vẽ lại khi đổi mục, để ô sáng trượt được
    const o = $("#buoc .o-sang") || h("i", { class: "o-sang" });
    thay($("#buoc"), da || moi ? [o, NAC.map((g, n) => {
      const chu = g === "G3" && i === 3 && D.trang_thai === "dang_chay" && !D.dang_hoi ? D.giai_doan === "G4" ? "Đang chỉnh màu" : "Đang cắt" : BUOC[g], qua = xong || n < i || g === "G5" && coXuat();
      return h("button", { type: "button", class: qua ? "xong" : n === i ? "dang" : "", disabled: !qua && n !== i, "aria-current": n === i ? "step" : null,
        "aria-pressed": qua || n === i ? String(dang === g) : null, title: g === "G5" && qua ? "Xuất phim" : qua ? "Xem lại mục này" : n === i ? null : "Chưa tới mục này", onclick: () => { if (moi) return; truot = true; xem.buoc = n === i && !xong ? null : g; khoa = {}; veDuAn(); } }, hinh(HINH[g]), h("span", {}, chu), n === i && da && D.trang_thai === "dang_chay" && h("b", { id: "phan-buoc", class: "so" }), qua && g !== "G5" && hinh("M5 12.5l4.5 4.5L19 7", "tich"));
    })] : []);
    datO();
  }, giu);
  const ban = da && (D.trang_thai === "dang_chay" || D.dang_hoi || !!dangChep);
  neuDoi("luu", [da && D.ten, ban], () => thay($("#luu"), da && [h("button", { type: "button", class: "co-hinh", id: "nut-luu", disabled: ban, title: ban ? "Chờ việc đang chạy xong" : "Lưu mốc, lưu vào nơi khác, lưu bản copy", onclick: chonLuu }, hinh(VE.luu), h("span", {}, "Lưu")),
    h("button", { type: "button", class: "co-hinh", title: "Mở folder dự án", "aria-label": "Mở folder", onclick: () => goi("hien_file", { ten: D.ten }) }, hinh(VE.folder), h("span", {}, "Mở folder"))]), giu);
  const v = conHan(hanMuc), t = hanMuc?.five_hour && conHan({ seven_day: hanMuc.seven_day });
  const giaiThich = [v && `Hạn mức AI còn lại ${v.khung}${t ? `. Tuần này còn ${t.con}%` : ""}${gioNap(hanMuc)}.`, da && chuToken(D.token)].filter(Boolean).join("\n");
  thay($("#han-muc"), v ? `AI còn ${v.con}%` : giaiThich && "Token", giaiThich && hoi(giaiThich, "Hạn mức và token"));
}
// Giờ nạp lại của khung đang cạn nhất, theo giờ trên máy này.
function gioNap(han) {
  const x = Object.values(conHieuLuc(han)).sort((a, b) => b.utilization - a.utilization)[0], n = new Date(lucNap(x));
  return isNaN(n) ? "" : `, nạp lại lúc ${n.getHours()}:${String(n.getMinutes()).padStart(2, "0")} ngày ${n.getDate()}/${n.getMonth() + 1}`;
}
function chuToken(t) {
  const x = t.tong, n = x.moi + x.ghi_cache + x.doc_cache + x.ra;
  return n ? `Dự án đã dùng ${so(Math.round(n / 1000))} nghìn token` + (x.usd ? `, bằng khoảng ${so(x.usd)} USD theo giá API` : "") + ". Gói tháng thì không bị trừ số tiền này." : "";
}

// ---------- Lưu ----------
async function chonLuu() {
  const v = await hop("Lưu dự án", dong => h("div", { class: "ba-the" }, [["moc", VE.luu, "Lưu mốc", "Để quay lại sau này"], ["vao", VE.vao, "Lưu vào nơi khác", "Chép tới folder bạn chọn, rồi làm tiếp ở đó"], ["copy", VE.copy, "Lưu bản copy", "Tạo bản riêng, vẫn ở lại đây"]]
    .map(([k, ve, chu, phu]) => h("button", { type: "button", onclick: () => dong(k) }, hinh(ve), h("b", {}, chu), h("small", {}, phu)))), ["Đóng", null]);
  if (v === "moc") moLuu(); else if (v) saoChep(v === "vao");
}
async function moLuu() {
  const ten = D.ten, moc = await goi("cac_moc", { ten }); if (!moc) return;
  const o = h("input", { type: "text", "aria-label": "Tên mốc", placeholder: "Đặt tên, ví dụ: bản khách thích", maxlength: "120", autofocus: true });
  const v = await hop("Lưu mốc", dong => { o.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); dong("luu"); } };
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
const PHAN_MEM = [["Premiere", "Sửa từng đoạn cắt"], ["DaVinci", "Sửa từng đoạn cắt, làm màu"], ["CapCut", "Mỗi layer một file, thả vào là khớp"]];
async function moXuat() {
  const ten = D.ten, ban = video; let pm = TEN_PM() || "Premiere", dich = null, d = await goi("do_xuat", { ten, video: ban }); if (!d) return;
  const the = h("div", { class: "ba-the", role: "group", "aria-label": "Phần mềm" }), tin = h("div", { class: "tin-xuat" });
  const ve = () => {
    thay(the, PHAN_MEM.map(([k, phu]) => h("button", { type: "button", "aria-pressed": String(k === pm), onclick: () => { pm = k; ve(); [...the.children].find(x => x.ariaPressed === "true")?.focus(); } }, h("b", {}, k), h("small", {}, phu))));
    const chan = d.thieu.length > 0 || !d.du_cho, x = $("#hop .hang .chinh"); if (x) x.disabled = chan;
    thay(tin, h("p", {}, `${d.so_file} file, ${gb(d.dung_luong)}. Ổ đích còn ${gb(d.trong)}.`),
      d.thieu.length > 0 && h("p", { class: "loi" }, `Không còn thấy ${d.thieu.length} file`, hoi(d.thieu.join(", "), "File nào")), !d.du_cho && h("p", { class: "loi" }, "Ổ đích không đủ chỗ."),
      pm !== "CapCut" && d.co_mau && (pm === "DaVinci" ? h("p", {}, "Màu đi kèm timeline", hoi("Lúc nhập vào DaVinci, tích ô Use color information thì từng cảnh có sẵn màu. DaVinci không nhận độ no màu, nên bảng trong folder 06 Màu ghi số Saturation cần gõ cho từng đoạn, và đoạn nào phải áp LUT bằng tay.", "Màu"))
        : h("p", {}, "Màu chưa gắn vào hình", hoi("Hình giữ màu gốc nên sẽ khác bản xem thử. File LUT và bảng ghi LUT nào cho đoạn nào nằm trong folder 06 Màu.", "Màu"))),
      h("div", { class: "noi-luu" }, h("span", { class: "mo", title: d.dich }, dich ? d.dich : "Lưu trong dự án, folder Export"), h("button", { type: "button", onclick: async () => { const f = await goi("chon_folder"); if (!f?.length) return; const m = await goi("do_xuat", { ten, video: ban, dich: f[0] }); if (m) { d = m; dich = f[0]; ve(); } } }, "Đổi chỗ lưu")));
  };
  const cho = hop(`Xuất project ${tenFile(ban).replace(/\.mp4$/i, "")}`, h("div", { class: "xuat" }, the, tin), ["Đóng", null], ["Xuất", true, "chinh"]);
  ve();
  if (!await cho) return;
  const ra = await goi("xuat", { ten, video: ban, phan_mem: pm, dich }); if (!ra) return;
  if (await hop("Đã xuất project", h("div", { class: "luu-moc" }, h("p", {}, ra), h("p", { class: "mo" }, pm === "CapCut" ? "Kéo mọi file trong folder 00 vào đầu timeline CapCut." : `Trong ${pm}, chọn File, Import${pm === "DaVinci" ? ", Timeline" : ""} rồi mở “Mở file này”.${pm === "DaVinci" && d.co_mau ? " Tích Use color information để có màu." : ""}`)), ["Đóng", null], ["Mở folder", true, "chinh"])) goi("mo_xuat");
}
function veChep() {
  const e = $("#chep"), tai = !dangChep && dangTai; e.hidden = !dangChep && !tai; if (e.hidden) return thay(e);
  if (!e.firstChild) thay(e, h("span", {}), h("i", {}, h("b")), h("button", { type: "button", class: "phang", onclick: () => goi(dangChep ? "huy_chep" : "huy_bo_sung") }, "Hủy"));
  const p = Math.round((dangChep || tai).phan * 100); e.firstChild.textContent = tai ? `${tai.viec === "cai" ? "Đang cài" : "Đang tải"} ${TEN_BS[tai.ten]}, ${p}%` : dangChep.viec === "dung" ? `Đang tạo phim, ${p}%` : dangChep.viec === "xuat" ? "Đang tạo project, chờ một chút" : `${dangChep.viec === "chep" ? "Đang gom file" : "Đang chép và so khớp dự án"}, ${p}%`; $("b", e).style.width = p + "%";
}
document.addEventListener("keydown", e => { if (e.ctrlKey && !e.altKey && !e.shiftKey && e.key.toLowerCase() === "s") { e.preventDefault(); if (!$("dialog[open]") && $("#nut-luu:not(:disabled)")) moLuu(); } });

// ---------- Danh sách dự án ----------
async function trangDau() { xem = { trang: "dau" }; D = null; veTren(); await veDanhSach(true); }
async function veDanhSach(moi = false) {
  let ds, loi;
  try { ds = await goiThang("danh_sach"); } catch (e) { loi = e.message; ds = []; }
  if (xem.trang !== "dau") return;
  const k = JSON.stringify([ds.map(({ luc, ...d }) => d), loi]);
  if (!moi && xem.khoa === k) return;
  xem.khoa = k;
  const cho = d => ["cho_duyet", "loi", "tam_dung"].includes(d.trang_thai);
  const so_ = k => ds.filter(LOC_DA[k][1]).length, hien = ds.filter(LOC_DA[locDa][1]), rac = locDa === "rac";
  thay($("#chinh"), h("div", { class: "giua" }, h("div", { class: "rong" },
    h("div", { class: "dau" }, h("h1", {}, "Dự án"), h("button", { type: "button", class: "chinh", onclick: trangMoi }, "Dự án mới")),
    loi && h("p", { class: "loi" }, loi),
    !loi && !ds.length && h("p", { class: "mo" }, "Chưa có dự án nào."),
    ds.length > 0 && h("div", { class: "da-loc", role: "group", "aria-label": "Phân loại dự án" }, Object.entries(LOC_DA).map(([k, [chu]]) =>
      h("button", { type: "button", "aria-pressed": String(k === locDa), onclick: () => { locDa = k; veDanhSach(true); } }, k === "rac" && hinh(VE.rac), h("span", {}, chu), h("b", { class: "so" }, String(so_(k)))))),
    rac && hien.length > 0 && h("p", { class: "mo" }, "Dự án nằm đây 7 ngày rồi tự xóa.", hoi("Trước khi xóa, Mebo trả video gốc về chỗ cũ, trừ khi bạn đã chọn xóa cả video gốc. Không trả được thì Mebo giữ dự án lại và báo ở đây.", "Thùng rác")),
    !loi && ds.length > 0 && !hien.length && h("p", { class: "mo" }, rac ? "Thùng rác trống." : "Không có dự án nào ở mục này."),
    h("div", { class: "bia-luoi" }, [...hien].sort((a, b) => (b.trong_app && cho(b)) - (a.trong_app && cho(a))).map(rac ? theRac : d => h("div", { class: "bia-o" }, h("button", { type: "button", class: "bia", title: d.duong, onclick: () => moDuAn(d.ten) }, anhBia(d),
      h("span", { class: "nhan-tt" + (d.trong_app && cho(d) ? " cho" : "") }, d.trong_app ? ttDa(d) : "Tạo ngoài app"), h("b", {}, d.ten_goi), d.noi && h("small", {}, d.noi)),
      d.trong_app && d.trang_thai !== "dang_chay" && Object.assign(nut(hinh(VE.rac), () => xoaDuAn(d), "bia-xoa"), { title: "Xóa dự án", ariaLabel: `Xóa dự án ${d.ten_goi}` })))))));
}
const xongDa = d => d.trang_thai === "xong" && d.da_xuat, ttDa = d => d.trang_thai === "xong" && !d.da_xuat ? "Chờ xuất" : TT[d.trang_thai];
let locDa = "tat";
const LOC_DA = { tat: ["Tất cả", d => !d.rac], moi: ["Mới", d => !d.rac && d.trong_app && ["nhap", "moi"].includes(d.trang_thai)],
  dang: ["Đang làm", d => !d.rac && d.trong_app && !["nhap", "moi"].includes(d.trang_thai) && !xongDa(d)], xong: ["Đã xong", d => !d.rac && d.trong_app && xongDa(d)], rac: ["Thùng rác", d => !!d.rac] };
// Có ảnh bìa nét thì dùng, chưa có thì tạm lấy ảnh quét; dự án chưa có hình thì hiện logo
const anhBia = d => nen(h("div", { class: "anh" + (d.bia ? " net" : "") }, !d.bia && !d.anh && h("img", { class: "bia-logo", src: "logo-toi.png", alt: "" })), d.ten, d.bia || d.anh);
function theRac(d) {
  return h("div", { class: "bia-o" }, h("div", { class: "bia rac", title: d.duong }, anhBia(d), h("span", { class: "nhan-tt" }, d.rac.loi ? "Chưa xóa được" : d.rac.con ? `Còn ${d.rac.con} ngày` : "Sắp xóa"), h("b", {}, d.ten_goi), d.rac.loi && h("small", { class: "loi", title: d.rac.loi }, d.rac.loi)),
    h("div", { class: "hang-nut" }, nut("Khôi phục", async () => { if (await goi("lay_lai_du_an", { ten: d.ten }) !== undefined) { bao(`Đã khôi phục ${d.ten_goi}`); veDanhSach(true); } }), nut("Xóa ngay", () => xoaDuAn(d, true), "phang")));
}
async function xoaDuAn(d, han = false) {
  const x = await goi("do_xoa", { ten: d.ten }); if (!x) return;
  const ca = h("input", { type: "checkbox", checked: han && d.rac.ca_source });
  const v = await hop(han ? `Xóa hẳn “${d.ten_goi}”?` : `Xóa “${d.ten_goi}”?`, h("div", { class: "luu-moc" },
    h("p", {}, han ? "Bản dựng, video đã xuất và nhạc trong dự án sẽ mất hẳn, không lấy lại được." : "Dự án vào Thùng rác, lấy lại được trong 7 ngày. Sau đó bản dựng, video đã xuất và nhạc trong dự án sẽ mất hẳn."),
    x.so > 0 && h("p", { class: "mo" }, `Có ${x.so} file gốc (${gb(x.dung_luong)}) trong dự án. Mebo sẽ trả về chỗ cũ trước khi xóa.`),
    x.so > 0 && h("label", { class: "lc" }, ca, h("span", {}, "Xóa luôn cả video gốc"))), ["Hủy", null], [han ? "Xóa hẳn" : "Xóa", true, "chinh"]);
  if (!v || await goi(han ? "xoa_han_du_an" : "xoa_du_an", { ten: d.ten, ca_source: ca.checked }) === undefined) return;
  bao(han ? "Đã xóa hẳn" : "Đã chuyển vào Thùng rác"); veDanhSach(true);
}

// Nút Dự án trên thanh đầu: sang dự án khác mà không phải về danh sách
function dongChuyen(veNut = false) {
  $("#chuyen").hidden = true; $("#nut-du-an").ariaExpanded = "false"; if (veNut) $("#nut-du-an").focus();
}
async function moChuyen() {
  const e = $("#chuyen"), n = $("#nut-du-an"); if (!e.hidden) return dongChuyen();
  const ds = await goi("danh_sach"); if (n.hidden) return;
  const di = f => () => { dongChuyen(); f(); }, nay = xem.trang === "du_an" ? xem.ten : null;
  const gan = (ds || []).filter(d => d.trong_app && !d.rac && d.ten !== nay).sort((a, b) => b.luc - a.luc).slice(0, 5);
  thay(e, gan.length > 0 && h("small", { class: "mo" }, "Gần đây"),
    gan.map(d => h("button", { type: "button", class: "cd-da", title: d.duong, onclick: di(() => moDuAn(d.ten)) }, nen(h("i", { class: "anh" + (d.bia ? " net" : "") }, !d.bia && !d.anh && hinh(HINH.G3)), d.ten, d.bia || d.anh), h("span", {}, h("b", {}, d.ten_goi), h("small", { class: ["cho_duyet", "loi"].includes(d.trang_thai) ? "loi" : "mo" }, ttDa(d))))),
    h("div", { class: "cd-duoi" }, h("button", { type: "button", class: "chinh", onclick: di(trangMoi) }, "Dự án mới"), h("button", { type: "button", onclick: di(trangDau) }, "Tất cả dự án")));
  e.style.left = n.getBoundingClientRect().left + "px"; e.hidden = false; n.ariaExpanded = "true"; $("button", e).focus();
}
document.addEventListener("pointerdown", e => { if (!$("#chuyen").hidden && !e.target.closest("#chuyen, #nut-du-an")) dongChuyen(); });
document.addEventListener("focusin", e => { if (!$("#chuyen").hidden && !e.target.closest("#chuyen, #nut-du-an")) dongChuyen(); });
document.addEventListener("keydown", e => {
  if ($("#chuyen").hidden) return;
  if (e.key === "Escape") { e.preventDefault(); e.stopImmediatePropagation(); return dongChuyen(true); }
  const b = [...document.querySelectorAll("#chuyen button")], i = b.indexOf(document.activeElement), d = { ArrowDown: 1, ArrowUp: -1 }[e.key];
  if (d) { e.preventDefault(); b[(i + d + b.length) % b.length].focus(); }
}, true);

// Thả file ra ngoài ô không được làm trang nhảy sang file đó.
for (const s of ["dragover", "drop"]) document.addEventListener(s, e => { e.preventDefault(); $("#tha")?.classList.toggle("vao", s === "dragover" && !!e.target.closest?.("#tha")); });
document.addEventListener("dragleave", () => $("#tha")?.classList.remove("vao"));

// ---------- Dự án ----------
let khoa = {}, video = null, banXem = {}, go = {}, am = { muc: 1, tat: false };
async function moDuAn(ten) { tienDo = null; xem = { trang: "du_an", ten, buoc: null }; khoa = {}; video = null; banXem = {}; D = null; await taiDuAn(); }
async function taiDuAn() {
  const ten = xem.ten, lan = KHO.lan, d = await goi("du_an", { ten });
  if (!d || xem.ten !== ten || xem.trang !== "du_an") return;
  if (KHO.lan !== lan) return taiDuAn(); // vừa bấm chọn trong lúc tải
  if (D && D.giai_doan !== d.giai_doan) xem.buoc = xem.tab = null;
  D = d; veDuAn();
}
// Chỉ vẽ lại phần có dữ liệu đổi, để chữ đang gõ và video đang xem không bị mất.
function neuDoi(ten, gia_tri, ve, noi = khoa) { const k = JSON.stringify(gia_tri); if (noi[ten] !== k) { noi[ten] = k; ve(); } }
const buocXem = () => { const g = xem.buoc || D.giai_doan; return "G3G4".includes(g) ? D.giai_doan === "G4" ? "G4" : "G3" : g; };
const coXuat = () => D.video.length > 0 && !["goi_y", "nghe"].includes(D.nhac.buoc) && "G3G4G5".includes(D.giai_doan);
// Máy trả về bản mới nhất trước. Bản đã xuất chỉ dùng khi không còn bản dựng nào.
const cacBan = () => { const ds = D.video.filter(p => !p.startsWith("Export/Final/")); return ds.length ? ds : D.video; };
const chonBan = p => { banXem[buocXem()] = { moi: cacBan(buocXem())[0], chon: p }; veDuAn(); };
const chuaGui = () => D.ghi_chu.filter(g => !g.da_gui).sort((a, b) => a.video.localeCompare(b.video) || a.giay - b.giay);
function veDuAn() {
  veTren();
  const lan = D.ten + JSON.stringify(D.ket_qua);
  if (go.lan !== lan) go = { lan, chon: {}, khac: {}, them: "", sao_luu: !!D.brief.da_sao_luu }, dongCauHoi(); // lượt mới thì câu trả lời cũ không còn đúng
  if (laKb()) return veKichBan();
  const g = buocXem(), hai = xem.buoc || ["cho_duyet", "xong"].includes(D.trang_thai);
  if (g === "G5") veXuatPhim();
  else if (dangChonNhac()) veNhac();
  else if (!hai) {
    neuDoi("man", ["giua", D.trang_thai, D.giai_doan, D.nhac.buoc, D.luot_bat_dau, D.trang_thai !== "dang_chay" && D.thong_bao], veGiua);
    if (D.trang_thai === "dang_chay") neuDoi("ben", [benChay(), khoa.man], veBen);
  } else if (laChat(g)) veChatMan();
  else if (laPhim(g)) veDungPhim(g);
  else veMan(g);
  veTabs(); capNhatKho();
  taiMau();
  neuDoi("nk", D.nhat_ky, () => { const n = $("#nk"); if (!n) return; const cuoi = n.scrollTop + n.clientHeight >= n.scrollHeight - 30;
    thay(n, D.nhat_ky.length ? D.nhat_ky.map(x => h("div", {}, x)) : h("div", {}, "Chưa có gì")); if (cuoi) n.scrollTop = n.scrollHeight;
    const v = $("#viec-nay"); if (v) v.textContent = D.nhat_ky.at(-1) || "Đang mở AI"; });
  neuDoi("chat", khoaTin(), () => { if ($("#chat").open) veChat(); });
}
function dongHo() { const e = $("#dong-ho"); if (e && D) e.textContent = phut(Date.now() / 1000 - D.luot_bat_dau); }
setInterval(dongHo, 1000);

// Đang chạy, tạm dừng, lỗi, chưa bắt đầu
const chayKho = () => D.trang_thai === "dang_chay" && D.doi_kho && D.canh.length > 0; // máy quét xong là chọn được, không cần chờ AI
function veGiua() {
  khoa.nk = null;
  const ten = D.ten, tt = D.trang_thai, nk = h("details", {}, h("summary", {}, "Xem nhật ký"), h("div", { id: "nk" }));
  const nhan = h("textarea", { "aria-label": `Nhắn ${CH.ai}`, placeholder: "Nhắn thêm nếu cần, ví dụ: source nằm ở ổ E" });
  if (tt === "dang_chay") { // mọi bước dùng chung khung này: vòng, giờ, nút nằm cố định; thứ dài ngắn thất thường nằm dưới cùng hoặc cột bên
    thay($("#chinh"), h("div", { class: "giua chay-mau" }, h("div", { class: "chay" },
      h("h1", {}, { goi_y: "Đang tìm nhạc", nghe: "Đang ghép nhạc để nghe thử" }[D.nhac.buoc] || DANG[D.giai_doan]), ...khoiTienDo(
        h("p", { class: "mo dang-lam" }, h("span", { id: "viec-nay" }), h("span", { id: "dong-ho", class: "so" })),
        h("div", { class: "hang" }, nut("Tạm dừng", () => goi("tam_dung", { ten })), nut(`Nhắn ${CH.ai}`, moChat)))), h("div", { id: "ben" })));
    dongHo(); veTienDo(); hoiTienDo(); return;
  }
  thay($("#chinh"), h("div", { class: "giua" }, h("div", { class: "chay" }, [
    h("h1", {}, tt === "moi" ? "Sẵn sàng" : TT[tt]), D.thong_bao && h("p", { class: tt === "loi" ? "loi" : "mo" }, D.thong_bao),
    tt === "loi" && nhan,
    h("div", { class: "hang" }, nut(tt === "moi" ? "Bắt đầu" : "Chạy tiếp",
      () => nhan.value.trim() ? goi("tra_loi", { ten, tra_loi: {}, them: nhan.value, duyet: false }) : goi("chay", { ten }), "chinh"),
      tt !== "moi" && D.nhac.buoc === "nghe" && nut("Chọn lại nhạc", () => goi("chua_hop", { ten })),
      D.da_di_chuyen && nut("Đưa source về chỗ cũ", duaVe)), tt !== "moi" && nk])));
}
// Cột bên phải lúc chạy: thứ xem được ngay của bước đó. Đổi cột này không đụng tới vòng tròn.
const benChay = () => D.giai_doan === "G4" && D.video.length > 0 ? "mau" : chayKho() ? "kho" : "nk";
function veBen() {
  const b = benChay(); khoa.nk = khoa.kho = khoa.chon = null;
  if (b === "mau") video = cacBan("G4")[0]; // ghi chú màu trong lúc chạy gắn vào bản mới nhất
  thay($("#ben"), b === "mau" ? khungMau() : b === "kho" ? khungKho(true) : h("section", { class: "nk-ben" }, h("h2", {}, "AI đang làm"), h("div", { id: "nk" })));
}
async function duaVe() {
  const v = await hop("Đưa source về chỗ cũ?", h("p", {}, "Các file trong Video raw quay lại đúng vị trí ban đầu." + (D.giai_doan !== "G1" ? " Timeline đã tạo sẽ mất liên kết với source." : "")), ["Hủy", null], ["Đưa về", true, "chinh"]);
  if (!v) return;
  const n = await goi("dua_ve", { ten: D.ten });
  if (n !== undefined) bao(`Đã đưa ${n} file về chỗ cũ`);
}

// Giữa: chữ và file AI gửi
async function moFile(p) {
  if (/\.mp4$/i.test(p) && D.video.includes(p)) { $("#hop").close(); xem.buoc = "G3G4".includes(D.giai_doan) ? null : "G3"; xem.tab = "phim"; return chonBan(p); }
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
  thay($("#giua-man"), e);
  if (g === D.giai_doan && k) return thay(e, h("p", { class: "chu" }, coLink(gonChu(k.tom_tat))), k.xem.length > 0 && cacFile(k.xem));
  const f = { G1: "Project/Docs/bang.csv", G2: "Project/Docs/kiem-source.md" }[g];
  let chu = "";
  if (f) try { chu = await goiThang("doc_chu", { ten: D.ten, duong_dan: f }); } catch { /* bước này không để lại file chữ */ }
  thay(e, h("p", { class: chu ? "chu" : "mo" }, chu ? gonChu(chu) : "Bước này chưa có gì để xem."));
}

// ---------- Cài đặt ----------
const CHON_AI = [
  ["bo_may", "AI", [["claude", "Claude Code"], ["antigravity", "Gemini, thử nghiệm"]], "Ảnh trích từ source được gửi tới hãng AI bạn chọn. Với Gemini, Google có thể dùng nội dung đó để cải thiện sản phẩm, trừ khi bạn tắt chia sẻ dữ liệu trong Antigravity. Với Gemini API key loại miễn phí, có thể có người đọc: đừng dùng với hình người thật. Trong lúc làm việc, AI được chạy python, ffmpeg và ffprobe trên máy này."],
  ["che_do", "Mức AI", [["nhe", "Nhẹ"], ["tiet_kiem", "Cân bằng"], ["chat_luong", "Chất lượng cao nhất"]], "Nhẹ: tốn ít hạn mức nhất, hợp gói miễn phí và gói cơ bản; chọn cảnh và kể chuyện kém hơn. Cân bằng: model nhẹ cho các bước nhẹ, model mạnh cho dựng và màu. Dùng Gemini thì Mebo đọc kịch bản rồi chọn sẵn phần kho tàng hợp phim. Chất lượng cao nhất: AI nghĩ kỹ hơn, có AI khác soát phim rồi sửa một vòng. Lâu hơn và tốn hạn mức hơn."],
];
const DUONG = [["thu_vien", "Thư viện", true, "Folder nhạc, font, SFX dùng chung."], ["skill", "Quy trình dựng", true], ["claude", "Claude Code", false, "Để trống thì tự tìm."], ["agy", "Antigravity CLI", false, "Để trống thì tự tìm."],
  ["agy_nhe", "Gemini bước nhẹ", false, "Tên model Gemini. Để trống thì Mebo chọn Helium mức vừa."], ["agy_nang", "Gemini bước nặng", false, "Tên model Gemini cho dựng và màu. Để trống thì Mebo chọn Helium mức cao."], ["ffmpeg", "FFmpeg"], ["python", "Python"]];
const dauTrang = (chu, ve) => h("div", { class: "dau-trang" }, h("button", { type: "button", class: "tron", id: "lui", "aria-label": "Quay lại", title: "Quay lại (Esc)", onclick: ve }, hinh(VE.lui)), h("h1", {}, chu));
document.addEventListener("keydown", e => { if (e.key === "Escape" && !$("dialog[open]")) $("#lui")?.click(); });
const TEN_AI = { claude: ["Claude Code", "Claude"], antigravity: ["Antigravity CLI", "Gemini"] };
const CHO_AI = { tai: "Cài xong rồi quay lại đây, Mebo tự nhận ra", dang_nhap: "Đăng nhập trong cửa sổ vừa mở, Mebo tự nhận ra" };
// Ba bước ngắn cho người chưa từng cài. Lệnh lấy từ trang chính thức của từng hãng, người dùng tự chạy
function chiCach(x) {
  if (!x || x.dat) return null;
  const buoc = x.viec === "tai" ? [["Nhấn phím Windows, gõ ", h("b", {}, "PowerShell"), ", nhấn Enter"],
    ["Bấm Chép lệnh, dán vào cửa sổ vừa mở bằng Ctrl+V, nhấn Enter", h("div", { class: "cach-lenh" }, h("code", {}, x.lenh), nut("Chép lệnh", () => chepChu(x.lenh), "chinh"))],
    ["Đợi chạy xong rồi quay lại đây. Mebo tự nhận ra, chưa thấy thì bấm nút xoay tròn"]]
    : CH.cd.bo_may === "claude" ? [["Bấm Đăng nhập, một cửa sổ chữ hiện ra"], ["Nhấn Enter để qua phần chọn màu, rồi chọn loại tài khoản của bạn"], ["Đăng nhập trên trình duyệt, xong thì đóng cửa sổ chữ và quay lại đây"]]
    : [["Bấm Đăng nhập, trình duyệt tự mở"], ["Chọn tài khoản Google và bấm đồng ý"], ["Quay lại đây, Mebo tự nhận ra"]];
  return h("ol", { class: "cach" }, buoc.map(b => h("li", {}, b)));
}
// Nút kiểm tra lại: tìm CLI ngay lúc bấm. Không thấy thì nói đã tìm ở đâu và cho tự chỉ file
function nutTimAI(xong) {
  const n = Object.assign(nut(hinh(VE.moi), async () => {
    n.classList.add("quay");
    try {
      const [t] = await Promise.all([goi("tim_ai"), new Promise(r => setTimeout(r, 600))]); if (!t) return;
      if (t.co) bao(`Đã thấy ${TEN_AI[CH.cd.bo_may][0]}`);
      await xong(t);
    } finally { n.classList.remove("quay"); }
  }, "tron"), { title: "Kiểm tra lại", ariaLabel: "Kiểm tra lại" });
  return n;
}
const nhacApp = t => t && !t.co && t.app && h("p", { class: "ai-nhac" }, "Máy này có app Antigravity, nhưng Mebo cần thêm Antigravity CLI. Đây là hai thứ khác nhau, hãy làm ba bước dưới.");
function tinTim(t, xong) {
  if (!t?.bam || t.co) return null;
  const [cc] = TEN_AI[CH.cd.bo_may], file = CH.cd.bo_may === "claude" ? "claude.exe" : "agy.exe";
  return h("div", { class: "ai-nhac ai-cho" }, h("b", {}, `Chưa thấy ${cc}`), h("span", { class: "mo" }, `Mebo đã tìm ${file} ở: ${t.noi.join(", ")}.`),
      nut(`Chọn ${file}`, async () => { const f = await goi("chon_file", { nhieu: false }); if (f?.length && await goi("chi_cho_ai", { duong: f[0] }) !== undefined) await xong(await goi("tim_ai")); }));
}
async function chepChu(chu) {
  try { await navigator.clipboard.writeText(chu); bao("Đã chép lệnh"); } catch { bao("Không chép được. Bôi đen dòng lệnh rồi nhấn Ctrl+C", true); }
}
// Gọi trước mọi việc cần AI: máy sẵn sàng thì đi tiếp luôn, chưa thì mời cài hoặc đăng nhập rồi đi tiếp
async function canAI(viec) {
  const dau = await goi("kiem_ai"); if (dau === undefined) return false; if (dau.san) return true;
  let mo = true, lan = 0, x = dau, bam = "", thay_ = null; // lan: bỏ câu trả lời của AI vừa bỏ chọn; bam: việc đã bấm, đang đợi người dùng làm xong
  const than = h("div", { class: "luu-moc", id: "can-ai" });
  const v = await hop(`Cần AI để ${viec}`, dong => {
    const ve = () => { const ma = CH.cd.bo_may, [cc, ten] = TEN_AI[ma], tai = x?.viec === "tai", o = document.activeElement?.dataset?.ai;
      thay(than, h("div", { class: "kb-luoi" }, ["antigravity", "claude"].map(k => h("button", { type: "button", "data-ai": k, "aria-pressed": String(k === ma), onclick: () => chon(k) }, h("b", {}, TEN_AI[k][1]), h("small", {}, k === "claude" ? "Gói Pro trở lên hoặc API key" : "Tài khoản Google, thử nghiệm")))),
        h("div", { class: "bs-hang" }, h("div", {}, h("b", {}, tai ? cc : ten), h("small", { class: "mo", role: "status" }, !x ? "Đang kiểm tra" : x.cho ? "Đã cài, đang kiểm tra đăng nhập" : bam === x.viec ? CHO_AI[bam] : tai ? "Chưa cài trên máy này" : "Chưa đăng nhập")),
          h("div", { class: "hang-nut" }, x && !x.cho && nut(tai ? "Mở trang tải" : bam === "dang_nhap" ? "Mở lại" : "Đăng nhập", async () => { if (await (tai ? goi("mo_link", { url: x.link }) : goi("dang_nhap_ai")) !== undefined) { bam = x.viec; ve(); } }, tai ? "" : "chinh"), nutTimAI(daTim))), tai && nhacApp(thay_), x && !x.cho && chiCach(x), tai && tinTim(thay_, daTim));
      if (o) $(`[data-ai="${o}"]`, than)?.focus(); };
    const daTim = async t => { if (!mo) return; thay_ = { ...t, bam: true }; if (t?.co && x?.viec !== "dang_nhap") x = { viec: "dang_nhap", cho: true }; ve(); kiem(); };
    const kiem = async () => { if (!mo) return; const n = ++lan; let d, t; try {
      t = await goiThang("tim_ai"); if (!mo || n !== lan) return; // tìm file thì nhanh, hỏi đăng nhập có khi lâu: báo đã cài trước
      if (t.co ? x?.viec !== "dang_nhap" : t.app !== thay_?.app) { thay_ = { ...thay_, ...t }; if (t.co) x = { viec: "dang_nhap", cho: true }; ve(); }
      d = await goiThang("kiem_ai"); } catch { /* lần sau kiểm lại */ }
      if (!mo || n !== lan) return; if (d?.san) return dong(true);
      if (d && (d.viec !== x?.viec || x.cho)) { x = d; ve(); } setTimeout(() => { if (mo && n === lan) kiem(); }, 3000); };
    const chon = async k => { if (k === CH.cd.bo_may) return; lan++; if (await goi("dat_ai", { v: k }) === undefined) return kiem(); CH = await goi("cau_hinh"); x = thay_ = null; bam = ""; if (mo) { ve(); kiem(); } };
    ve(); setTimeout(kiem, 0); return than;
  }, ["Để sau", null]);
  mo = false; if (v) bao(`${TEN_AI[CH.cd.bo_may][1]} đã sẵn sàng`); return !!v;
}
async function trangCaiDat() {
  const ve = xem.trang === "cai_dat" ? xem.ve : xem.trang === "du_an" ? moDuAn.bind(null, xem.ten) : xem.trang === "moi" ? trangMoi : trangDau;
  xem = { trang: "cai_dat", ve }; D = null; veTren();
  const o = {}, kq = h("div", {}, h("p", { class: "mo" }, "Đang kiểm tra máy..."));
  const tk = h("div", { id: "ai-tk" }), o_tk = h("div", { class: "o", hidden: true }, h("div", { class: "nhan" }, "Tài khoản", hoi("Mebo mở trình đăng nhập của Google hoặc Claude trong cửa sổ riêng. Bạn đăng nhập ở đó, Mebo không thấy mật khẩu.", "Tài khoản")), tk);
  let thay_ = null; const daTim = async t => { thay_ = { ...t, bam: true }; await kiem(); };
  let lan = 0, cho = 0; // lan: bỏ câu trả lời cũ; cho: đang đợi đăng nhập tới lúc nào
  const veTk = d => { const x = d.filter(x => x.viec).at(-1), [cc, ten] = TEN_AI[CH.cd.bo_may]; o_tk.hidden = !x; if (!x) return;
    const doi = !x.dat && x.viec === "dang_nhap" && Date.now() < cho;
    thay(tk, h("div", { class: "bs-hang" }, h("div", {}, h("b", {}, x.viec === "tai" ? cc : ten), h("small", { class: "mo", role: "status" }, x.dat ? "Đã đăng nhập" : x.viec === "tai" ? `Cần cài để dùng ${ten}` : doi ? "Đăng nhập trong cửa sổ vừa mở" : "Chưa đăng nhập")),
      h("div", { class: "hang-nut" }, x.dat && x.viec === "dang_nhap" && nut("Đăng xuất", dangXuat), !x.dat && (x.viec === "tai" ? nut("Mở trang tải", () => { cho = Date.now() + 900000; henKiem(); goi("mo_link", { url: x.link }); })
        : nut(doi ? "Mở lại" : "Đăng nhập", async () => { if (await goi("dang_nhap_ai") === undefined) return; cho = Date.now() + 300000; kiem(); }, "chinh")), nutTimAI(daTim))), x.viec === "tai" && !x.dat && nhacApp(thay_), chiCach(x), x.viec === "tai" && !x.dat && tinTim(thay_, daTim)); };
  const dangXuat = async () => { const [cc, ten] = TEN_AI[CH.cd.bo_may];
    if (!await hop(`Đăng xuất ${ten}?`, h("p", {}, `${cc} trên cả máy này sẽ đăng xuất, kể cả khi bạn dùng nó ngoài Mebo. Dự án vẫn còn nguyên. Muốn dựng tiếp thì đăng nhập lại, tài khoản khác cũng được.`), ["Hủy", null], ["Đăng xuất", true, "chinh"])) return;
    cho = 0; lan++; if (await goi("dang_xuat_ai") !== undefined) bao(`Đã đăng xuất ${ten}`); await kiem(); };
  let dem = 0;
  const henKiem = () => { clearTimeout(dem); if (Date.now() < cho && kq.isConnected) dem = setTimeout(kiem, 3000); };
  const kiem = async () => { const n = ++lan, d = await goi("kiem_tra_may"); if (n !== lan) return; if (!d) return thay(kq);
    if (cho && d.filter(x => x.viec).every(x => x.dat)) { cho = 0; bao(`Đã đăng nhập ${TEN_AI[CH.cd.bo_may][1]}`); }
    veTk(d); henKiem();
    const hong = d.filter(x => !x.dat);
    if (!thay_ && d.some(x => x.viec === "tai" && !x.dat)) goiThang("tim_ai").then(t => { if (n === lan && t.app) { thay_ = t; veTk(d); } }).catch(() => {});
    thay(kq, h("p", { class: hong.length ? "loi" : "mo" }, hong.length ? `Thiếu ${hong.length} thứ` : "Máy đã sẵn sàng", !hong.length && hoi(d.map(x => `${x.ten}: ${x.chi_tiet}`).join("\n"), "Chi tiết")),
      hong.length > 0 && h("ul", { class: "may" }, hong.map(x => h("li", {}, h("span", { class: "loi", "aria-hidden": "true" }, "×"), h("span", {}, x.ten), h("small", { class: "mo" }, x.chi_tiet))))); };
  const dong = ([k, n, folder, ghi]) => { o[k] = h("input", { type: "text", id: "cd-" + k }); o[k].value = CH.cd[k];
    return h("div", { class: "o" }, h("div", { class: "nhan" }, h("label", { for: "cd-" + k }, n), ghi && hoi(ghi, n)), h("div", { class: "co-nut" }, o[k], folder && nut("Chọn", async () => { const r = await goi("chon_folder"); if (r?.length) o[k].value = r[0]; }))); };
  const mau = (v, chu, phu, ...khoi) => h("button", { type: "button", class: "mau " + v, "aria-pressed": String(CH.cd.bo_cuc === v), onclick: async e => { const n = e.currentTarget; if (await goi("dat_bo_cuc", { v }) === undefined) return;
    CH.cd.bo_cuc = v; for (const x of document.querySelectorAll(".mau")) x.setAttribute("aria-pressed", String(x === n)); } }, h("div", { class: "mau-hinh", "aria-hidden": "true" }, khoi.map(k => h("i", { class: k }))), h("b", {}, chu), h("small", {}, phu));
  thay($("#chinh"), h("div", { class: "giua" }, h("div", { class: "form" }, dauTrang("Cài đặt", ve), h("div", { class: "bs-hang" }, kq, nut("Dò lại máy", trangThietLap)),
    h("div", { class: "o" }, h("div", { class: "nhan" }, "Bố cục", hoi("Cách bày tab Xem phim trong Dựng phim. Đổi lúc nào cũng được.", "Bố cục")), h("div", { class: "hai-mau" }, mau("rap_phim", "Rạp phim", "Phim lớn ở giữa", "t", "p", "q", "d"), mau("ban_dung", "Bàn dựng", "Luôn thấy các layer", "p", "t", "q", "l", "l", "l"))),
    CHON_AI.map(([k, n, ds, ghi]) => { o[k] = h("select", { id: "cd-" + k }, ds.map(([v, c]) => h("option", { value: v }, c))); o[k].value = CH.cd[k];
      if (k === "bo_may") o[k].onchange = async () => { cho = 0; lan++; thay_ = null; const moi = o[k].value; if (await goi("dat_ai", { v: moi }) === undefined) { o[k].value = CH.cd[k]; return kiem(); } CH = await goi("cau_hinh"); thay(kq, h("p", { class: "mo" }, "Đang kiểm tra máy...")); o_tk.hidden = true; kiem(); };
      return [h("div", { class: "o" }, h("div", { class: "nhan" }, h("label", { for: "cd-" + k }, n), hoi(ghi, n)), o[k]), k === "bo_may" && o_tk]; }),
    dong(["goc", "Folder dự án", true, "Nơi Mebo tạo folder cho từng dự án."]),
    h("div", { class: "o" }, h("div", { class: "nhan" }, "Phần bổ sung", hoi("Hai công cụ miễn phí chạy trên máy này. Thiếu thì Mebo vẫn dựng được.", "Phần bổ sung")), h("div", { id: "bo-sung" })),
    h("details", {}, h("summary", {}, "Đường dẫn khác"), h("div", {}, DUONG.map(dong))),
    nut("Lưu", async () => { if (await goi("luu_cai_dat", { cd: Object.fromEntries(Object.entries(o).map(([k, e]) => [k, e.value])) }) !== undefined) { CH = await goi("cau_hinh"); bao("Đã lưu"); kiem(); } }, "chinh"),
    h("div", { class: "phien mo" }, `Mebo ${CH.phien}`, hoi("Mebo tự tìm bản mới khi mở và mỗi 15 phút, chỉ tải mã của app. Dự án, source, cài đặt và hồ sơ nằm trên máy này; Mebo không đồng bộ chúng với máy nào khác.", "Cập nhật và dữ liệu"),
      Object.assign(nut(hinh(VE.moi), async e => { const n = e.currentTarget; n.classList.add("quay"); try { if (!(await Promise.all([capNhat(), new Promise(r => setTimeout(r, 700))]))[0]) bao("Không thấy bản nào mới hơn"); else if (daTai && !$("dialog[open]")) moiMoLai(); } finally { n.classList.remove("quay"); } }, "tron"), { title: "Kiểm tra bản mới", ariaLabel: "Kiểm tra bản mới" })))));
  kiem(); taiBoSung();
}

// ---------- Cập nhật ----------
let daTai = null, daMoi = null, dangCapNhat = null, lucHoi = 0; // daMoi: bản đã mời mở lại, mỗi bản chỉ mời một lần
const capNhat = () => dangCapNhat ??= timBan().finally(() => { dangCapNhat = null; });
async function timBan() { // tải sẵn bản mới rồi mời mở lại; trả về true nếu có bản mới
  const n = $("#nut-ban-moi"); lucHoi = Date.now();
  const moi = await goiThang("ban_moi").catch(() => null); // đã tải một bản rồi vẫn hỏi: có thể vừa ra bản mới hơn nữa
  if (!moi && !daTai) return false;
  if (moi) {
    n.hidden = false; n.disabled = true; n.textContent = `Đang tải bản ${moi}`;
    try { daTai = await goiThang("cap_nhat"); } catch (e) {
      n.disabled = false; n.textContent = `Có bản mới ${moi}`; n.title = e.message;
      n.onclick = async () => { await capNhat(); if (!daTai) bao(n.title, true); };
      return true;
    }
    n.disabled = false; n.title = ""; n.textContent = `Mở lại để dùng bản ${daTai}`; n.onclick = moiMoLai;
  }
  moiNeuRanh(); return true;
}
function moiNeuRanh() { // không chen ngang khi đang gõ hay đang mở hộp khác; rảnh tay thì mời
  if (daTai && daMoi !== daTai && !$("dialog[open]") && !["INPUT", "TEXTAREA"].includes(document.activeElement?.tagName)) { daMoi = daTai; moiMoLai(); }
}
async function moiMoLai() {
  if (await hop(`Đã tải xong Mebo ${daTai}`, h("p", {}, `Máy bạn đang chạy bản ${CH.phien}. Mở lại để dùng bản mới. Dự án và cài đặt giữ nguyên.`), ["Để sau", null], ["Mở lại ngay", true, "chinh"])) goi("mo_lai");
}

// ---------- Tin từ app ----------
async function hoiDong() {
  if (dangChep) { if (await hop("Đang chép dự án", h("p", {}, "Thoát bây giờ thì phần đang chép bị bỏ. Dự án gốc vẫn còn nguyên."), ["Quay lại", null], ["Bỏ chép và thoát", true, "chinh"])) goi("dong_app", { kieu: "thoat" }); return; }
  const v = !dangChay ? await hop("Đang xuất phim", h("p", {}, "Thoát bây giờ thì bản đang xuất và các bản đang chờ bị bỏ. Bản đã xong vẫn còn."), ["Quay lại", null], ["Thu nhỏ, cứ xuất", "thu_nho"], ["Bỏ và thoát", "thoat", "chinh"]) : await hop(`${CH.ai} đang làm việc`, h("p", {}, "Tạm dừng thì lần sau vẫn làm tiếp được."), ["Quay lại", null], ["Thu nhỏ, cứ chạy", "thu_nho"], ["Tạm dừng và thoát", "thoat", "chinh"]);
  if (v) goi("dong_app", { kieu: v });
}
async function nghe() {
  let v = -1;
  for (;;) {
    try {
      const d = await goiThang("cho_doi", { v });
      const doi = d.v !== v; v = d.v; dangChay = d.dang_chay; hanMuc = d.han_muc; dangChep = d.chep; hangXuat = d.xuat; doiTai(d.bo_sung); veTren(); veChep();
      for (const t of d.tin) { if (t.loai === "tha_file" && hienKb()) thaHS(t.du_lieu); else if (t.loai === "tha_file" && xem.trang === "du_an" && $("#tha") && !$("dialog[open]")) themNhac(t.du_lieu); if (t.loai === "hoi_dong") hoiDong(); }
      if (doi) { if (xem.trang === "du_an") await taiDuAn(); else if (xem.trang === "dau") await veDanhSach(); }
      await new Promise(r => setTimeout(r, 300)); // gộp các thay đổi dồn dập
    } catch { await new Promise(r => setTimeout(r, 2000)); }
  }
}
(async () => {
  CH = await goi("cau_hinh");
  if (!CH) return;
  $("#hieu").onclick = trangDau; $("#nut-du-an").onclick = moChuyen; $("#nut-cai-dat").onclick = trangCaiDat;
  await trangDau(); nghe();
  const moiCai = !CH.cd.da_thiet_lap && (await goiThang("danh_sach").catch(() => [0])).length === 0; if (moiCai) trangThietLap(); // có dự án rồi, hoặc không đọc được ổ, thì không hỏi
  const t = await goiThang("tin_ban").catch(() => null);
  if (t && moiCai) goiThang("da_xem_ban").catch(() => {}); // máy vừa cài thì chưa có bản cũ để so
  else if (t) {
    await hop(`Mebo ${t.phien}`, h("div", { class: "moi" }, h("p", { class: "mo" }, t.tu ? `Đã cập nhật từ bản ${t.tu}` : "Có gì mới"), h("ul", {}, t.moi.map(x => h("li", {}, x)))), ["Bắt đầu dùng", null, "chinh"]);
    goiThang("da_xem_ban").catch(() => {});
  }
  capNhat(); setInterval(capNhat, 15 * 60e3); setInterval(moiNeuRanh, 20e3);
  addEventListener("focus", () => { if (Date.now() - lucHoi > 5 * 60e3) capNhat(); });
})();
