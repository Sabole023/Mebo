"use strict";
// Phím tắt của màn Tự chỉnh: danh sách lệnh, các bộ phím có sẵn, và bảng đổi phím.

const LENH_NHOM = { tl: "Timeline", xem: "Màn xem", cb: "Cơ bản", khac: "Khác" };
const LENH = [["cat", "tl", "Cắt tại kim"], ["cat_dau", "tl", "Cắt đầu"], ["cat_duoi", "tl", "Cắt đuôi"], ["xoa", "tl", "Xóa và khép lại"], ["xoa_trong", "tl", "Xóa, để chỗ trống"], ["tach", "tl", "Tách tiếng"], ["hut", "tl", "Bật tắt hút dính"],
  ["dung_hinh", "tl", "Đứng hình tại kim"], ["them_chu", "tl", "Thêm chữ"], ["phu_de", "tl", "Mở phụ đề"], ["chuyen_canh", "tl", "Mờ dần ở chỗ nối gần kim"], ["to", "tl", "Phóng to timeline"], ["nho", "tl", "Thu nhỏ timeline"], ["vua", "tl", "Vừa cả phim"],
  ["phat", "xem", "Phát hoặc dừng"], ["lui1", "xem", "Lùi 1 khung"], ["toi1", "xem", "Tới 1 khung"], ["lui10", "xem", "Lùi 10 khung"], ["toi10", "xem", "Tới 10 khung"], ["truoc", "xem", "Chỗ cắt trước"], ["sau", "xem", "Chỗ cắt sau"], ["dau", "xem", "Đầu phim"], ["cuoi", "xem", "Cuối phim"],
  ["moc", "cb", "Đặt hoặc bỏ mốc"], ["moc_truoc", "cb", "Mốc trước"], ["moc_sau", "cb", "Mốc sau"], ["chep_tt", "cb", "Chép thuộc tính"], ["dan_tt", "cb", "Dán thuộc tính"], ["hoan_tac", "cb", "Hoàn tác"], ["lam_lai", "cb", "Làm lại"], ["chon_het", "cb", "Chọn tất cả"], ["bo_chon", "cb", "Bỏ chọn"], ["bang_phim", "khac", "Mở bảng phím tắt"], ["tim", "khac", "Tìm clip"]];
const BO_TEN = { mebo: "Mebo", capcut: "CapCut", premiere: "Premiere", davinci: "DaVinci" };
const BO_PHIM = {
  mebo: { cat: "Ctrl+B", cat_dau: "Q", cat_duoi: "W", xoa: "Delete", xoa_trong: "Shift+Delete", tach: "Ctrl+Shift+S", hut: "N", to: "Ctrl+=", nho: "Ctrl+-", vua: "Shift+Z", phat: "Space", lui1: "Left", toi1: "Right", lui10: "Shift+Left", toi10: "Shift+Right", truoc: "Up", sau: "Down", dau: "Home", cuoi: "End",
    hoan_tac: "Ctrl+Z", lam_lai: "Ctrl+Shift+Z", chon_het: "Ctrl+A", bo_chon: "Escape", dung_hinh: "Shift+F", them_chu: "T", phu_de: "Shift+T", chuyen_canh: "Ctrl+T", moc: "K", moc_truoc: "Shift+Up", moc_sau: "Shift+Down", chep_tt: "Ctrl+Alt+C", dan_tt: "Ctrl+Alt+V", bang_phim: "Shift+/", tim: "Ctrl+F" },
  capcut: {}, // bộ Mebo vốn theo CapCut
  premiere: { cat: "Ctrl+K", xoa: "Shift+Delete", xoa_trong: "Delete", tach: "Ctrl+L", hut: "S", to: "=", nho: "-", vua: "\\", bo_chon: "Ctrl+Shift+A", them_chu: "Ctrl+T", chuyen_canh: "Ctrl+D" },
  davinci: { cat: "Ctrl+\\", cat_dau: "Shift+[", cat_duoi: "Shift+]", xoa_trong: "Backspace", tach: "Ctrl+Alt+L" } };
const phimBang = p => ({ ...BO_PHIM.mebo, ...BO_PHIM[p.bo], ...p.rieng });
const PHIM_MA = { Minus: "-", Equal: "=", BracketLeft: "[", BracketRight: "]", Backslash: "\\", Slash: "/", Comma: ",", Period: ".", Semicolon: ";", Quote: "'", Backquote: "`", ArrowLeft: "Left", ArrowRight: "Right", ArrowUp: "Up", ArrowDown: "Down", NumpadAdd: "=", NumpadSubtract: "-" };
function phimCua(e) { // theo vị trí phím, nên bộ gõ tiếng Việt đang bật vẫn đúng
  const c = e.code || "", k = PHIM_MA[c] || (/^Key[A-Z]$/.test(c) ? c[3] : /^(Digit|Numpad)\d$/.test(c) ? c.at(-1) : /^(F\d+|Space|Delete|Backspace|Home|End|PageUp|PageDown|Escape|Enter|Tab|Insert)$/.test(c) ? c : "");
  return k && (e.ctrlKey || e.metaKey ? "Ctrl+" : "") + (e.altKey ? "Alt+" : "") + (e.shiftKey ? "Shift+" : "") + k;
}
const phimLenh = (p, to) => { const b = phimBang(p); return to ? LENH.find(([id]) => b[id] === to)?.[0] ?? null : null; };
function phimDoi(p, id, to) { // đặt phím; lệnh khác đang giữ phím này thì mất phím
  const cu = phimLenh(p, to), rieng = { ...p.rieng, [id]: to }; if (cu && cu !== id) rieng[cu] = "";
  const goc = phimBang({ bo: p.bo, rieng: {} }); for (const k of Object.keys(rieng)) if (rieng[k] === goc[k]) delete rieng[k];
  return { bo: p.bo, rieng };
}
const phimChu = s => s ? s.replace("Left", "←").replace("Right", "→").replace("Up", "↑").replace("Down", "↓").replace("Space", "Phím cách").replace("Escape", "Esc").split("+").join(" ") : "Chưa đặt";
if (typeof module !== "undefined") module.exports = { BO_PHIM, LENH, phimBang, phimChu, phimCua, phimDoi, phimLenh };

let phimBat = null; // lệnh đang chờ bấm phím mới
function moPhim(lay, dat) { // lay(): bộ phím hiện tại; dat(p): lưu bộ mới
  let nhom = "tl", xung = null; const than = h("div", { class: "bp" });
  const luu = p => { dat(p); xung = null; phimBat = null; ve(); };
  const ve = () => { const p = lay(), b = phimBang(p), goc = phimBang({ bo: p.bo, rieng: {} });
    thay(than, h("div", { class: "bp-tren" }, h("div", { class: "bp-tab" }, Object.entries(LENH_NHOM).map(([k, chu]) => h("button", { type: "button", "aria-pressed": String(k === nhom), onclick: () => { nhom = k; phimBat = xung = null; ve(); } }, chu))),
        h("select", { "aria-label": "Bộ phím", onchange: e => luu({ bo: e.target.value, rieng: {} }) }, Object.entries(BO_TEN).map(([k, chu]) => h("option", { value: k, selected: k === p.bo }, `Bộ phím ${chu}`)))),
      h("div", { class: "bp-ds" }, LENH.filter(([, n]) => n === nhom).map(([id, , chu]) => h("div", { class: "bp-hang" }, h("span", {}, chu),
        id in p.rieng && h("button", { type: "button", class: "phang", title: `Về phím gốc: ${phimChu(goc[id])}`, "aria-label": `Đưa ${chu} về phím gốc`, onclick: () => luu(phimDoi(p, id, goc[id])) }, hinh(VE.ve)),
        h("button", { type: "button", class: "bp-phim" + (phimBat === id ? " cho" : "") + (b[id] ? "" : " trong"), "data-lenh": id, onclick: () => { phimBat = phimBat === id ? null : id; xung = null; ve(); } }, phimBat === id ? "Bấm phím mới" : phimChu(b[id]))))),
      h("p", { class: "bp-tin" }, xung ? [`${phimChu(xung.to)} đang dùng cho ${LENH.find(([x]) => x === xung.cu)[2]}. `, h("button", { type: "button", class: "chinh", onclick: () => luu(phimDoi(p, xung.id, xung.to)) }, "Vẫn dùng")] : phimBat ? "Bấm tổ hợp phím, hoặc bấm lại vào ô để thôi." : "Bấm vào một phím để đổi."));
    if (phimBat) $(".bp-phim.cho", than)?.focus(); else if (xung) $(".bp-tin button", than)?.focus();
  };
  than.onkeydown = e => { if (!phimBat) return; e.preventDefault(); e.stopPropagation(); const to = phimCua(e); if (!to) return; const cu = phimLenh(lay(), to); if (cu && cu !== phimBat) { xung = { id: phimBat, to, cu }; phimBat = null; ve(); } else luu(phimDoi(lay(), phimBat, to)); };
  ve(); const chuyen = async () => { const o = h("textarea", { "aria-label": "Bộ phím dạng chữ", spellcheck: false }); o.value = JSON.stringify(lay());
    if (!await hop("Chép hoặc dán bộ phím", h("div", { class: "luu-moc" }, h("p", { class: "mo" }, "Chép đoạn chữ này sang máy khác, hoặc dán đoạn của người khác vào đây."), o), ["Hủy", null], ["Dùng bộ này", true, "chinh"])) return moPhim(lay, dat);
    try { const p = JSON.parse(o.value); if (!BO_PHIM[p.bo] || typeof p.rieng !== "object") throw 0; await dat({ bo: p.bo, rieng: p.rieng }); } catch { bao("Đoạn chữ này không phải bộ phím", true); } moPhim(lay, dat); };
  return hop("Phím tắt", than, ["Chép hoặc dán", "chuyen"], ["Đặt lại", "lai"], ["Đóng", null, "chinh"]).then(v => { phimBat = null; if (v === "lai") { dat({ bo: lay().bo, rieng: {} }); return moPhim(lay, dat); } if (v === "chuyen") return chuyen(); });
}
