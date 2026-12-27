"use strict";
// Câu hỏi của AI: trọn màn hình, mỗi lần một câu, chọn bằng thẻ như trò chơi. Chọn ở đây chưa gửi gì cho AI.
let cauDang = 0, tuGo = false; // câu đang xem; đang mở ô Ý khác

function moCauHoi() {
  const ds = D.ket_qua?.cau_hoi || [], con = conHoi(ds, go.chon); if (!ds.length) return;
  cauDang = con.length ? ds.findIndex(c => c.id === con[0]) : 0; tuGo = false;
  const d = $("#cau-hoi"); veCauHoi(); if (!d.open) d.showModal(); $("h1", d).focus();
}
function dongCauHoi() { const d = $("#cau-hoi"); if (d.open) d.close(); thay(d); }
function sangCau(i) {
  const ds = D.ket_qua.cau_hoi, con = conHoi(ds, go.chon);
  if (i >= ds.length) { // hết lượt thì quay về câu còn thiếu, không còn thì về phim
    if (!con.length) { dongCauHoi(); return veDuAn(); }
    i = ds.findIndex(c => c.id === con[0]);
  }
  cauDang = Math.max(0, i); tuGo = false; veCauHoi(); $("#cau-hoi h1").focus();
}
function traCau(c, v, khac = false) { go.chon[c.id] = v; go.khac[c.id] = khac; sangCau(cauDang + 1); }

function veCauHoi() {
  const ds = D.ket_qua.cau_hoi, c = ds[cauDang], n = c.lua_chon.length, daKhac = !!go.khac[c.id], chon = go.chon[c.id], coHinh = c.hinh.some(Boolean);
  const dai = (chu, nguong) => chu.length > nguong ? " chu-dai" : ""; // AI viết dài thì chữ nhỏ lại, vẫn hiện đủ
  const link = i => c.link[i] || c.lua_chon[i].match(/https?:\/\/[^\s|<>"]+/)?.[0];
  const the = c.lua_chon.map((v, i) => {
    const o = c.hinh[i], anh = coHinh && h("div", { class: "lc-hinh" + (o?.anh && !o.anh.includes("/scan/sheets/") ? " nguyen" : "") });
    if (o?.anh) nen(anh, D.ten, o.anh);
    return h("div", { class: "lc-o" + (link(i) ? " co-link" : "") }, h("button", { type: "button", class: "lc-the" + (coHinh ? "" : " khong-hinh"), "aria-pressed": String(!daKhac && chon === v), onclick: () => traCau(c, v) },
      anh, h("span", { class: "lc-so", "aria-hidden": "true" }, String(i + 1)), i === c.de_xuat && h("span", { class: "lc-nhan" }, `${CH.ai} chọn`), h("b", { class: "lc-ten" + dai(v, 26) }, v), c.phu[i] && h("small", {}, c.phu[i])),
      link(i) && h("button", { type: "button", class: "lc-link", title: link(i), onclick: () => goi("mo_link", { url: link(i) }) }, "Nghe, xem thử ↗"));
  });
  const o = h("textarea", { "aria-label": "Câu trả lời của bạn", placeholder: n ? "Ghi ý của bạn" : "Gõ câu trả lời" });
  o.value = daKhac || !n ? chon || "" : "";
  const xong = h("button", { type: "button", class: "chinh", disabled: !o.value.trim(), onclick: () => traCau(c, o.value.trim(), n > 0) }, "Dùng ý này");
  o.oninput = () => (xong.disabled = !o.value.trim());
  o.onkeydown = e => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); if (!xong.disabled) xong.click(); } else if (e.key === "Escape" && tuGo) { e.preventDefault(); e.stopPropagation(); tuGo = false; veCauHoi(); } };
  const go_ = (...nutThem) => h("div", { class: "lc-go" }, o, h("div", { class: "hang" }, nutThem, xong));
  if (n) the.push(h("div", { class: "lc-o" }, h("button", { type: "button", class: "lc-the" + (coHinh ? "" : " khong-hinh"), "aria-pressed": String(daKhac), onclick: () => { tuGo = true; veCauHoi(); $("#cau-hoi textarea").focus(); } },
    coHinh && h("div", { class: "lc-hinh trong" }, hinh(VE.but)), h("span", { class: "lc-so", "aria-hidden": "true" }, String(n + 1)), h("b", { class: "lc-ten" }, "Ý khác"), h("small", {}, daKhac ? chon : "Bạn tự ghi"))));

  const than = !n ? go_(h("button", { type: "button", onclick: () => traCau(c, null) }, "Bỏ qua")) : tuGo ? go_(h("button", { type: "button", onclick: () => { tuGo = false; veCauHoi(); } }, "Xem lại các thẻ"))
    : h("div", { class: "lc-luoi" + (coHinh ? "" : " khong-hinh") }, the);
  thay($("#cau-hoi"), h("div", { class: "ch-dau" }, h("button", { type: "button", class: "co-hinh", onclick: () => cauDang ? sangCau(cauDang - 1) : lui() }, hinh(VE.lui), h("span", {}, cauDang ? "Câu trước" : "Quay lại")),
      h("div", { class: "ch-vach", role: "img", "aria-label": `Câu ${cauDang + 1} trên ${ds.length}` }, ds.map((x, i) => h("i", { class: i === cauDang ? "nay" : conHoi([x], go.chon).length ? "" : "qua" }))),
      h("button", { type: "button", onclick: () => { go.chon = chonHet(ds, go.chon); sangCau(ds.length); } }, `Để ${CH.ai} chọn hết`)),
    h("h1", { tabindex: "-1", class: dai(c.hoi, 60).trim() }, coLink(c.hoi), c.them && hoi(c.them, "Vì sao")), h("div", { class: "ch-than" }, than),
    h("p", { class: "mo ch-chan" }, n && !tuGo ? `Bấm thẻ, hoặc phím 1 đến ${n + 1}` : ""));
  if (coHinh && !tuGo) { // hình lấy theo giây trong bản dựng mới nhất
    const src = cacBan("G3")[0], cho = c.hinh.map((x, i) => [x, i]).filter(([x]) => x?.giay !== undefined), oHinh = document.querySelectorAll("#cau-hoi .lc-hinh");
    if (src && cho.length) chupKhung(media(D.ten, src), cho.map(([x]) => x.giay), (k, a) => thay(oHinh[cho[k][1]], chepKhung(a)), () => oHinh[0].isConnected);
  }
}
const lui = () => { dongCauHoi(); veDuAn(); };
document.getElementById("cau-hoi").addEventListener("cancel", e => { e.preventDefault(); lui(); });
document.getElementById("cau-hoi").addEventListener("keydown", e => {
  if (e.repeat || e.ctrlKey || e.altKey || e.metaKey || e.target.closest("textarea") || !/^[1-9]$/.test(e.key)) return;
  const t = document.querySelectorAll("#cau-hoi .lc-the")[+e.key - 1]; if (t) { e.preventDefault(); t.click(); }
});
