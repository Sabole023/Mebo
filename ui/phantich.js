"use strict";
// Tab Phân tích: trò chuyện ở giữa, phim theo từng cảnh bên phải. Cửa sổ AI ở các bước khác dùng chung kiểu tin nhắn này.

const CAM_XUC = [..."😀😂🥹😍🤔😅😭😴👍👎👏🙏💪👌✌️🤝❤️🔥✨🎬🎵🌅🎉💡".matchAll(/\p{Extended_Pictographic}\uFE0F?/gu)].map(x => x[0]);
const VE_CX = "M12 21a9 9 0 1 0 0-18a9 9 0 0 0 0 18zM8.500 14.500a4.500 4.500 0 0 0 7 0M9 9.500v.01M15 9.500v.01", VE_GUI = "M12 19V5M6 11l6-6 6 6";
const TIN = { chu: {}, sua: null, tuGhi: null, y: {} }; // chữ chưa gửi theo dự án; đang sửa tin của dự án nào; câu đang tự ghi
const laChat = g => g === "G2" && (D.giai_doan === "G2" || !!D.phim || D.hoi_dap.some(x => x.g === "G2"));

const daDoc = {}; // lời đã đọc theo từng dự án
const dauLoi = () => JSON.stringify([D.ket_qua?.tom_tat || "", D.hoi_dap.filter(x => x.ai !== "ban").length]);
const chuaDoc = () => (!!D.ket_qua?.tom_tat || D.hoi_dap.length > 0) && daDoc[D.ten] !== dauLoi();

// ---------- Các tin ----------
function cacTin(phanTich) {
  const k = phanTich && D.giai_doan !== "G2" ? null : D.ket_qua, tat = D.hoi_dap, cuoi = tat.findLastIndex(x => x.ai === "ban");
  const ds = tat.map((x, i) => [x, i]).filter(([x]) => !phanTich || x.g === "G2" || (!x.g && D.giai_doan === "G2")), moi = ([x]) => x.kq === undefined || x.kq === D.kq_ma;
  const mot = ([x, i]) => x.ai !== "ban" ? h("div", { class: "ct ct-ai" }, coLink(gonChu(x.chu))) : [h("div", { class: "ct ct-ban" }, x.chu), x.hong && h("small", { class: "ct-phu loi" }, x.hong),
    i === cuoi && x.g === D.giai_doan && !D.dang_hoi && D.trang_thai !== "dang_chay" && h("div", { class: "ct-phu" }, x.hong && nut("Gửi lại", () => goi("sua_tin", { ten: D.ten, chu: x.chu }), "phang"), h("button", { type: "button", class: "phang", onclick: () => suaTinCu(x.chu) }, "Sửa"))];
  const cau = phanTich && k && D.trang_thai === "cho_duyet" ? k.cau_hoi : [], con = conHoi(cau, go.chon);
  return [ds.filter(x => !moi(x)).map(mot),
    k?.tom_tat && h("div", { class: "ct ct-ai" }, coLink(gonChu(k.tom_tat))), k?.xem?.length > 0 && cacFile(k.xem),
    cau.filter(c => !con.includes(c.id)).map(c => [h("div", { class: "ct ct-ai" }, coLink(c.hoi)), h("div", { class: "ct ct-ban" }, go.chon[c.id] ?? "Bỏ qua"), h("div", { class: "ct-phu" }, h("button", { type: "button", class: "phang", onclick: () => { delete go.chon[c.id]; TIN.tuGhi = null; veDuAn(); } }, "Sửa"))]),
    ds.filter(moi).map(mot),
    D.dang_nhan && [h("div", { class: "ct ct-ban" }, D.dang_nhan), h("div", { class: "ct-phu" }, h("button", { type: "button", class: "phang", onclick: () => suaTinCu(D.dang_nhan) }, "Sửa"))],
    D.dang_nhan && h("div", { class: "ct ct-ai ct-go", role: "status", "aria-label": "AI đang trả lời" }, h("i", {}), h("i", {}), h("i", {})),
    D.tin_cho.map(x => [h("div", { class: "ct ct-ban ct-cho" }, x.chu), h("div", { class: "ct-phu" }, h("small", { class: "mo" }, D.dang_hoi || D.trang_thai === "dang_chay" ? "Chờ AI xong lượt" : "Chưa gửi"), D.trang_thai !== "dang_chay" && !D.dang_hoi && nut("Gửi", async () => { if (await goi("huy_tin", { ten: D.ten, id: x.id }) !== undefined) await goi("hoi", { ten: D.ten, chu: x.chu }); }, "phang"), nut("Hủy", () => goi("huy_tin", { ten: D.ten, id: x.id }), "phang"))]),
    con.length > 0 ? cauTrongChat(cau.find(c => c.id === con[0]), cau.length - con.length + 1, cau.length) : cau.length > 0 && !D.dang_nhan && h("div", { class: "ct ct-ai" }, "Đủ rồi. Xem lại thứ tự cảnh, ưng thì duyệt.")];
}
function cauTrongChat(c, thu, tong) {
  const tra = v => { go.chon[c.id] = v; TIN.tuGhi = null; veDuAn(); $("#pt-tin .ct-cau button")?.focus(); }, n = c.lua_chon.length, coHinh = c.hinh.some(x => x?.anh), tu = !n || TIN.tuGhi === c.id;
  const o = tu && h("textarea", { "aria-label": "Câu trả lời của bạn", placeholder: "Ghi ý của bạn", oninput: () => { TIN.y[c.id] = o.value; xong.disabled = !o.value.trim(); }, onkeydown: e => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); if (o.value.trim()) tra(o.value.trim()); } } });
  const xong = tu && h("button", { type: "button", disabled: !TIN.y[c.id]?.trim(), onclick: () => tra(o.value.trim()) }, "Trả lời"); if (o) o.value = TIN.y[c.id] || "";
  return h("div", { class: "ct-cau" }, h("div", { class: "ct ct-ai" }, coLink(c.hoi), tong > 1 && h("small", { class: "mo" }, ` ${thu}/${tong}`), c.them && hoi(c.them, "Vì sao")),
    tu ? h("div", { class: "ct-tu" }, o, h("div", { class: "hang" }, n ? h("button", { type: "button", onclick: () => { TIN.tuGhi = null; veDuAn(); } }, "Xem lại các thẻ") : h("button", { type: "button", onclick: () => tra(null) }, "Bỏ qua"), xong))
      : h("div", { class: "ct-the" + (coHinh ? "" : " ct-chu") }, c.lua_chon.map((v, i) => { const link = c.link[i];
        return h("div", {}, h("button", { type: "button", onclick: () => tra(v) }, coHinh && nen(h("i", { class: "ct-anh" + (c.hinh[i]?.anh && !c.hinh[i].anh.includes("/scan/sheets/") ? " nguyen" : "") }), D.ten, c.hinh[i]?.anh), i === c.de_xuat && h("em", {}, "AI đề xuất"), h("b", {}, v), c.phu[i] && h("small", {}, c.phu[i])),
          link && h("button", { type: "button", class: "phang", title: link, onclick: () => goi("mo_link", { url: link }) }, "Nghe, xem thử ↗")); }),
      h("div", {}, h("button", { type: "button", onclick: () => { TIN.tuGhi = c.id; veDuAn(); $("#pt-tin .ct-tu textarea")?.focus(); } }, coHinh && h("i", { class: "ct-anh" }, hinh(VE.but)), h("b", {}, "Ý khác"), h("small", {}, "Bạn tự ghi")))));
}

// ---------- Ô nhắn ----------
function oNhan() {
  const ten = D.ten, o = h("textarea", { rows: "1", maxlength: "8000", "aria-label": "Tin nhắn", oninput: () => cao(), onkeydown: e => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); gui.click(); } else if (e.key === "Escape" && (!bang.hidden || TIN.sua)) { e.preventDefault(); e.stopPropagation(); dongCx(); thoiSua(); } } });
  const cao = () => { TIN.chu[ten] = o.value; gui.disabled = !o.value.trim(); o.style.height = "44px"; o.style.height = Math.min(o.scrollHeight, 132) + "px"; };
  const gui = nut(hinh(VE_GUI), async () => {
    const chu = o.value.trim(); if (!chu) return;
    if (await goi(TIN.sua === ten ? "sua_tin" : "hoi", { ten, chu }) !== undefined) { TIN.sua = null; TIN.chu[ten] = ""; if (o.isConnected) { o.value = ""; veSua(); } }
    dongCx(); setTimeout(() => { if (o.isConnected) { cao(); o.focus(); } });
  }, "tron ct-gui"); gui.title = gui.ariaLabel = "Gửi (Enter)";
  const them = x => { const p = o.selectionStart; o.setRangeText(x, p, o.selectionEnd, "end"); cao(); };
  const bang = h("div", { class: "ct-cx", role: "group", "aria-label": "Biểu cảm", hidden: true, onkeydown: e => { const b = [...bang.children], i = b.indexOf(document.activeElement), d = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: 8, ArrowUp: -8 }[e.key];
    if (d) { e.preventDefault(); b[(i + d + b.length) % b.length].focus(); } else if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); dongCx(); mo.focus(); } } }, CAM_XUC.map(x => h("button", { type: "button", onclick: () => them(x) }, x)));
  const dongCx = () => { bang.hidden = true; mo.ariaExpanded = "false"; };
  const mo = h("button", { type: "button", class: "tron ct-mx", "aria-label": "Biểu cảm", title: "Biểu cảm", "aria-expanded": "false", onclick: () => { bang.hidden = !bang.hidden; mo.ariaExpanded = String(!bang.hidden); if (!bang.hidden) bang.firstChild.focus(); } }, hinh(VE_CX));
  const dau = h("div", { class: "ct-sua", hidden: true }, h("span", {}, "Đang sửa tin vừa gửi"), h("button", { type: "button", class: "phang", onclick: () => thoiSua() }, "Thôi"));
  const veSua = () => { dau.hidden = TIN.sua !== ten; }, thoiSua = () => { if (TIN.sua !== ten) return; TIN.sua = null; o.value = ""; veSua(); cao(); o.focus(); };
  const khoi = h("div", { class: "ct-nhan" }, dau, h("div", { class: "ct-o" }, mo, o, gui, bang));
  khoi.addEventListener("focusout", e => { if (!bang.hidden && !khoi.contains(e.relatedTarget)) dongCx(); });
  khoi.sua = chu => { TIN.sua = ten; o.value = chu; veSua(); cao(); o.focus(); };
  khoi.goiY = chu => { o.placeholder = chu; };
  o.value = TIN.chu[ten] || ""; veSua(); setTimeout(cao);
  return khoi;
}
const suaTinCu = chu => $($("#chat").open ? "#chat .ct-nhan" : ".ct-nhan").sua(chu);
function doTin(e, ds) { // giữ chỗ đang đọc; đang ở cuối thì theo tin mới
  const cuoi = !e.firstChild || e.scrollTop + e.clientHeight >= e.scrollHeight - 60, cu = e.scrollTop;
  giuCho(e, () => thay(e, h("div", { class: "ct-day" }), ds)); e.scrollTop = cuoi ? e.scrollHeight : cu;
  for (const a of e.querySelectorAll("img")) a.onload = () => { if (cuoi) e.scrollTop = e.scrollHeight; };
}
const khoaTin = () => [D.hoi_dap, D.dang_hoi, D.dang_nhan, D.tin_cho, D.trang_thai, D.ket_qua, D.kq_ma];

// ---------- Cửa sổ AI ở các bước khác ----------
function moChat() {
  thay($("#chat"), h("h2", {}, CH.ai, hoi("AI trả lời câu hỏi, không sửa file. Muốn sửa phim thì dùng Ghi chú hoặc Cần sửa.")), h("div", { class: "ct-ds", role: "log" }), oNhan(), h("div", { class: "hang" }, h("button", { type: "button", onclick: () => $("#chat").close() }, "Đóng")));
  $("#chat").showModal(); veChat(); $("#chat textarea").focus(); veDuAn();
}
function veChat() {
  daDoc[D.ten] = dauLoi(); doTin($("#chat .ct-ds"), cacTin(false));
  $("#chat .ct-nhan").goiY(D.trang_thai === "dang_chay" || D.dang_hoi ? "AI đang làm, tin sẽ gửi khi xong lượt" : "Hỏi về phim này");
}

// ---------- Tab Phân tích ----------
const xepDuoc = () => D.giai_doan === "G2" && D.trang_thai === "cho_duyet" && !D.dang_hoi;
function veChatMan() {
  const nay = !xem.buoc || D.giai_doan === "G2";
  neuDoi("man", ["pt", D.ten, nay], () => { const m = khoa.man; khoa = { man: m }; dongLayer(); thay($("#chinh"), h("div", { class: "kb pt" }, h("div", { class: "pt-chat" }, h("div", { id: "pt-tin", class: "ct-ds", role: "log" }), nay && oNhan()), h("div", { class: "kb-cot", id: "pt-phai" }))); });
  daDoc[D.ten] = dauLoi();
  neuDoi("tin", [khoaTin(), go.chon, TIN.tuGhi], () => { doTin($("#pt-tin"), cacTin(true)); });
  if (nay) $(".pt .ct-nhan").goiY(D.dang_hoi ? "Nhắn tiếp, tin sẽ gửi khi AI trả lời xong" : "Nhắn cho AI, ví dụ: cho cảnh chợ dài hơn");
  neuDoi("phim", [D.phim, xepDuoc(), nay, go.chon, D.thong_bao, D.ket_qua, D.dang_hoi], vePhim);
}
async function xepLai(ids, focus) { // vẽ ngay, rồi mới báo máy
  const p = D.phim, co = Object.fromEntries([...p.canh, ...p.bo].map(c => [c.id, c])), ten = D.ten;
  D.phim = { ...p, canh: ids.map(i => co[i]), bo: Object.values(co).filter(c => !ids.includes(c.id)), nguoi_dung: true, hoan_tac: p.hoan_tac + 1 }; veDuAn();
  $(focus && `.pc[data-id="${focus}"]` || ".pc")?.focus();
  if (await goi("xep_canh", { ten, thu_tu: ids }) === undefined && D?.ten === ten) { D.phim = p; veDuAn(); }
}
let keoCanh = null;
function vePhim() {
  const e = $("#pt-phai"), p = D.phim, sua = xepDuoc(), nay = !xem.buoc || D.giai_doan === "G2", cuon = $(".pc-ds", e)?.scrollTop || 0, ids = p?.canh.map(c => c.id) || [];
  const cau = nay && D.ket_qua ? D.ket_qua.cau_hoi : [], con = conHoi(cau, go.chon).length, giay = p?.canh.reduce((a, c) => a + c.giay, 0);
  const chuyen = (i, j) => { if (j < 0 || j >= ids.length || i === j) return; const m = [...ids], [x] = m.splice(i, 1); m.splice(j, 0, x); xepLai(m, x); };
  const li = (c, i) => h("li", { class: "pc", "data-id": c.id, draggable: sua ? "true" : null, tabindex: "0", title: c.y || null, "aria-label": `Cảnh ${i + 1}: ${c.ten}${sua ? ". Alt và mũi tên lên xuống để đổi chỗ, Delete để bỏ" : ""}`,
    onkeydown: ev => { if (!sua || ev.target !== ev.currentTarget) return; const d = { ArrowUp: -1, ArrowDown: 1 }[ev.key];
      if (d) { ev.preventDefault(); if (ev.altKey) chuyen(i, i + d); else (d < 0 ? ev.currentTarget.previousElementSibling : ev.currentTarget.nextElementSibling)?.focus(); } else if (ev.key === "Delete") { ev.preventDefault(); boCanh(i); } },
    ondragstart: ev => { keoCanh = i; ev.dataTransfer.effectAllowed = "move"; ev.dataTransfer.setData("text/plain", c.ten); ev.currentTarget.classList.add("keo"); },
    ondragend: () => { keoCanh = null; for (const x of e.querySelectorAll(".keo, .tren, .duoi")) x.classList.remove("keo", "tren", "duoi"); },
    ondragover: ev => { if (keoCanh === null) return; const r = ev.currentTarget.getBoundingClientRect(), tren = ev.clientY < r.top + r.height / 2; ev.currentTarget.classList.toggle("tren", tren); ev.currentTarget.classList.toggle("duoi", !tren); },
    ondragleave: ev => ev.currentTarget.classList.remove("tren", "duoi"),
    ondrop: ev => { if (keoCanh === null) return; ev.preventDefault(); const k = keoCanh, r = ev.currentTarget.getBoundingClientRect(), dich = i + (ev.clientY < r.top + r.height / 2 ? 0 : 1); keoCanh = null; ev.currentTarget.classList.remove("tren", "duoi"); chuyen(k, dich > k ? dich - 1 : dich); } },
  nen(h("i", { class: "pc-anh" }, !c.anh && hinh(HINH.G3)), D.ten, c.anh), h("div", {}, h("b", {}, `${i + 1}. ${c.ten}`), h("small", { class: "mo" }, `${so(c.giay)} giây`)), sua && ids.length > 1 && h("button", { type: "button", class: "phang", "aria-label": `Bỏ cảnh ${c.ten}`, title: "Bỏ cảnh này", onclick: () => boCanh(i) }, "×"));
  const boCanh = i => { if (ids.length > 1) xepLai(ids.filter((_, j) => j !== i), ids[i + 1] || ids[i - 1]); };
  thay(e, h("div", { class: "pc-dau" }, h("h1", {}, p ? `${ids.length} cảnh, ${phutGiay(giay)}` : "Chưa có danh sách cảnh"), sua && p?.hoan_tac > 0 && Object.assign(nut(hinh(VE.ve), () => goi("xep_canh", { ten: D.ten }), "tron"), { title: "Hoàn tác", ariaLabel: "Hoàn tác" })),
    h("ul", { class: "pc-ds" }, p ? p.canh.map(li) : h("p", { class: "mo" }, "Dự án này làm từ bản trước. Nhắn AI nếu bạn muốn có danh sách cảnh để xếp."),
      p?.bo.length > 0 && [h("li", { class: "pc-bo mo" }, "Đã bỏ"), p.bo.map(c => h("li", { class: "pc-cu" }, h("span", {}, c.ten), sua && h("button", { type: "button", class: "phang", onclick: () => xepLai([...ids, c.id], c.id) }, "Đưa lại")))]),
    h("div", { class: "nut" }, D.thong_bao && nay && h("p", { class: "loi" }, D.thong_bao), nay ? [
      h("p", { class: "mo" }, D.dang_hoi ? "AI đang trả lời bạn" : con ? `Còn ${con} câu chưa chọn` : p?.nguoi_dung ? "Thứ tự này là của bạn, AI dựng theo" : p ? "Kéo cảnh để đổi thứ tự" : ""),
      con > 0 && h("button", { type: "button", onclick: () => { go.chon = chonHet(cau, go.chon); veDuAn(); } }, "Để AI chọn hết"),
      Object.assign(nut(DUYET.G2, duyetPhim, "lon" + (con || D.dang_hoi ? "" : " chinh")), { disabled: con > 0 || D.dang_hoi })]
      : h("button", { type: "button", class: "chinh lon", onclick: () => { xem.buoc = null; khoa = {}; veDuAn(); } }, "Về việc hiện tại")));
  $(".pc-ds", e).scrollTop = cuon;
}
const phutGiay = s => s < 60 ? `${Math.round(s)} giây` : `${phut(Math.round(s))} phút`;
async function duyetPhim() {
  if (TIN.chu[D.ten]?.trim() && !await hop("Còn tin chưa gửi", h("p", {}, "Duyệt luôn thì AI không nhận được tin này."), ["Quay lại", null], ["Duyệt luôn", true, "chinh"])) return;
  await duyet();
}

// ---------- Soát phụ đề ----------
const canSoat = () => !!D.phu_de && !D.phu_de.soat && "G3G4".includes(D.giai_doan) && !!D.brief.phu_de && D.brief.phu_de !== "khong";
async function moPhuDe() {
  const ten = D.ten, dong = D.phu_de.dong.map(x => [...x]), moc = s => `${phut(s)},${Math.floor(s * 10) % 10}`;
  const ul = h("ul", { class: "pd-ds" }, dong.map((x, i) => { const o = h("textarea", { rows: "2", "aria-label": `Phụ đề lúc ${moc(x[0])}`, oninput: () => { dong[i][2] = o.value; } }); o.value = x[2]; return h("li", {}, h("span", { class: "so mo" }, moc(x[0])), o); }));
  if (!await hop("Soát phụ đề", h("div", { class: "pd" }, h("p", { class: "mo" }, "Sửa chữ sai, xóa trắng dòng không cần.", hoi("Máy nghe có thể nhầm tên riêng, hoặc tự bịa chữ ở đoạn chỉ có nhạc. Chỉ chữ bạn đã soát mới được gắn vào phim.", "Vì sao phải soát")), dong.length ? ul : h("p", {}, "File phụ đề này không có dòng nào.")), ["Đóng", null], ["Đã soát, dùng bản này", true, "chinh"])) return;
  if (await goi("luu_phu_de", { ten, dong }) !== undefined) bao("Đã lưu phụ đề");
}
