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

const TT = { moi: "Chưa bắt đầu", dang_chay: "Đang chạy", cho_duyet: "Chờ bạn duyệt", tam_dung: "Tạm dừng", loi: "Có lỗi", xong: "Xong" };
const gb = n => n >= 1e9 ? (n / 1e9).toFixed(1).replace(".", ",") + " GB" : Math.max(n / 1e6, 0.1).toFixed(1).replace(".", ",") + " MB";
const ngat = t => t.split("_").flatMap((x, i) => (i ? ["_", h("wbr"), x] : [x])); // xuống dòng ở dấu gạch dưới
const tenFile = p => p.split(/[\\/]/).pop();
const moc = s => { const t = Math.round(s * 10), g = Math.floor(t / 36000), p = Math.floor(t / 600) % 60, d = t % 600;
  return (g ? `${g}:${String(p).padStart(2, "0")}` : p) + `:${String(Math.floor(d / 10)).padStart(2, "0")}.${d % 10}`; };
const media = (ten, p) => `../du-an/${encodeURIComponent(ten)}/${p.split("/").map(encodeURIComponent).join("/")}`;

let CH, xem = { trang: "trong" }, dangChay = null;

function hop(tieu_de, than, ...nutBam) {
  const d = $("#hop");
  return new Promise(xong => {
    const dong = v => { d.close(); xong(v); };
    d.oncancel = e => { e.preventDefault(); dong(null); };
    thay(d, h("h2", {}, tieu_de), than,
      h("div", { class: "nut" }, nutBam.map(([chu, v, lop]) => h("button", { type: "button", class: lop || "", onclick: () => dong(v) }, chu))));
    if (d.open) d.close();
    d.showModal();
  });
}

// ---------- Thanh bên ----------
async function veBen() {
  let ds;
  try { ds = await goiThang("danh_sach"); } catch (e) { thay($("#ds-du-an"), h("p", { class: "phu" }, e.message)); return; }
  thay($("#ds-du-an"), ds.length ? ds.map(d => h("button", { type: "button", class: "muc", "aria-current": String(xem.ten === d.ten), onclick: () => moDuAn(d.ten) },
    h("b", {}, ngat(d.ten)),
    h("small", { class: d.trong_app ? "tt-" + d.trang_thai : "" }, d.trong_app ? `${TT[d.trang_thai]}${d.trang_thai === "xong" || d.trang_thai === "moi" ? "" : ": " + CH.giai_doan[d.giai_doan]}` : "Không tạo từ app"))) :
    h("p", { class: "phu" }, "Chưa có dự án nào"));
}
function veHanMuc(m) {
  const v = m && m.five_hour;
  $("#han-muc").textContent = v ? `Hạn mức ${CH.ai} 5 giờ: đã dùng ${Math.round(v.utilization * 100)}%` : "";
}

// ---------- Dự án mới ----------
const GOI_Y = {
  the_loai: ["Vlog", "Recap", "MV", "Quảng cáo", "Social ngắn", "Phỏng vấn", "Sự kiện", "Animation"],
  noi_dang: ["TikTok", "YouTube", "YouTube Shorts", "Facebook", "Instagram Reels"], ty_le: ["16:9", "9:16", "1:1", "4:5"],
  thoi_luong: ["15 giây", "30 giây", "60 giây", "3 phút", "10 phút"], ngon_ngu: ["Tiếng Việt", "Tiếng Anh"],
  phu_de: ["Không cần", "Tiếng Việt", "Tiếng Việt và tiếng Anh"],
};
const CHON = { phan_mem: [["Premiere", "Premiere"], ["DaVinci Resolve", "DaVinci Resolve"]],
  muc_duyet: [[6, "Đủ 6 chốt"], [3, "Nhanh 3 chốt"]], da_sao_luu: [[true, "Đã có"], [false, "Chưa có"]],
  thuong_mai: [[false, "Chỉ cá nhân"], [true, "Có thu tiền hoặc quảng cáo"]] };
const DAI = new Set(["muc_dich", "bat_buoc_co", "khong_duoc_co", "ghi_chu"]);
const FILE = new Set(["kich_ban", "voice", "nhac", "logo"]);
const GHI = { muc_duyet: "3 chốt chỉ dừng ở phân loại source, bản dựng và bản cuối. Di chuyển source luôn chờ bạn duyệt.",
  thuong_mai: "Quyết định font và tài sản nào được phép dùng.", ten: "App tự thêm số thứ tự và ngày vào tên folder.",
  may_quay: "Ví dụ: Sony A7 IV, S-Log3. Không rõ thì để AI đề xuất." };
let nhap = { muc_duyet: 6, source: [] }, demCu = null;

function trangMoi() {
  xem = { trang: "moi" }; veBen();
  const thieu = h("div", { class: "the thieu" });
  const kiem = async () => {
    const t = await goi("kiem_brief", { b: nhap });
    if (t === undefined) return;
    const nhan = Object.fromEntries(CH.truong.flatMap(([, ds]) => ds.map(([k, n]) => [k, n])));
    thay(thieu, h("h2", {}, t.length ? "Còn thiếu" : "Đã đủ thông tin"),
      t.length ? h("ul", {}, t.map(k => h("li", {}, h("button", { type: "button", onclick: () => {
        const o = $(`[data-truong="${k}"]`); o.scrollIntoView({ block: "center" }); $("input:not(:disabled), textarea, button", o)?.focus();
      } }, nhan[k])))) : h("p", { class: "phu" }, `${CH.ai} sẽ đọc brief trước, rồi hỏi lại nếu cần.`),
      Object.assign(nut("Bắt đầu dựng", batDau, "chinh"), { disabled: t.length > 0 }));
  };
  const batDau = async () => {
    const ten = await goi("tao", { b: nhap });
    if (ten === undefined) return;
    nhap = { muc_duyet: 6, source: [] }; demCu = null;
    await goi("chay", { ten });
    moDuAn(ten);
  };
  thay($("#chinh"), h("div", { class: "khung" },
    h("div", { class: "dau" }, h("div", {}, h("h1", {}, "Dự án mới"), h("p", { class: "phu" }, `Mục có dấu * là bắt buộc. Mục nào chưa rõ thì để ${CH.ai} đề xuất.`))),
    h("div", { class: "form" },
      h("div", {}, CH.truong.map(([nhom, ds]) => h("section", { class: "the" }, h("h2", {}, nhom),
        h("div", { class: nhom === "Đầu ra" ? "hai" : "" }, ds.map(t => oNhap(t, kiem)))))),
      thieu)));
  kiem(); $("#chinh").scrollTop = 0;
}
function oNhap([k, nhan, batBuoc, deXuat], kiem) {
  const id = "o-" + k, dat = v => { nhap[k] = v; kiem(); };
  let than, o;
  if (k === "source") than = oSource(kiem);
  else if (CHON[k]) than = h("div", { class: "chon", role: "radiogroup", "aria-label": nhan }, CHON[k].map(([v, chu]) =>
    h("label", {}, h("input", { type: "radio", name: id, checked: nhap[k] === v, onchange: () => dat(v) }), chu)));
  else {
    const gt = nhap[k] === "de_xuat" ? "" : nhap[k] ?? "";
    let doi; const tre = e => { nhap[k] = e.target.value; clearTimeout(doi); doi = setTimeout(kiem, 250); };
    o = DAI.has(k) ? h("textarea", { id, oninput: tre }) : h("input", { id, type: "text", autocomplete: "off", oninput: tre, list: GOI_Y[k] ? "gy-" + k : null });
    o.value = gt; o.disabled = nhap[k] === "de_xuat";
    than = [FILE.has(k) ? h("div", { class: "co-nut" }, o, nut("Chọn file", async () => {
      const f = await goi("chon_file", { nhieu: false });
      if (f?.length) { o.value = f[0]; o.disabled = false; const dx = $(`[data-truong="${k}"] .de-xuat input`); if (dx) dx.checked = false; dat(f[0]); }
    })) : o, GOI_Y[k] && h("datalist", { id: "gy-" + k }, GOI_Y[k].map(v => h("option", { value: v })))];
  }
  const dx = deXuat && h("label", { class: "de-xuat" }, h("input", { type: "checkbox", checked: nhap[k] === "de_xuat", onchange: e => {
    o.disabled = e.target.checked; dat(e.target.checked ? "de_xuat" : o.value);
  } }), `Để ${CH.ai} đề xuất`);
  const chu = h("span", {}, nhan, batBuoc && h("span", { class: "sao" }, " *"));
  return h("div", { class: "truong", "data-truong": k },
    h("div", { class: "nhan" }, o ? h("label", { for: id }, chu) : chu, dx), than, GHI[k] && h("div", { class: "phu" }, GHI[k]));
}
function oSource(kiem) {
  const ds = h("ul", { class: "ds-file" }), tin = h("div", { class: "phu" });
  const ve = async () => {
    thay(ds, nhap.source.map(p => h("li", {}, h("span", {}, p), nut("Bỏ", () => { nhap.source = nhap.source.filter(x => x !== p); ve(); }, "phang"))));
    kiem();
    if (!nhap.source.length) { tin.textContent = ""; return; }
    tin.textContent = "Đang đếm file...";
    const d = await goi("dem_source", { duong_dan: nhap.source });
    if (!d) { tin.textContent = ""; return; }
    tin.textContent = d.khong_thay.length ? "Không thấy: " + d.khong_thay.join(", ")
      : `${d.so_file} file, ${gb(d.dung_luong)}. ` + (d.cung_o ? "Cùng ổ với dự án nên di chuyển ngay, không tốn thêm chỗ."
        : d.du_cho ? `Khác ổ: app chép, so khớp từng file rồi mới xóa bản cũ. Ổ đích còn ${gb(d.trong)}.` : `Ổ đích KHÔNG đủ chỗ, chỉ còn ${gb(d.trong)}.`);
  };
  them = moi => { nhap.source = [...new Set([...nhap.source, ...moi])]; ve(); };
  const tha = h("div", { class: "tha", id: "tha" }, "Kéo folder hoặc file vào đây",
    h("div", { class: "nut" }, nut("Chọn folder", async () => { const f = await goi("chon_folder"); if (f?.length) them(f); }),
      nut("Chọn file", async () => { const f = await goi("chon_file"); if (f?.length) them(f); })));
  ve();
  return [tha, ds, tin];
}
let them = () => {};
// Thả file ra ngoài ô không được làm trang nhảy sang file đó.
for (const s of ["dragover", "drop"]) document.addEventListener(s, e => { e.preventDefault(); $("#tha")?.classList.toggle("vao", s === "dragover" && !!e.target.closest?.("#tha")); });
document.addEventListener("dragleave", () => $("#tha")?.classList.remove("vao"));

// ---------- Màn hình dự án ----------
let D, khoa = {}, video = null;
async function moDuAn(ten) { xem = { trang: "du_an", ten, tab: "viec" }; khoa = {}; video = null; veBen(); await taiDuAn(true); }
async function taiDuAn(moi = false) {
  const ten = xem.ten, d = await goi("du_an", { ten });
  if (!d || xem.ten !== ten) return;
  D = d;
  if (moi) {
    thay($("#chinh"), h("div", { class: "khung" }, h("div", { class: "dau", id: "da-dau" }), h("p", { id: "da-token", class: "phu" }), h("div", { id: "da-bao" }),
      h("div", { class: "lam" }, h("ol", { class: "buoc", id: "da-buoc" }),
        h("div", {}, h("div", { class: "tab", role: "tablist", id: "da-tab" }), h("div", { id: "da-viec" }), h("div", { id: "da-xem", hidden: true }), h("div", { id: "da-hoi", hidden: true })))));
    $("#chinh").scrollTop = 0;
  }
  veDuAn();
}
// Chỉ vẽ lại phần có dữ liệu đổi, để chữ đang gõ và video đang xem không bị mất.
function neuDoi(ten, gia_tri, ve) { const k = JSON.stringify(gia_tri); if (khoa[ten] !== k) { khoa[ten] = k; ve(); } }
function veDuAn() {
  const ten = D.ten, bat = D.trang_thai === "dang_chay";
  neuDoi("dau", [D.trang_thai, D.giai_doan, D.da_di_chuyen], () => {
    thay($("#da-dau"), h("div", {}, h("h1", {}, ngat(ten)), h("div", { class: "tt tt-" + D.trang_thai }, TT[D.trang_thai] + (D.trang_thai === "xong" || D.trang_thai === "moi" ? "" : ": " + CH.giai_doan[D.giai_doan]))),
      h("div", { class: "nut" },
        ["moi", "tam_dung", "loi"].includes(D.trang_thai) && nut(D.trang_thai === "moi" ? "Bắt đầu dựng" : "Chạy tiếp", () => goi("chay", { ten }), "chinh"),
        bat && nut("Tạm dừng", () => goi("tam_dung", { ten })),
        nut("Mở folder", () => goi("hien_file", { ten })),
        D.da_di_chuyen && !bat && nut("Đưa source về chỗ cũ", duaVe, "phang")));
    const i = +D.giai_doan[1];
    thay($("#da-buoc"), Object.entries(CH.giai_doan).map(([g, chu], n) => h("li", { class: D.trang_thai === "xong" || n < i ? "xong" : n === i ? "nay" : "", "aria-current": n === i ? "step" : null }, chu)));
  });
  neuDoi("token", D.token, () => { const e = $("#da-token"); e.textContent = chuToken(D.token);
    e.title = "Phần lớn là token đọc lại từ cache, giá rất thấp. Dùng gói tháng thì không bị trừ số tiền này.\n" +
      Object.entries(D.token.theo_giai_doan).map(([g, x]) => `${CH.giai_doan[g] || "Hỏi đáp"}: ${so(Math.round((x.moi + x.ghi_cache + x.doc_cache + x.ra) / 1000))} nghìn`).join("\n"); });
  neuDoi("bao", D.thong_bao, () => thay($("#da-bao"), D.thong_bao && h("div", { class: "canh-bao" }, D.thong_bao)));
  const chua = D.ghi_chu.filter(g => !g.da_gui).length;
  neuDoi("tab", [xem.tab, chua, D.video.length], () => {
    thay($("#da-tab"), [["viec", "Công việc"], ["xem", D.video.length ? `Xem thử (${D.video.length})` : "Xem thử"], ["hoi", `Hỏi ${CH.ai}`]].map(([k, chu]) =>
      h("button", { type: "button", role: "tab", "aria-selected": String(xem.tab === k), onclick: () => { xem.tab = k; veDuAn(); $("#chinh").scrollTop = 0; } }, chu + (k === "xem" && chua ? `, ${chua} ghi chú chưa gửi` : ""))));
    for (const k of ["viec", "xem", "hoi"]) $("#da-" + k).hidden = xem.tab !== k;
    if (xem.tab !== "xem") $("video")?.pause();
  });
  neuDoi("viec", [D.trang_thai, D.giai_doan, D.luot_bat_dau, D.di_chuyen_du, D.bang, D.ket_qua], veViec);
  neuDoi("nk", D.nhat_ky, () => { const n = $("#nk"); if (!n) return; const cuoi = n.scrollTop + n.clientHeight >= n.scrollHeight - 30;
    thay(n, D.nhat_ky.length ? D.nhat_ky.map(x => h("div", {}, x)) : h("div", {}, "Chưa có gì")); if (cuoi) n.scrollTop = n.scrollHeight; });
  neuDoi("xem", D.video, veXem);
  neuDoi("gc", [D.ghi_chu, D.trang_thai], veGhiChu);
  neuDoi("hoi", [D.hoi_dap, D.trang_thai], veHoi);
}
async function duaVe() {
  const muon = D.giai_doan !== "G1";
  const v = await hop("Đưa source về chỗ cũ?", h("p", {}, "Các file trong Video raw sẽ quay lại đúng vị trí ban đầu." + (muon ? " Dự án đã qua bước phân loại, nên timeline đã tạo sẽ mất liên kết với source." : "")), ["Hủy", null], ["Đưa về", true, "chinh"]);
  if (!v) return;
  const n = await goi("dua_ve", { ten: D.ten });
  if (n !== undefined) bao(`Đã đưa ${n} file về chỗ cũ`);
}
function veViec() {
  khoa.nk = null;
  const g = $("#da-viec"), k = D.ket_qua, nk = h("div", { class: "nhat-ky", id: "nk" });
  const nhatKy = mo => h("details", { class: "the", open: mo }, h("summary", {}, "Nhật ký"), nk);
  if (D.trang_thai === "moi") return thay(g, h("div", { class: "the" }, h("h2", {}, "Sẵn sàng"), h("p", { class: "phu" }, `Bấm Bắt đầu dựng để ${CH.ai} đọc brief.`)));
  if (D.trang_thai === "dang_chay") return thay(g, h("div", { class: "the" }, h("h2", {}, `${CH.ai} đang làm việc`), h("p", { class: "phu" }, "Bạn có thể làm việc khác. App sẽ hiện câu hỏi ở đây khi cần bạn duyệt.")), nhatKy(true));
  if (D.trang_thai === "xong") return thay(g, h("div", { class: "the" }, h("h2", {}, "Dự án đã xong"), h("p", {}, "Bản cuối nằm trong Export/Final. Muốn sửa thêm thì ghi chú ở tab Xem thử."), fileTimeline()), nhatKy(false));
  if (D.trang_thai === "loi" || D.trang_thai === "tam_dung") {
    const them = h("textarea", { "aria-label": `Lời nhắn cho ${CH.ai}`, placeholder: "Ví dụ: source nằm ở ổ E, không phải ổ D" });
    return thay(g, D.trang_thai === "loi" && h("div", { class: "the" }, h("h2", {}, `Nhắn ${CH.ai} rồi chạy lại`), h("p", { class: "phu" }, "Để trống và bấm Chạy tiếp ở trên nếu chỉ muốn thử lại."), them,
      h("div", { class: "nut" }, nut("Gửi và chạy lại", () => goi("tra_loi", { ten: D.ten, tra_loi: {}, them: them.value, duyet: false })))), nhatKy(true));
  }
  thay(g, theDuyet(k), k.xem.length || k.thieu_file.length ? theXem(k) : null, nhatKy(false));
}
let dangGo = {}; // câu trả lời đang nhập, giữ lại khi trang được vẽ lại
function theDuyet(k) {
  const ten = D.ten, lan = ten + D.luot_bat_dau;
  if (dangGo.lan !== lan) dangGo = { lan, chon: Object.fromEntries(k.cau_hoi.map(c => [c.id, c.lua_chon[c.de_xuat] ?? ""])), them: "" };
  const go = dangGo;
  const them = h("textarea", { "aria-label": "Lời nhắn thêm", placeholder: "Lời nhắn thêm, không bắt buộc", oninput: e => (go.them = e.target.value) });
  them.value = go.them;
  const canDi = D.giai_doan === "G1" && !D.di_chuyen_du;
  const gui = duyet => goi("tra_loi", { ten, tra_loi: Object.fromEntries(Object.entries(go.chon).filter(([, v]) => v.trim())), them: go.them, duyet });
  return h("div", { class: "the" }, h("h2", {}, "Cần bạn duyệt: " + CH.giai_doan[D.giai_doan]), h("div", { class: "tom-tat" }, k.tom_tat),
    k.cau_hoi.map((c, n) => {
      const khac = h("input", { type: "text", "aria-label": "Câu trả lời khác", placeholder: "Câu trả lời khác" });
      const o = c.lua_chon.map((v, i) => h("input", { type: "radio", name: "c" + n, checked: v === go.chon[c.id], onchange: () => { khac.value = ""; go.chon[c.id] = v; } }));
      khac.addEventListener("input", () => { go.chon[c.id] = khac.value; o.forEach(x => (x.checked = false)); });
      if (!c.lua_chon.includes(go.chon[c.id])) khac.value = go.chon[c.id];
      return h("fieldset", { class: "cau" }, h("legend", {}, c.hoi), h("div", {}, c.lua_chon.map((v, i) => h("label", { class: "lua" }, o[i], h("span", {}, v, " ", i === c.de_xuat && h("em", {}, `${CH.ai} đề xuất`))))),
        c.ly_do && h("p", { class: "y" }, c.ly_do), khac);
    }),
    D.bang && theBang(D.bang, canDi),
    h("div", { class: "cau" }, them),
    h("div", { class: "nut cuoi" }, Object.assign(nut("Duyệt và làm tiếp", () => gui(true), "chinh"), { disabled: canDi, title: canDi ? "Cần duyệt di chuyển source trước" : "" }),
      nut("Yêu cầu sửa", () => gui(false)), canDi && h("span", { class: "phu" }, "Cần di chuyển source trước")));
}
function theBang(b, canDi) {
  if (b.loi) return h("div", { class: "canh-bao" }, b.loi);
  const di = async () => {
    const chua = !D.brief.da_sao_luu;
    const v = await hop(`Di chuyển ${b.dong.length} file source?`, h("div", {}, h("p", {}, "File được di chuyển vào Video raw của dự án, giữ nguyên tên. Có thể đưa về chỗ cũ sau."),
      chua && h("div", { class: "canh-bao" }, "Bạn đã ghi là source CHƯA có bản sao lưu. Nên chép một bản sang ổ khác trước.")),
      ["Hủy", null], [chua ? "Tôi hiểu, vẫn di chuyển" : "Di chuyển", true, "chinh"]);
    if (!v) return;
    bao("Đang di chuyển source...");
    const n = await goi("duyet_source", { ten: D.ten, xac_nhan: chua });
    if (n !== undefined) bao(`Đã di chuyển ${n} file`);
  };
  return h("div", { class: "cau" }, h("h2", {}, canDi ? "Bảng phân loại source" : "Source đã được di chuyển"),
    h("div", { class: "bang" }, h("table", {}, h("thead", {}, h("tr", {}, h("th", {}, "File"), h("th", {}, "Loại"))), h("tbody", {}, b.dong.map(d => h("tr", {}, h("td", { title: d[0] }, tenFile(d[0])), h("td", {}, d[1])))))),
    b.bo_sot.length > 0 && canDi && h("p", { class: "phu" }, `${b.bo_sot.length} file không có trong bảng và sẽ ở lại chỗ cũ: ${b.bo_sot.slice(0, 5).map(tenFile).join(", ")}${b.bo_sot.length > 5 ? "..." : ""}`),
    b.ngoai.length > 0 && h("div", { class: "canh-bao" }, "Bảng có file không thuộc source đã khai, app sẽ không di chuyển: " + b.ngoai.map(tenFile).join(", ")),
    canDi && nut("Di chuyển source", di, "chinh"));
}
function theXem(k) {
  const anh = k.xem.filter(p => /\.(jpg|png)$/i.test(p)), khac = k.xem.filter(p => !/\.(jpg|png)$/i.test(p));
  return h("div", { class: "the" }, h("h2", {}, "Nên xem trước khi duyệt"),
    h("div", { class: "nut" }, khac.map(p => nut(tenFile(p), async () => {
      if (/\.mp4$/i.test(p)) { video = p; xem.tab = "xem"; khoa.xem = null; return veDuAn(); }
      if (!/\.(md|csv|txt)$/i.test(p)) return goi("hien_file", { ten: D.ten, duong_dan: p });
      const c = await goi("doc_chu", { ten: D.ten, duong_dan: p });
      if (c !== undefined) hop(tenFile(p), h("pre", {}, c), ["Đóng", null]);
    }))),
    anh.length > 0 && h("div", { class: "luoi" }, anh.map(p => h("button", { type: "button", onclick: () => hop(tenFile(p), h("img", { src: media(D.ten, p), alt: tenFile(p) }), ["Đóng", null]) },
      h("img", { src: media(D.ten, p), alt: "", loading: "lazy" }), h("span", {}, tenFile(p))))),
    k.thieu_file.length > 0 && h("p", { class: "phu" }, `${CH.ai} nhắc tới file không có trong dự án: ` + k.thieu_file.join(", ")), fileTimeline());
}
const fileTimeline = () => D.timeline.length > 0 && h("div", { class: "cuoi" }, h("p", { class: "phu" }, "Timeline để mở trong phần mềm dựng (.xml cho Premiere, .otio cho DaVinci):"),
  h("div", { class: "nut" }, D.timeline.slice(0, 6).map(p => nut(tenFile(p), () => goi("hien_file", { ten: D.ten, duong_dan: p })))));

function veXem() {
  const g = $("#da-xem");
  khoa.gc = null;
  if (!D.video.length) return thay(g, h("div", { class: "the" }, h("h2", {}, "Chưa có bản xem thử"), h("p", { class: "phu" }, "Bản xem thử hiện ở đây sau bước Dựng.")), h("div", { id: "gc" }));
  if (!D.video.includes(video)) video = D.video[0];
  const v = h("video", { controls: true, preload: "metadata", src: media(D.ten, video) });
  v.addEventListener("error", () => bao("Không phát được video này. Bấm Mở folder để xem bằng trình phát khác.", true));
  const loi = h("input", { type: "text", "aria-label": "Nội dung ghi chú", placeholder: "Ghi chú tại vị trí đang dừng, ví dụ: đổi cảnh này" });
  const them = async () => { const r = await goi("them_ghi_chu", { ten: D.ten, video, giay: v.currentTime, loi: loi.value }); if (r !== undefined) { loi.value = ""; loi.focus(); } };
  loi.addEventListener("focus", () => v.pause());
  loi.addEventListener("keydown", e => { if (e.key === "Enter") them(); });
  const viTri = h("span", { class: "moc" }, "0:00.0");
  v.addEventListener("timeupdate", () => (viTri.textContent = moc(v.currentTime)));
  thay(g, h("div", { class: "nut" }, D.video.map(p => h("button", { type: "button", class: p === video ? "chinh" : "", onclick: () => { video = p; khoa.xem = null; veDuAn(); } }, tenFile(p)))),
    h("div", { style: null, class: "the" }, v, h("div", { class: "co-nut cau" }, viTri, loi, nut("Ghi chú tại đây", them))), h("div", { id: "gc" }));
}
function veGhiChu() {
  const ds = [...D.ghi_chu].sort((a, b) => a.da_gui - b.da_gui || a.video.localeCompare(b.video) || a.giay - b.giay), chua = ds.filter(g => !g.da_gui).length;
  thay($("#gc"), ds.length > 0 && h("div", { class: "the" }, h("h2", {}, "Ghi chú"), ds.map(g => h("div", { class: "gc" },
    h("button", { type: "button", class: "moc", title: "Tới vị trí này", onclick: () => { if (video !== g.video && D.video.includes(g.video)) { video = g.video; khoa.xem = null; veDuAn(); } const v = $("video"); if (v) v.currentTime = g.giay; } }, moc(g.giay)),
    h("span", {}, g.loi, h("small", { class: "phu" }, `  ${tenFile(g.video)}`)), g.da_gui ? h("small", { class: "phu" }, "Đã gửi") : nut("Xóa", () => goi("xoa_ghi_chu", { ten: D.ten, id: g.id }), "phang"))),
    chua > 0 && h("div", { class: "nut cuoi" }, Object.assign(nut(`Gửi ${chua} ghi chú`, () => goi("gui_ghi_chu", { ten: D.ten }), "chinh"), { disabled: !["cho_duyet", "xong"].includes(D.trang_thai) }),
      !["cho_duyet", "xong"].includes(D.trang_thai) && h("span", { class: "phu" }, `Gửi được khi ${CH.ai} làm xong lượt này`))));
}
function veHoi() {
  const cu = $("#da-hoi textarea")?.value ?? "", o = h("textarea", { "aria-label": "Câu hỏi", placeholder: `Hỏi về dự án này. ${CH.ai} chỉ trả lời, không sửa file.` });
  const bat = D.trang_thai === "dang_chay";
  o.value = cu;
  thay($("#da-hoi"), h("div", { class: "chat" }, D.hoi_dap.length ? D.hoi_dap.map(x => h("div", { class: x.ai }, x.chu)) : h("p", { class: "phu" }, "Chưa có câu hỏi nào.")), o,
    h("div", { class: "nut cuoi" }, Object.assign(nut("Gửi câu hỏi", async () => { const c = o.value; if (await goi("hoi", { ten: D.ten, chu: c }) !== undefined) { const m = $("#da-hoi textarea"); if (m) m.value = ""; } }, "chinh"), { disabled: bat }),
      bat && h("span", { class: "phu" }, `${CH.ai} đang bận, chờ xong lượt này`)));
}

// ---------- Cài đặt ----------
const CHON_AI = [
  ["bo_may", "AI", [["claude", "Claude (Claude Code)"], ["antigravity", "Gemini (Antigravity CLI), thử nghiệm"]], "Ảnh trích từ source được gửi tới hãng AI bạn chọn. Với Gemini API key loại miễn phí, Google có thể dùng và cho người đọc dữ liệu đó: đừng dùng với hình người thật."],
  ["che_do", "Chế độ", [["tiet_kiem", "Tiết kiệm token"], ["chat_luong", "Chất lượng cao nhất"]], "Tiết kiệm: model nhẹ cho brief, phân loại, kiểm cảnh, xuất; model mạnh cho dựng và màu. Chất lượng cao nhất: model mạnh cho mọi bước."],
];
const so = n => n.toLocaleString("vi-VN", { maximumFractionDigits: 2 });
function chuToken(t) {
  const x = t.tong, n = x.moi + x.ghi_cache + x.doc_cache + x.ra;
  return n ? `Đã dùng ${so(Math.round(n / 1000))} nghìn token` + (x.usd ? `, quy đổi giá API khoảng ${so(x.usd)} USD` : "") + (x.chua_tron ? " (chưa tính đủ lượt bị ngắt)" : "") : "";
}
async function trangCaiDat() {
  xem = { trang: "cai_dat" }; veBen();
  const O = [["goc", "Ổ gốc dự án", true], ["thu_vien", "Folder thư viện", true], ["skill", "Folder quy trình dựng", true], ["claude", "Claude Code (để trống thì tự tìm)"], ["agy", "Antigravity CLI (để trống thì tự tìm)"], ["agy_nhe", "Model Gemini cho bước nhẹ (để trống thì CLI tự chọn)"], ["agy_nang", "Model Gemini cho bước dựng và màu (để trống thì CLI tự chọn)"], ["ffmpeg", "FFmpeg"], ["python", "Python"]];
  const o = {}, kq = h("div", {}, h("p", { class: "phu" }, "Đang kiểm tra máy..."));
  const kiem = async () => { const d = await goi("kiem_tra_may"); if (!d) return thay(kq);
    thay(kq, h("ul", { class: "kiem" }, d.map(x => h("li", {}, h("span", {}, x.ten), h("span", { class: x.dat ? "dat" : "hong" }, x.dat ? "Đạt" : "Thiếu"), h("small", {}, x.chi_tiet))))); };
  thay($("#chinh"), h("div", { class: "khung" }, h("div", { class: "dau" }, h("h1", {}, "Cài đặt")),
    h("div", { class: "the" }, h("h2", {}, "Kiểm tra máy"), kq, h("div", { class: "nut" }, nut("Kiểm tra lại", kiem))),
    h("div", { class: "the" }, h("h2", {}, "AI dựng video"), CHON_AI.map(([k, n, ds, ghi]) => { o[k] = h("select", { id: "cd-" + k }, ds.map(([v, c]) => h("option", { value: v }, c))); o[k].value = CH.cd[k];
      return h("div", { class: "truong" }, h("label", { for: "cd-" + k }, n), o[k], h("p", { class: "phu" }, ghi)); })),
    h("div", { class: "the" }, h("h2", {}, "Đường dẫn"), O.map(([k, n, f]) => { o[k] = h("input", { type: "text", id: "cd-" + k }); o[k].value = CH.cd[k];
      return h("div", { class: "truong" }, h("label", { for: "cd-" + k }, n), h("div", { class: "co-nut" }, o[k], f && nut("Chọn folder", async () => { const r = await goi("chon_folder"); if (r?.length) o[k].value = r[0]; }))); }),
      nut("Lưu", async () => { if (await goi("luu_cai_dat", { cd: Object.fromEntries(Object.entries(o).map(([k, e]) => [k, e.value])) }) !== undefined) { CH = await goi("cau_hinh"); bao("Đã lưu"); veBen(); kiem(); } }, "chinh"))));
  kiem();
}
function trangTrong() {
  thay($("#chinh"), h("div", { class: "rong" }, h("h1", {}, "Chọn một dự án, hoặc tạo dự án mới"), h("p", { class: "phu" }, `Khai source và yêu cầu một lần, ${CH.ai} dựng theo quy trình và dừng lại ở các bước cần bạn duyệt.`)));
}

// ---------- Tin từ app ----------
async function hoiDong() {
  const v = await hop(`${CH.ai} đang làm việc`, h("p", {}, `${dangChay || "Một dự án"} đang chạy. Tạm dừng thì lần sau vẫn làm tiếp được.`), ["Quay lại", null], ["Thu nhỏ, cứ chạy", "thu_nho"], ["Tạm dừng và thoát", "thoat", "chinh"]);
  if (v) goi("dong_app", { kieu: v });
}
async function nghe() {
  let v = -1;
  for (;;) {
    try {
      const d = await goiThang("cho_doi", { v });
      const doi = d.v !== v; v = d.v; dangChay = d.dang_chay; veHanMuc(d.han_muc);
      for (const t of d.tin) { if (t.loai === "tha_file" && xem.trang === "moi") them(t.du_lieu); if (t.loai === "hoi_dong") hoiDong(); }
      if (doi) { veBen(); if (xem.trang === "du_an") await taiDuAn(); }
      await new Promise(r => setTimeout(r, 300)); // gộp các thay đổi dồn dập
    } catch { await new Promise(r => setTimeout(r, 2000)); }
  }
}
(async () => {
  CH = await goi("cau_hinh");
  if (!CH) return;
  $("#nut-moi").onclick = trangMoi; $("#nut-cai-dat").onclick = trangCaiDat;
  trangTrong(); await veBen(); nghe();
  const moi = await goiThang("ban_moi", {}).catch(() => null);
  if (moi) $("#nut-cai-dat").before(nut(`Có bản mới ${moi}`, async () => { const v = await goi("cap_nhat"); if (v) hop("Đã cập nhật", h("p", {}, `Đóng Mebo rồi mở lại để dùng bản ${v}.`), ["Được", null, "chinh"]); }, "phang"));
})();
