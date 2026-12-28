"use strict";
// Timecode, đánh dấu đoạn (mark in, mark out) và chọn bản quay ở bước Dựng phim.

let DOAN = { khoa: "", vao: null, ra: null };
const doanNay = () => { const k = `${D.ten}|${video}`; if (DOAN.khoa !== k) DOAN = { khoa: k, vao: null, ra: null }; return DOAN; };
const doanDu = () => { const d = doanNay(); return d.vao !== null && d.ra !== null ? d : null; };

// ---------- Bản quay ----------
const clipNay = t => { const v1 = daiNay()?.lop.V1 || [], i = doanTai(v1, t); return i < 0 ? null : { i, c: v1[i], k: D.canh.find(k => k.file_nay === v1[i].goc) }; };
const banQuay = k => k?.ma ? D.canh.filter(c => c.ma === k.ma && c.loai === "video").sort((a, b) => soTen.compare(a.ma_day, b.ma_day)) : [];
async function moBanQuay(v) {
  const x = clipNay(v.currentTime), ds = banQuay(x?.k), ten = D.ten, vid = video; if (ds.length < 2) return;
  v.pause();
  const dung = new Set(daiNay().lop.V1.map(c => c.goc)); let chon = x.k.id;
  const san = h("div", { class: "bq-san" }), hang = h("div", { class: "bq-hang", role: "group", "aria-label": "Các bản quay" }), nutDung = h("button", { type: "button", class: "chinh" }, "Dùng bản này");
  const xem = async id => { // bấm là xem ngay
    chon = id; ve(); const c = ds.find(c => c.id === id); thay(san, h("p", { class: "mo" }, "Đang mở clip..."));
    try { const p = await goiThang("xem_clip", { ten, id }); if (chon !== id || !san.isConnected) return;
      const o = h("video", { src: media(ten, p), controls: true, tabIndex: -1 }); if (id === x.k.id && c.giay >= x.c.vao) o.onloadedmetadata = () => (o.currentTime = Math.min(o.duration, x.c.vao)); thay(san, o); o.play().catch(() => {}); }
    catch (e) { if (chon === id) thay(san, h("p", { class: "loi" }, e.message)); }
  };
  const ve = () => { nutDung.disabled = chon === x.k.id; thay(hang, ds.map(c => h("button", { type: "button", class: "bq", "aria-pressed": String(c.id === chon), title: lyDo(c) || null, onclick: () => xem(c.id) },
    nen(h("span", { class: "bq-hinh" }), ten, c.anh), h("b", {}, c.ma_day), h("small", { class: "mo" }, c.id === x.k.id ? "ở đoạn này" : dung.has(c.file_nay) ? "đang dùng chỗ khác" : phut(c.giay))))); };
  ve(); setTimeout(() => xem(chon));
  const kq = await hop(`Cảnh ${x.k.ma}: ${ds.length} bản quay`, dong => { nutDung.onclick = () => dong(chon); return h("div", { class: "luu-moc" }, san, hang, nutDung); }, ["Đóng", null]);
  const moi = ds.find(c => c.id === kq); if (!moi) return;
  for (const g of chuaGui()) if (g.video === vid && g.den && g.loi.startsWith("Đổi sang bản quay") && Math.abs(g.giay - x.c.dau) < .02) await goi("xoa_ghi_chu", { ten, id: g.id }); // đổi ý thì chỉ giữ lần chọn sau
  if (await goi("them_ghi_chu", { ten, video: vid, giay: x.c.dau, den: x.c.dau + x.c.dai, loi: `Đổi sang bản quay ${moi.ma_day} (${moi.file_nay}), giữ nguyên độ dài đoạn này.` }) !== undefined) bao(`Đã ghi: đổi sang ${moi.ma_day}`);
}

// ---------- Thanh timecode ----------
const NHANH = [["Bỏ đoạn này", "Bỏ đoạn này khỏi phim."], ["Đổi cảnh khác", "Đổi đoạn này sang cảnh khác hợp hơn."], ["Ngắn lại", "Làm đoạn này ngắn lại, giữ phần hay nhất."]];
function thanhDoan(v) {
  const tc = h("input", { type: "text", class: "tc so", "aria-label": "Timecode, giờ:phút:giây.mili", title: "Gõ mốc rồi bấm Enter để nhảy tới", spellcheck: false, value: tcMs(0),
    onfocus: () => { v.pause(); tc.select(); }, onblur: () => (tc.value = tcMs(v.currentTime)),
    onkeydown: e => { if (e.key === "Escape") tc.blur(); if (e.key !== "Enter") return; const g = docTc(tc.value); if (g === null) return bao("Gõ như 00:01:23.500", true); v.currentTime = Math.min(v.duration || 0, g); tc.blur(); } });
  const giua = h("div", { class: "td-giua" }), phai = h("div", { class: "td-phai" }), e = h("div", { class: "thanh-doan" }, tc, h("div", { class: "td-buoc" },
    h("button", { type: "button", title: "Lùi một khung hình (phím ,)", "aria-label": "Lùi một khung hình", onclick: () => buocKhung(v, -1) }, hinh("M14.5 6l-6 6l6 6")), h("button", { type: "button", title: "Tới một khung hình (phím .)", "aria-label": "Tới một khung hình", onclick: () => buocKhung(v, 1) }, hinh("M9.500 6l6 6l-6 6"))), giua, phai);
  let truoc = "";
  e.nhip = () => {
    if (document.activeElement !== tc) tc.value = tcMs(v.currentTime);
    const d = doanNay(), ds = banQuay(clipNay(v.currentTime)?.k), k = clipNay(v.currentTime)?.k, moi = JSON.stringify([d.vao, d.ra, k?.id, ds.length]);
    if (moi === truoc) return; truoc = moi;
    const nutMoc = (chu, phim, g, viec) => h("button", { type: "button", class: "td-moc" + (g !== null ? " co" : ""), title: `${chu} (phím ${phim})${g === null ? "" : `: ${tcMs(g)}`}`, onclick: viec }, chu, g !== null && h("span", { class: "so" }, tcMs(g)));
    thay(giua, nutMoc("Đầu đoạn", "I", d.vao, () => danhDau(v, "vao")), nutMoc("Cuối đoạn", "O", d.ra, () => danhDau(v, "ra")), (d.vao !== null || d.ra !== null) && h("button", { type: "button", class: "td-xoa", title: "Bỏ đánh dấu", "aria-label": "Bỏ đánh dấu", onclick: () => { d.vao = d.ra = null; capDoan(v); } }, hinh("M6 6l12 12M18 6L6 18")));
    thay(phai, doanDu() ? [NHANH.map(([chu, loi]) => nut(chu, () => ghiDoan(v, loi))), h("button", { type: "button", onclick: () => { dongLayer(); v.ghi(); } }, "Ý khác")]
      : ds.length > 1 && h("button", { type: "button", class: "td-ban", title: "Xem và đổi bản quay của cảnh này", onclick: () => moBanQuay(v) }, `Bản quay ${ds.indexOf(k) + 1}/${ds.length}`, h("small", {}, k.ma_day)));
  };
  return e;
}
async function ghiDoan(v, loi) {
  const d = doanDu(); if (!d) return;
  if (await goi("them_ghi_chu", { ten: D.ten, video, giay: d.vao, den: d.ra, loi }) === undefined) return;
  d.vao = d.ra = null; capDoan(v);
}
function danhDau(v, dau) { // mốc này vượt qua mốc kia thì mốc kia bỏ, như phần mềm dựng
  const d = doanNay(), t = Math.round(v.currentTime * 1000) / 1000; d[dau] = t;
  if (d.vao !== null && d.ra !== null && d.ra <= d.vao) d[dau === "vao" ? "ra" : "vao"] = null;
  capDoan(v);
}
function doKhung(v) { // tốc độ khung hình đo lúc phát; chưa phát lần nào thì coi như 30
  let truoc = null, nho = 1;
  const dem = (_, m) => { if (truoc !== null && !v.paused) { const d = m.mediaTime - truoc; if (d > .005 && d < nho) { nho = d; v.fps = Math.round(1 / d * 1000) / 1000; } } truoc = m.mediaTime; if (v.isConnected) v.requestVideoFrameCallback(dem); };
  v.requestVideoFrameCallback?.(dem);
}
const buocKhung = (v, n) => { v.pause(); const f = v.fps || 30; v.currentTime = Math.min(v.duration || 0, Math.max(0, (Math.round(v.currentTime * f) + n + .1) / f)); };
function capDoan(v) { // vẽ lại vùng đánh dấu và thanh timecode
  for (const e of document.querySelectorAll(".thanh-doan")) e.nhip();
  if (!v.duration) return;
  const d = doanNay(), a = d.vao ?? d.ra, b = d.ra ?? d.vao;
  for (const e of document.querySelectorAll(".vung")) { e.hidden = a === null; e.style.setProperty("--a", (a ?? 0) / v.duration); e.style.setProperty("--b", (b ?? 0) / v.duration); }
}
function veThuoc(o, v, rong) { // vạch chia theo thời gian
  const n = v.duration; if (!(n > 0) || !(rong > 0)) return;
  const b = buocThuoc(n, rong), dong = [];
  for (let i = 0; i * b < n - b * .3; i++) { const s = h("span", { class: "so" }, b < 1 ? tcMs(i * b).slice(n < 3600 ? 3 : 0, -2) : tcMs(i * b).slice(n < 3600 ? 3 : 0, -4)); s.style.left = i * b / n * 100 + "%"; dong.push(s); }
  thay(o, dong);
}

// ---------- Lọc giọng ----------
const MUC_LOC = [["tu_dong", "AI chọn", "lọc khi nền ồn"], ["khong", "Tiếng gốc", "không lọc"], ["giong", "Rõ giọng", "hạ nền, giọng tự nhiên"], ["giong-manh", "Lọc mạnh", "cho chỗ rất ồn"]];
async function moLocGiong() {
  const v = $("#giua-man video"), ten = D.ten, vid = video; if (!v) return;
  v.pause(); let chon = D.loc_giong, file = null, nghe = null; const o = h("audio", {}), tin = h("p", { class: "mo", role: "status" }, "Đang lọc thử đoạn ở vạch phát..."), hang = h("div", { class: "lg-hang" });
  const phat = m => { // đổi mức giữa chừng thì nghe tiếp đúng chỗ đó, dễ so
    if (!file?.[m]) return; const t = o.currentTime, dang = nghe && !o.paused && !o.ended; if (nghe === m && dang) { o.pause(); return ve(); }
    if (nghe !== m) { o.src = media(ten, file[m]); nghe = m; if (dang) o.onloadedmetadata = () => { o.currentTime = t; o.onloadedmetadata = null; }; } o.play().catch(() => {}); ve(); };
  const ve = () => thay(hang, MUC_LOC.map(([m, chu, phu]) => h("div", { class: "lg" + (m === chon ? " chon" : "") },
    m === "tu_dong" ? h("span", { class: "lg-nghe" }, hinh(VE.ai)) : h("button", { type: "button", class: "lg-nghe", disabled: !file, "aria-label": `Nghe thử: ${chu}`, title: "Nghe thử", onclick: () => phat(m) }, hinh(nghe === m && !o.paused && !o.ended ? VE.dung : VE.phat, "dac")),
    h("button", { type: "button", class: "lg-chon", "aria-pressed": String(m === chon), onclick: () => { chon = m; ve(); } }, h("b", {}, chu), h("small", {}, phu)))));
  o.onplay = o.onpause = o.onended = () => ve(); ve();
  goiThang("nghe_giong", { ten, video: vid, giay: v.currentTime }).then(f => { file = f; tin.textContent = "Bấm nghe từng mức, đổi qua lại lúc đang phát để so."; ve(); }, e => (tin.textContent = e.message));
  const kq = await hop("Lọc giọng", h("div", { class: "luu-moc" }, tin, hang), ["Đóng", null], ["Dùng mức này", true, "chinh"]); o.pause(); o.removeAttribute("src");
  if (!kq || chon === D.loc_giong) return;
  if (await goi("dat_loc_giong", { ten, muc: chon, video: vid }) !== undefined) bao(chon === "tu_dong" ? "Để AI chọn" : "Đã ghi. Bấm Sửa để AI làm lại tiếng");
}
