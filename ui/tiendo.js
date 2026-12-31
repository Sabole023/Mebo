"use strict";
// Màn đang chạy: vòng phần trăm của cả phim, giờ dự kiến, danh sách việc. Mọi con số do app tính, ở đây chỉ vẽ.

const SVG = "http://www.w3.org/2000/svg";
function vong(p, lop = "") { // vòng tròn đầy dần; p từ 0 đến 1
  const s = document.createElementNS(SVG, "svg"); s.setAttribute("viewBox", "0 0 36 36"); s.setAttribute("class", "vong " + lop); s.setAttribute("aria-hidden", "true");
  for (const l of ["nen-v", "day-v"]) { const c = s.appendChild(document.createElementNS(SVG, "circle")); for (const [k, v] of [["cx", 18], ["cy", 18], ["r", 15.5], ["pathLength", 100], ["class", l]]) c.setAttribute(k, v); }
  datVong(s, p); return s;
}
const datVong = (s, p) => s.lastChild.setAttribute("stroke-dasharray", `${Math.max(.01, p * 100)} 100`);

let tienDo = null; // số mới nhất của lượt đang chạy
function khoiTienDo(...giua) { // giua: những thứ phải đứng yên, nên nằm trên danh sách việc
  return [h("div", { id: "tien-do" },
    h("div", { class: "vong-lon", role: "progressbar", "aria-label": "Cả phim", "aria-valuemin": "0", "aria-valuemax": "100" }, vong(0, "to"), h("b", { class: "so" }), h("small", {}, "cả phim")),
    h("div", { class: "gio-con" }, h("p", { class: "con" }), h("p", { class: "mo ca" }))), ...giua, h("ul", { class: "viec" })];
}
// Nhiều giai đoạn trong một lượt thì chỉ mở giai đoạn đang làm, các giai đoạn khác gọn thành một dòng
function dongViec(viec) {
  const nhom = [...new Set(viec.map(v => v.buoc))]; if (nhom.length < 2) return viec;
  const mo = (viec.find(v => v.tt === "dang") || viec.at(-1)).buoc;
  return nhom.flatMap(b => { const ds = viec.filter(v => v.buoc === b); if (b === mo) return ds;
    const x = ds.every(v => v.tt === "xong"); return [{ ma: b, ten: BUOC[b] || b, tt: x ? "xong" : "sap", phan: x ? 1 : 0, gon: true }]; });
}
function veTienDo() {
  const e = $("#tien-do"), t = tienDo, n = $("#phan-buoc"); if (n) n.textContent = t ? Math.floor(t.phan * 100) + "%" : "";
  if (!e) return; e.classList.toggle("cho", !t); $(".viec").hidden = !t; if (!t) return;
  const l = $(".vong-lon", e), pt = Math.floor(t.tong * 100); datVong(l.firstChild, t.tong); $("b", l).textContent = pt + "%"; l.setAttribute("aria-valuenow", pt);
  $(".con", e).textContent = t.tre ? "Lâu hơn dự kiến" : `Còn ${chuPhut(t.con)}`;
  $(".ca", e).textContent = [t.sua && "Lượt sửa thêm.", t.con_ca_phim && `Cả phim còn ${chuPhut(t.con_ca_phim)}, chưa kể lúc chờ bạn`].filter(Boolean).join(" ");
  const ul = $(".viec"), ds = dongViec(t.viec), TT_V = { xong: "đã xong", dang: "đang làm", sap: "sắp làm" };
  const khoa_ = JSON.stringify(ds.map(v => [v.ma, v.tt])); // chỉ dựng lại khi đổi trạng thái, để vòng chạy mượt
  if (ul.dataset.k !== khoa_) { ul.dataset.k = khoa_; thay(ul, ds.map(v => h("li", { class: v.tt, "aria-label": `${v.ten}, ${TT_V[v.tt]}` }, v.tt === "xong" ? hinh("M5 12.5l4.5 4.5L19 7", "tich") : vong(v.phan), h("span", {}, v.ten), h("b", { class: "so" })))); }
  [...ul.children].forEach((li, i) => { const v = ds[i], s = $(".vong", li); if (s) datVong(s, v.phan); $("b", li).textContent = v.tt === "dang" ? Math.floor(v.phan * 100) + "%" : ""; });
}
async function hoiTienDo() {
  if (xem.trang !== "du_an" || !D || D.trang_thai !== "dang_chay") { if (tienDo) { tienDo = null; veTienDo(); } return; }
  const ten = D.ten, t = await goiThang("tien_do", { ten }).catch(() => undefined);
  if (t === undefined || D?.ten !== ten) return;
  tienDo = t; veTienDo();
}
setInterval(() => { if (!document.hidden) hoiTienDo(); }, 1500);
