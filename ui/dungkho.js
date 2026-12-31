"use strict";
// Kho dùng chung của màn Tự chỉnh: âm thanh và sticker đi kèm, ngăn Của tôi, nút Thêm.

let TK_DS = null, TK_NGHE = null; // danh sách trong kho; tiếng đang nghe thử
async function tkLay() { const T = TD, ds = await goi("kho_chung"); if (!ds) return; TK_DS = ds; if (TD === T && T && "as".includes(T.tab)) veKhoDung(); }
function tkO(loai, q) { // các ô của kho chung, chia theo nhóm
  if (!TK_DS) { tkLay(); return []; } const nhom = {}; q = tpBoDau(q); for (const x of TK_DS) if (x.loai === loai && (!q || tpBoDau(`${x.ten} ${x.nhom}`).includes(q))) (nhom[x.nhom] ||= []).push(x);
  return Object.entries(nhom).map(([ten, ds]) => [h("h3", { class: "td-nhom" }, ten), ds.map(x => h("div", { class: "td-the" + (loai === "am" ? " tieng" : ""), title: x.ten, "data-chung": x.ma }, h("i", { class: "td-khung" }, loai === "am" ? hinh(VE.nhac) : h("img", { src: `../kho/${x.ma}`, alt: "", loading: "lazy", draggable: "false" })), h("span", {}, x.ten),
    x.rieng && h("button", { type: "button", class: "td-bo", title: "Bỏ khỏi Của tôi", "aria-label": `Bỏ ${x.ten} khỏi Của tôi` }, "×"), h("button", { type: "button", class: "td-them", title: "Thêm vào chỗ kim", "aria-label": `Thêm ${x.ten} vào chỗ kim` }, hinh("M5 12h14M12 5v14"))))]);
}
function tkNghe(the) { // bấm vào một tiếng để nghe thử, bấm lại để dừng
  const ma = the.dataset.chung, x = TK_DS?.find(y => y.ma === ma); if (x?.loai !== "am") return; const cu = TK_NGHE; tkThoi(); if (cu?.ma === ma) return;
  const a = new Audio(`../kho/${ma}`); TK_NGHE = { ma, a, the }; the.classList.add("nghe"); TD.X.dung(); a.onended = () => { if (TK_NGHE?.a === a) tkThoi(); }; a.onerror = () => { if (TK_NGHE?.a === a) { tkThoi(); bao("Không mở được tiếng này", true); } }; a.play().catch(() => {});
}
function tkThoi() { if (!TK_NGHE) return; TK_NGHE.a.pause(); TK_NGHE.the.classList.remove("nghe"); TK_NGHE = null; }
async function tkThem() {
  const v = await hop("Thêm vào Của tôi", h("p", {}, "Âm thanh, PNG, GIF, ảnh. Chỉ nằm trên máy này và dùng được cho mọi phim."), ["Hủy", null], ["Chọn folder", "folder"], ["Chọn file", "file", "chinh"]); if (!v) return;
  const r = await goi("them_kho", { folder: v === "folder" }); if (!r) return; TK_DS = null; await tkLay(); bao(r.moi ? `Đã thêm ${r.moi} món` + (r.bo ? `, bỏ qua ${r.bo} file không dùng được` : "") : r.bo ? "Không có file nào dùng được" : "Đã có sẵn trong Của tôi");
}
async function tkBo(ma) { const x = TK_DS.find(y => y.ma === ma); if (!await hop("Bỏ khỏi Của tôi?", h("p", {}, `“${x.ten}” sẽ bị xóa khỏi kho của Mebo. File gốc và phim đã dùng không đổi.`), ["Hủy", null], ["Bỏ", true, "chinh"])) return; tkThoi(); await goi("bo_kho", { ma }); TK_DS = null; tkLay(); }
