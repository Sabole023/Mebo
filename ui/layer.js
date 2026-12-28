"use strict";
// Các layer hình và tiếng của bản dựng. Dùng chung thẻ video đang có trên màn phim, nên ra vào không mất chỗ đang xem.

// ---------- Lấy hình từ video ----------
const khungDaLay = new Map(); // "địa chỉ|giây" -> canvas, để dải cảnh, layer và thẻ câu hỏi không phải lấy hai lần
async function chupKhung(src, giay, nhan, con = () => true) { // gọi nhan(i, canvas) cho từng giây lấy được
  const thieu = [];
  giay.forEach((g, i) => { const c = khungDaLay.get(`${src}|${g}`); c ? nhan(i, c) : thieu.push([g, i]); });
  if (!thieu.length) return;
  if (khungDaLay.size > 400) khungDaLay.clear();
  const v = h("video", { preload: "auto", src }), cho = ten => new Promise((xong, hong) => { v.addEventListener(ten, xong, { once: true }); setTimeout(hong, 8000); });
  v.muted = true;
  try {
    if (v.readyState < 1) await cho("loadedmetadata");
    for (const [g, i] of thieu) {
      if (!con()) break;
      if (g > v.duration + .5) continue;
      const toi = Math.max(0, Math.min(g, v.duration - .05)), den = cho("seeked");
      const hien = new Promise(r => { const xem = (_, m) => Math.abs(m.mediaTime - toi) < .2 ? r(true) : v.requestVideoFrameCallback(xem); v.requestVideoFrameCallback(xem); });
      v.currentTime = toi; await den; const kip = await Promise.race([hien, new Promise(r => setTimeout(r, 400))]); // tua xong chưa chắc khung hình đã hiện, chép ngay thì được hình trống
      const a = h("canvas", { "aria-hidden": "true" }); a.height = 240; a.width = Math.max(1, Math.round(240 * v.videoWidth / v.videoHeight));
      a.getContext("2d").drawImage(v, 0, 0, a.width, a.height); if (kip) khungDaLay.set(`${src}|${g}`, a); nhan(i, a); // chưa chắc có hình thì không giữ, lần sau lấy lại
    }
  } catch { /* không lấy được hình thì ô để trơn, vẫn dùng được */ }
  v.removeAttribute("src"); v.load();
}
const chepKhung = a => { const b = a.cloneNode(); b.getContext("2d").drawImage(a, 0, 0); return b; };
function traiHinh(e, a) { // lặp hình cho kín bề ngang của đoạn
  const w = Math.max(8, e.clientHeight * a.width / a.height);
  thay(e, Array.from({ length: Math.min(12, Math.max(1, Math.ceil(e.clientWidth / w))) }, () => chepKhung(a)), [...e.children].filter(x => x.tagName !== "CANVAS"));
}
// kế hoạch lệch độ dài với bản đang xem thì không vẽ, để khỏi chỉ sai chỗ
const khopBan = v => !!daiNay() && v.duration > 0 && Math.abs(daiNay().dai - v.duration) <= Math.max(1, v.duration * .03);
// Kéo để tua: o là vùng bấm, phan(e) trả vị trí từ 0 đến 1
function keoTua(o, v, phan) {
  const toi = e => { if (v.duration) { v.currentTime = Math.min(1, Math.max(0, phan(e))) * v.duration; v.nhip?.(); } };
  o.onpointerdown = e => { if (e.button || e.target.closest("button")) return; o.setPointerCapture(e.pointerId); toi(e); o.onpointermove = toi; };
  o.onpointerup = o.onpointercancel = () => (o.onpointermove = null);
}

// ---------- Hình sóng ----------
let songDa = { khoa: null, hen: null };
function laySong() { // một lần cho mỗi bản dựng
  const khoa = JSON.stringify([D.ten, Object.entries(daiNay().lop).filter(([t]) => t[0] === "A")]);
  if (songDa.khoa !== khoa) songDa = { khoa, hen: goiThang("song", { ten: D.ten, video }).catch(() => ({})) };
  return songDa.hen;
}
function mucTai(muc, t) { // dB cộng thêm ở giây t của đoạn, nối thẳng giữa các mốc như lúc xuất
  if (!muc.length || t <= muc[0][0]) return muc[0]?.[1] ?? 0;
  for (let i = 1; i < muc.length; i++) if (t < muc[i][0]) { const [a, x] = muc[i - 1], [b, y] = muc[i]; return x + (y - x) * (t - a) / (b - a); }
  return muc.at(-1)[1];
}
function veSong(e, c, ds, dinh) {
  const n = ds.length, k = Math.max(1, Math.ceil(n / 500)), tren = [], duoi = [];
  for (let i = 0; i < n; i += k) {
    const y = Math.min(48, Math.max(...ds.slice(i, i + k)) * 10 ** ((c.gain + mucTai(c.muc, i / 20)) / 20) / dinh * 48), x = (i / Math.max(1, n - k) * 1000).toFixed(1);
    tren.push(`${x} ${(50 - y).toFixed(1)}`); duoi.unshift(`${x} ${(50 + y).toFixed(1)}`);
  }
  const s = svg("svg", { viewBox: "0 0 1000 100", preserveAspectRatio: "none", "aria-hidden": "true" }, svg("path", { d: `M${tren.join("L")}L${duoi.join("L")}Z` }));
  if (c.muc.length) { // mức nhạc lên xuống
    const p = [[0, mucTai(c.muc, 0)], ...c.muc.filter(([t]) => t > 0 && t < c.dai), [c.dai, mucTai(c.muc, c.dai)]];
    s.append(svg("path", { class: "muc", d: "M" + p.map(([t, d]) => `${(t / c.dai * 1000).toFixed(1)} ${Math.min(96, Math.max(4, 20 - d * 2.5)).toFixed(1)}`).join("L") }));
  }
  e.prepend(s);
}

// ---------- Vẽ ----------
const CAO = { "Hình": 2, "Chữ": .8, "Hình chồng": 1, "Tiếng thật": 1.1, "Nhạc": 1.4, "Hiệu ứng": .8 }, LOP = { "Chữ": "chu-l", "Tiếng thật": "tieng-l", "Nhạc": "nhac-l", "Hiệu ứng": "hieu-l" };
const HINH_L = { "Hình": "M4 5h16v14H4zM4 15l5-4l4 3l3-2l4 3", "Chữ": "M5 7V5h14v2M12 5v14M9.500 19h5", "Hình chồng": "M8 8h12v12H8zM4 16V4h12", "Tiếng thật": "M4 9.500v5h3.500L12 18.500v-13L7.500 9.500zM16 9a4.200 4.200 0 0 1 0 6",
  "Nhạc": "M9 18V6l10-2v12M9 18a2.500 2.500 0 1 1-5 0a2.500 2.500 0 0 1 5 0zM19 16a2.500 2.500 0 1 1-5 0a2.500 2.500 0 0 1 5 0z", "Hiệu ứng": "M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.500 2.500M15.500 15.500L18 18M18 6l-2.500 2.500M8.500 15.500L6 18" };
function veLayer(noi, v) {
  if (!khopBan(v)) return thay(noi, h("p", { class: "mo lop-trong" }, "Bản này không có thông tin layer."));
  const n = v.duration, lop = daiNay().lop, track = tenTrack(lop), thuoc = h("div", { class: "thuoc" }), tin = h("span", { class: "l-tin" }), trong = h("div", { class: "l-trong" }), cuon = h("div", { class: "layer" }, trong);
  const dat = (e, c) => { e.style.left = c.dau / n * 100 + "%"; e.style.width = c.dai / n * 100 + "%"; return e; }, oTieng = {}, thieu = [];
  let chon = null;
  const hang = track.map(({ ma, ten }) => {
    const doan = lop[ma].map(c => {
      const e = dat(h("div", { class: "l-doan", title: c.ten }), c);
      if (ma[0] === "A") (oTieng[ma] ||= []).push(e);
      if (ma[0] === "V" && ten !== "Chữ") { nen(e, D.ten, c.anh); if (!c.anh) thieu.push([c, e]); }
      if (ma !== "V1" && ma !== "A1") e.append(h("span", {}, c.ten));
      e.addEventListener("pointerdown", () => { chon?.classList.remove("chon"); (chon = e).classList.add("chon"); tin.textContent = `${c.file}, dài ${so(c.dai)} giây, bắt đầu ở ${phut(c.dau)}`; });
      return e;
    });
    return h("div", { class: `l-hang ${LOP[ten] || ""}` }, h("div", { class: "l-ten", title: `${ten}, track ${ma}` }, hinh(HINH_L[ten]), h("span", {}, ten), h("small", {}, ma)), h("div", { class: "l-day" }, doan));
  });
  thay(trong, h("div", { class: "l-hang l-ghi" }, h("div", { class: "l-ten" }), h("div", { class: "l-day" })), h("div", { class: "l-hang l-thuoc" }, h("div", { class: "l-ten" }), thuoc), hang, h("div", { class: "vung", hidden: true }), h("i", { class: "l-kim" }));
  trong.style.gridTemplateRows = "auto auto " + track.map(t => `minmax(${t.ma === "V1" ? 44 : 28}px, ${CAO[t.ten]}fr)`).join(" ");
  let z = 1; const keThuoc = () => veThuoc(thuoc, v, (cuon.clientWidth - 134) * z);
  const phong = moi => { const giua = v.currentTime / n; z = Math.min(8, Math.max(1, moi)); trong.style.setProperty("--z", z); bot.disabled = z === 1; themZ.disabled = z === 8; const d = cuon.clientWidth - 134; cuon.scrollLeft = giua * d * z - d / 2; keThuoc(); };
  new ResizeObserver(keThuoc).observe(cuon);
  const bot = h("button", { type: "button", "aria-label": "Thu nhỏ", title: "Thu nhỏ", onclick: () => phong(z / 2) }, hinh("M5 12h14")), themZ = h("button", { type: "button", "aria-label": "Phóng to", title: "Phóng to (Ctrl và lăn chuột)", onclick: () => phong(z * 2) }, hinh("M5 12h14M12 5v14"));
  cuon.addEventListener("wheel", e => { if (e.ctrlKey) { e.preventDefault(); phong(e.deltaY < 0 ? z * 1.25 : z / 1.25); } }, { passive: false });
  keoTua(trong, v, e => { const r = $(".l-day", trong).getBoundingClientRect(); return (e.clientX - r.left) / r.width; });
  thay(noi, cuon, h("div", { class: "l-chan" }, tin, bot, themZ));
  phong(1); nhipLayer(v); veMoc(); capDoan(v);
  chupKhung(v.src, thieu.map(([c]) => c.dau + c.dai / 2), (i, a) => traiHinh(thieu[i][1], a), () => trong.isConnected);
  laySong().then(d => { if (!trong.isConnected) return;
    for (const [ma, es] of Object.entries(oTieng)) {
      const ds = d?.[ma] || [], dinh = Math.max(1e-6, ...lop[ma].map((c, i) => ds[i] ? ds[i].reduce((m, x, j) => Math.max(m, x * 10 ** ((c.gain + mucTai(c.muc, j / 20)) / 20)), 0) : 0));
      es.forEach((e, i) => ds[i] && veSong(e, lop[ma][i], ds[i], dinh));
    } });
}
function nhipLayer(v) {
  const p = v.duration ? v.currentTime / v.duration : 0;
  for (const e of document.querySelectorAll(".l-trong")) {
    e.style.setProperty("--p", p); const c = e.parentNode, d = c.clientWidth - 134, x = p * (e.clientWidth - 134);
    if (!v.paused && e.clientWidth > c.clientWidth + 2 && (x < c.scrollLeft || x > c.scrollLeft + d - 20)) c.scrollLeft = x - 40;
  }
  for (const e of document.querySelectorAll("#lop-lon .thanh-doan")) e.nhip();
  const g = $("#lop-gio"); if (g) g.textContent = `${phut(v.currentTime)} / ${phut(v.duration)}`;
  const b = $("#lop-phat"); if (b && b.dataset.chay !== String(!v.paused)) { b.dataset.chay = !v.paused; thay(b, hinh(v.paused ? VE.phat : VE.dung, v.paused ? "dac" : "dam"), h("span", {}, v.paused ? "Phát" : "Dừng")); }
}

// ---------- Màn chỉ có layer ----------
function moLayer() {
  const v = $("#giua-man video"), d = $("#lop-lon"); if (!v?.duration || d.open) return;
  const noi = h("div", { class: "cho-lop" });
  thay(d, h("div", { class: "lop-dau" }, h("button", { type: "button", class: "chinh co-hinh", onclick: dongLayer }, hinh(VE.lui), h("span", {}, "Quay lại phim")), h("h1", {}, "Các layer"), h("span", { id: "lop-gio", class: "so" }),
    h("button", { type: "button", id: "lop-phat", class: "co-hinh", title: "Phát hoặc dừng (phím cách)", onclick: () => v.onclick() })), thanhDoan(v), noi);
  d.showModal(); veLayer(noi, v);
}
function dongLayer() { const d = $("#lop-lon"); if (d.open) d.close(); thay(d); }
