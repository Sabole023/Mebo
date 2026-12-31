"use strict";
// Chỉnh hình trong màn Tự chỉnh: khung kéo trên màn xem, bảng thuộc tính Hình và Màu, mốc chuyển động.
if (typeof module !== "undefined") Object.assign(globalThis, require("./hinhve.js"));

const HD_HANG = { // tên, nhỏ nhất, lớn nhất, bước, số nhân ra đơn vị trên màn, đơn vị
  hinh: { co: ["Cỡ", 10, 300, 1, 100, "%"], x: ["Ngang", -100, 100, .5, 100, "%"], y: ["Dọc", -100, 100, .5, 100, "%"], xoay: ["Xoay", -180, 180, 1, 1, "độ"], mo: ["Độ đậm", 0, 100, 1, 100, "%"] },
  cat: { ct: ["Cắt trên", 0, 90, .5, 100, "%"], cd: ["Cắt dưới", 0, 90, .5, 100, "%"], cl: ["Cắt trái", 0, 90, .5, 100, "%"], cp: ["Cắt phải", 0, 90, .5, 100, "%"] },
  mau: { sang: ["Sáng", -100, 100, 1, 100, ""], tuong: ["Tương phản", -100, 100, 1, 100, ""], am: ["Ấm", -100, 100, 1, 100, ""], bao: ["Đậm màu", -100, 100, 1, 100, ""] } };
const HD_NHIP = { em: "Êm hai đầu", deu: "Đều", vao: "Nhanh dần", ra: "Chậm dần" };

const hdO = (o, k, t, e) => Array.isArray(o[k]) ? o[k].findIndex(m => Math.abs(m[0] - t) < e) : -1; // mốc của k ngay tại giây t
function hdDat(o, k, v, t, e) { // đặt một thông số; đang có mốc thì đặt vào mốc tại giây t
  if (HV_HAN[k]) v = hvHan(k, v); if (!Array.isArray(o[k])) return { ...o, [k]: v };
  const m = o[k].map(x => [...x]), i = hdO(o, k, t, e); if (i >= 0) m[i][1] = v; else m.push([t, v, "em"]); return { ...o, [k]: m.sort((a, b) => a[0] - b[0]) };
}
function hdMoc(o, ks, t, e) { // bật hoặc bỏ mốc tại giây t
  const s = hvTai(o, t), ra = { ...o }, co = ks.every(k => hdO(o, k, t, e) >= 0);
  for (const k of ks) { const i = hdO(o, k, t, e); if (co) { const m = o[k].filter((_, j) => j !== i); ra[k] = m.length ? m : s[k]; } else if (i < 0) ra[k] = [...(Array.isArray(o[k]) ? o[k] : []), [t, s[k], "em"]].sort((a, b) => a[0] - b[0]); }
  return ra;
}
const hdMocs = o => [...new Set(Object.values(o).filter(Array.isArray).flat().map(m => m[0]))].sort((a, b) => a - b);
function hdKhung(s, w, h, W, H) { // ô hình trên khung W x H: tâm, cỡ, góc; cùng phép tính với hvGl().ve
  const k = (s.vua === "kin" ? Math.max : Math.min)(W / w, H / h) * s.co; return { cx: W * (.5 + s.x), cy: H * (.5 + s.y), w: w * k, h: h * k, goc: s.xoay };
}
function hdTrung(s, w, h, W, H, x, y) { // điểm (x, y) có nằm trong hình không
  const k = hdKhung(s, w, h, W, H), a = -k.goc * Math.PI / 180, dx = x - k.cx, dy = y - k.cy, u = (dx * Math.cos(a) - dy * Math.sin(a)) / k.w + .5, v = (dx * Math.sin(a) + dy * Math.cos(a)) / k.h + .5;
  return u >= s.cl && u <= 1 - s.cp && v >= s.ct && v <= 1 - s.cd;
}
if (typeof module !== "undefined") module.exports = { hdDat, hdKhung, hdMoc, hdMocs, hdTrung };

// ---------- Clip đang chỉnh ----------
function tdHinhDs() { // các clip hình trong phần đang chọn; bấm vào tiếng thì tính cả hình đi cùng
  const co = tdB().clip.filter(c => c.lop[0] === "V" && TD.chon.has(c.id)); if (co.length) return co;
  const n = dbNhom(tdB(), [...TD.chon]); return tdB().clip.filter(c => c.lop[0] === "V" && n.includes(c.id));
}
const tdGiayClip = c => Math.max(0, Math.min(dbDai(c) - 1, TD.X.f - c.dau)) / tdFps(), tdGan = () => .5 / tdFps();
function tdSuaHinh(ten, sua, gop = false, ds = tdHinhDs()) { // sua(o, giây, clip) trả về thông số mới
  if (!ds.length) return void bao("Chọn một clip hình trước"); const m = new Map(ds.map(c => [c.id, hvGhi(sua(hvDoc(c.hinh), tdGiayClip(c), c))]));
  return lamDung(ten, dbLam(tdB(), L => { for (const [id, v] of m) { const c = L.lay(id); if ((c.hinh || "") !== v) { c.hinh = v; L.tay.add(id); } } }), gop);
}
function tdDanTt() { const ds = tdHinhDs(), p = TD.chep; if (!ds.length) return void bao("Chọn một clip hình trước"); return lamDung("Dán thuộc tính", dbLam(tdB(), L => { for (const { id } of ds) { const c = L.lay(id); if (!dbHu(c)) c.hinh = hvGhi(hvDoc(p.hinh)); c.fx = p.fx; if (c.chu && p.kieu !== null && cvDoc(p.kieu).dh === cvDoc(c.kieu).dh) { const { pd, gio } = cvDoc(c.kieu); c.kieu = cvGhi({ ...cvDoc(p.kieu), pd, gio }); } L.tay.add(id); } })); }
const HD_CHUYEN = [...Object.keys(HD_HANG.hinh)];
if (typeof TD_LENH !== "undefined") Object.assign(TD_LENH, {
  moc: () => tdSuaHinh("Đặt mốc", (o, t) => { const ks = HD_CHUYEN.concat(Object.keys(HD_HANG.mau)).filter(k => Array.isArray(o[k])); return hdMoc(o, ks.length ? ks : ["x", "y", "co", "xoay"], t, tdGan()); }) && veTcDung(),
  moc_truoc: () => tdNhayMoc(-1), moc_sau: () => tdNhayMoc(1),
  chep_tt: () => { const c = tdHinhDs()[0]; if (!c) return void bao("Chọn một clip hình trước"); TD.chep = { hinh: c.hinh || "", fx: c.fx || "", kieu: c.chu ? c.kieu : null }; bao(c.chu ? "Đã chép kiểu chữ, vị trí và hiệu ứng" : "Đã chép vị trí, cỡ, màu và hiệu ứng"); },
  dan_tt: () => TD.chep ? tdDanTt() && veTcDung() : bao("Chép thuộc tính của một clip trước"),
  dung_hinh: () => tdDungHinh() });
const tdMocCua = c => [...new Set([...hdMocs(hvDoc(c.hinh)), ...huDoc(c.fx).flatMap(x => Array.isArray(x.v) ? x.v.map(m => m[0]) : [])])].sort((a, b) => a - b); // mốc của hình và của hiệu ứng
function tdNhayMoc(huong) { const c = tdHinhDs()[0]; if (!c) return void bao("Chọn một clip hình trước"); const f = TD.X.f, m = tdMocCua(c).map(t => c.dau + Math.round(t * tdFps())).filter(x => x >= c.dau && x < dbCuoi(c)), d = huong < 0 ? m.filter(x => x < f).at(-1) : m.find(x => x > f); if (d === undefined) return void bao(m.length ? "Hết mốc về phía này" : "Clip này chưa có mốc nào"); TD.X.toi(d); tdDuoi(); }
async function tdDungHinh() { // giữ một khung hình đứng yên 2 giây ngay tại kim
  if (!tdDuoc()) return void bao("AI đang làm việc nên chỉ xem được"); const T = TD, f = T.X.f, c = tdB().clip.find(x => x.lop === "V1" && x.dau <= f && dbCuoi(x) > f); if (!c || tdB().tep[c.tep]?.anh) return void bao("Đưa kim vào một clip quay trước");
  const r = await goi("dung_hinh", { ten: T.ten, tep: c.tep, giay: dbGoc(tdB(), c, c.vao + f - c.dau) / tdFps(), fps: tdB().fps }); if (!r || TD !== T || !tdB().clip.some(x => x.id === c.id)) return; T.S.ban.tep[r.tep] = r.tt;
  const cu = new Set(tdB().clip.map(x => x.id)), them = { dai: Math.round(2 * tdFps()), lut: c.lut, hinh: hvGhi(hvTai(hvDoc(c.hinh), (f - c.dau) / tdFps())) };
  if (lamDung("Đứng hình", dbGop(tdB(), ...(f > c.dau ? [B => dbCat(B, f, [c.id])] : []), B => dbThem(B, r.tep, f, "V1", "Đứng hình", them)))) { TD.chon = new Set(tdB().clip.filter(x => !cu.has(x.id) && x.tep === r.tep).map(x => x.id)); tdChonDoi(); }
}
async function tdThemAnh() { // ảnh từ máy: chép vào dự án rồi đặt ở kim
  if (!tdDuoc()) return void bao("AI đang làm việc nên chỉ xem được"); const T = TD, r = await goi("them_anh", { ten: T.ten, fps: tdB().fps }); if (!r?.length || TD !== T) return; for (const x of r) T.S.ban.tep[x.tep] = x.tt;
  const cu = new Set(tdB().clip.map(c => c.id)), f = T.X.f; if (lamDung("Thêm ảnh", dbGop(tdB(), ...[...r].reverse().map(x => B => dbThem(B, x.tep, f))))) { TD.chon = new Set(tdB().clip.filter(c => !cu.has(c.id)).map(c => c.id)); tdChonDoi(); veKhoDung(); }
}

// ---------- Bảng thuộc tính ----------
function tdHang(k, [chu, lo, hi, buoc, nhan, don], ds, khoa_, moc = true) {
  const c = ds[0], o = hvDoc(c.hinh), t = tdGiayClip(c), v = hvTai(o, t)[k] * nhan, tron = x => +(+x).toFixed(1), co = Array.isArray(o[k]), tai = hdO(o, k, t, tdGan()) >= 0, ten = `Đổi ${chu.toLowerCase()}`;
  const dat = (x, gop) => tdSuaHinh(ten, (p, s) => hdDat(p, k, x / nhan, s, tdGan()), gop);
  const so_ = h("input", { type: "number", class: "so", value: String(tron(v)), step: String(buoc), disabled: khoa_, "aria-label": `${chu}${don ? ", " + don : ""}`, onchange: e => { if (e.target.value === "" || !Number.isFinite(+e.target.value)) return veTcDung(); dat(+e.target.value); veTcDung(); } });
  const keo = h("input", { type: "range", min: String(lo), max: String(hi), step: String(buoc), value: String(v), disabled: khoa_, "aria-label": `Thanh kéo ${chu.toLowerCase()}`, title: "Bấm đúp để về mức ban đầu", oninput: e => { so_.value = String(tron(e.target.value)); dat(+e.target.value, true); }, onchange: e => { TD.gop = null; e.target.blur(); veTcDung(); }, ondblclick: () => { tdSuaHinh(ten, p => { const { [k]: _, ...q } = p; return q; }); veTcDung(); } });
  return h("div", { class: "td-hs" }, h("span", {}, chu), moc && h("button", { type: "button", class: "td-thoi" + (tai ? " tai" : co ? " co" : ""), disabled: khoa_, title: tai ? "Bỏ mốc tại kim" : "Đặt mốc tại kim, để thông số này đổi dần theo thời gian", "aria-label": `Mốc ${chu.toLowerCase()}`, "aria-pressed": String(tai), onclick: () => { tdSuaHinh(tai ? "Bỏ mốc" : "Đặt mốc", (p, s) => hdMoc(p, [k], s, tdGan())); veTcDung(); } }, h("i")), h("span", { class: "td-so" }, so_, h("small", {}, don)), keo);
}
function tdBangHinh(ds, khoa_) {
  const s = hvTai(hvDoc(ds[0].hinh), 0), doi = (k, v, chu) => { tdSuaHinh(chu, o => ({ ...o, [k]: v })); veTcDung(); }, lat = x => doi("lat", ["n", "d"].filter(y => s.lat.includes(y) !== (y === x)).join(""), "Lật hình");
  const nut_ = (chu, bat, lam) => h("button", { type: "button", disabled: khoa_, "aria-pressed": String(bat), onclick: lam }, chu), nen = ds[0].lop === "V1", chu = !!ds[0].chu;
  return [tdHangMoc(ds[0], khoa_), Object.entries(HD_HANG.hinh).map(([k, x]) => tdHang(k, x, ds, khoa_)),
    tpChonHoa(ds, khoa_), !chu && h("div", { class: "td-nutnho hai" }, nut_("Lật ngang", s.lat.includes("n"), () => lat("n")), nut_("Lật dọc", s.lat.includes("d"), () => lat("d")), nut_("Vừa khung", s.vua === "tron", () => doi("vua", "tron", "Vừa khung")), nut_("Kín khung", s.vua === "kin", () => doi("vua", "kin", "Kín khung")), nen && nut_("Nền đen", s.nen === "den", () => doi("nen", "den", "Đổi nền")), nen && nut_("Nền mờ", s.nen === "mo", () => doi("nen", "mo", "Đổi nền"))),
    !chu && h("details", { class: "td-xep", open: TD.moCat, ontoggle: e => { TD.moCat = e.target.open; } }, h("summary", {}, "Cắt mép hình"), Object.entries(HD_HANG.cat).map(([k, x]) => tdHang(k, x, ds, khoa_, false))), tdVe("Đưa hình về ban đầu", [...Object.keys(HD_HANG.hinh), ...Object.keys(HD_HANG.cat), "lat", "vua", "nen", "hoa"], ds, khoa_)];
}
const tdBangMau = (ds, khoa_) => [tdHangMoc(ds[0], khoa_), Object.entries(HD_HANG.mau).map(([k, x]) => tdHang(k, x, ds, khoa_)), tdVe("Đưa màu về ban đầu", Object.keys(HD_HANG.mau), ds, khoa_)];
const tdVe = (chu, ks, ds, khoa_) => h("button", { type: "button", disabled: khoa_ || !ds.some(c => ks.some(k => k in hvDoc(c.hinh))), onclick: () => { tdSuaHinh(chu, o => Object.fromEntries(Object.entries(o).filter(([k]) => !ks.includes(k)))); veTcDung(); } }, chu);
function tdHangMoc(c, khoa_) { // chỉ hiện khi clip đã có mốc
  const o = hvDoc(c.hinh), m = hdMocs(o); if (!m.length) return null; const t = tdGiayClip(c), e = tdGan(), i = m.findIndex(x => Math.abs(x - t) < e), nay = i < 0 ? null : Object.values(o).filter(Array.isArray).flatMap(x => x.filter(y => Math.abs(y[0] - t) < e))[0];
  return h("div", { class: "td-mocs" }, h("button", { type: "button", "aria-label": "Mốc trước", title: "Mốc trước", onclick: () => tdNhayMoc(-1) }, hinh(VE.lui)), h("span", {}, i < 0 ? `${m.length} mốc` : `Mốc ${i + 1}/${m.length}`), h("button", { type: "button", class: "lat", "aria-label": "Mốc sau", title: "Mốc sau", onclick: () => tdNhayMoc(1) }, hinh(VE.lui)),
    nay && i < m.length - 1 && h("select", { disabled: khoa_, "aria-label": "Nhịp đi tới mốc sau", title: "Nhịp đi tới mốc sau", onchange: x => { const v = x.target.value; tdSuaHinh("Đổi nhịp", (p, s) => Object.fromEntries(Object.entries(p).map(([k, y]) => [k, Array.isArray(y) ? y.map(z => Math.abs(z[0] - s) < tdGan() ? [z[0], z[1], v] : z) : y]))); } }, Object.entries(HD_NHIP).map(([k, chu]) => h("option", { value: k, selected: k === nay[2] }, chu))));
}

// ---------- Khung kéo trên màn xem ----------
function tdCoHinh(c) { const t = tdB().tep[c.tep]; return t?.w && t?.h ? [t.w, t.h] : null; }
const tdOHinh = (c, f) => { const B = tdB(), s = hvTai(hvDoc(c.hinh), (f - c.dau) / tdFps()); if (c.chu) return [tcO(c, s), { ...s, ct: 0, cd: 0, cl: 0, cp: 0 }]; const wh = tdCoHinh(c); return [hdKhung(s, ...wh, B.w, B.h), s]; }, tdCoO = c => !!c && !dbHu(c) && !!(c.chu || tdCoHinh(c)); // ô hình hoặc ô chữ trên khung phim
function tdTrungO(c, f, x, y) { const [k, s] = tdOHinh(c, f), a = -k.goc * Math.PI / 180, dx = x - k.cx, dy = y - k.cy, u = (dx * Math.cos(a) - dy * Math.sin(a)) / k.w + .5, v = (dx * Math.sin(a) + dy * Math.cos(a)) / k.h + .5; return u >= s.cl && u <= 1 - s.cp && v >= s.ct && v <= 1 - s.cd; }
function tdOPhim() { // chỗ phim thật sự nằm trong ô xem, và số điểm màn hình cho một điểm phim
  const r = $("#td-hinh").getBoundingClientRect(), { w, h: cao } = tdB(), k = Math.min(r.width / w, r.height / cao); return { x: r.left + (r.width - w * k) / 2, y: r.top + (r.height - cao * k) / 2, k };
}
function tdVeKhung() {
  const e = $("#td-keo"); if (!e) return; tcVeCanh(); const c = tdHinhDs()[0], f = TD.X.f; e.hidden = !tdCoO(c) || TD.X.chay || !c.chu && TD.tc !== "hinh" || !tdDuoc() || f < c.dau || f >= dbCuoi(c); if (e.hidden) return;
  const o = tdOPhim(), s0 = $("#td-hinh").getBoundingClientRect(), [k, s] = tdOHinh(c, f), g = e.style; e.classList.toggle("cau", dbPd(c) && TD.pdHet); g.width = k.w * o.k * (1 - s.cl - s.cp) + "px"; g.height = k.h * o.k * (1 - s.ct - s.cd) + "px";
  g.transform = `translate(${o.x - s0.left + k.cx * o.k}px, ${o.y - s0.top + k.cy * o.k}px) rotate(${k.goc}deg) translate(${(s.cl - .5) * k.w * o.k}px, ${(s.ct - .5) * k.h * o.k}px)`;
}
function tdNoiKhung(san) {
  const e = h("div", { id: "td-keo", hidden: true }, ["tt", "tp", "dt", "dp"].map(x => h("i", { class: "goc " + x, "data-goc": x })), h("i", { class: "xoay", title: "Kéo để xoay" })); san.append(e, h("i", { id: "td-giua-d", hidden: true }), h("i", { id: "td-giua-n", hidden: true }));
  const vach = (d, n) => { $("#td-giua-d").hidden = !d; $("#td-giua-n").hidden = !n; };
  e.ondblclick = () => { tdSuaHinh("Đưa hình về giữa", ({ x, y, co, xoay, ...o }) => o); veTcDung(); };
  san.onpointerdown = ev => {
    if (ev.button || !tdDuoc() || ev.target.closest("p")) return; const B = tdB(), o = tdOPhim(), f = TD.X.f, P = v => [(v.clientX - o.x) / o.k, (v.clientY - o.y) / o.k]; let c = tdHinhDs()[0]; document.activeElement?.blur?.();
    if (!e.contains(ev.target)) { const [x, y] = P(ev), tim = B.clip.filter(k => k.lop[0] === "V" && k.dau <= f && dbCuoi(k) > f && tdCoO(k)).sort((a, b) => b.lop.slice(1) - a.lop.slice(1)).find(k => tdTrungO(k, f, x, y));
      if (!tim) { TD.chon.clear(); TD.noi = null; return tdChonDoi(); } if (tim.id !== c?.id || !tim.chu && TD.tc !== "hinh") { TD.X.dung(); TD.chon = new Set([tim.id]); TD.tc = tim.chu ? "chu" : "hinh"; tdChonDoi(); } c = tim; }
    if (!tdCoO(c)) return; ev.preventDefault(); const S = TD.S, goc = hvDoc(c.hinh), t = tdGiayClip(c), s = hvTai(goc, t), viec = ev.target.dataset?.goc ? "co" : ev.target.classList.contains("xoay") ? "xoay" : "doi", [x0, y0] = P(ev), k = tdOHinh(c, f)[0], pd = dbPd(c) && TD.pdHet, xa = Math.max(1, Math.hypot(x0 - k.cx, y0 - k.cy)), g0 = Math.atan2(y0 - k.cy, x0 - k.cx); let va = null, da = false, raf = 0, cuoi = ev;
    const chay = () => { raf = 0; const [x, y] = P(cuoi), dat = (p, n, v) => hdDat(p, n, v, t, tdGan()); let p = goc;
      if (pd) { const kc = cvDoc(c.kieu), doi_ = viec === "co" ? { co: Math.min(40, Math.max(2, +(kc.co * Math.hypot(x - k.cx, y - k.cy) / xa).toFixed(1))) } : tcDoiLe(c, k, y - y0); va = tcVaKieu(S.ban, S.ban.clip.filter(dbPd), () => doi_); TD.S = va ? { ...S, ban: dbDat(S.ban, va)[0] } : S; TD.X.lai(); return tdVeKhung(); } // phụ đề áp cả phim: kéo là đổi chỗ, đổi cỡ của mọi câu
      if (viec === "doi") { let nx = s.x + (x - x0) / B.w, ny = s.y + (y - y0) / B.h; if (cuoi.shiftKey) Math.abs(nx - s.x) > Math.abs(ny - s.y) ? ny = s.y : nx = s.x; const gan = 8 / o.k, hn = Math.abs(nx * B.w) < gan, hd = Math.abs(ny * B.h) < gan; if (hn) nx = 0; if (hd) ny = 0; vach(hn, hd); p = dat(dat(p, "x", nx), "y", ny); }
      else if (viec === "co") { let v = s.co * Math.hypot(x - k.cx, y - k.cy) / xa; if (Math.abs(v - 1) < .02) v = 1; p = dat(p, "co", v); }
      else { let v = s.xoay + (Math.atan2(y - k.cy, x - k.cx) - g0) * 180 / Math.PI; v = ((v + 180) % 360 + 360) % 360 - 180; const m = Math.round(v / (cuoi.shiftKey ? 15 : 90)) * (cuoi.shiftKey ? 15 : 90); if (cuoi.shiftKey || Math.abs(v - m) < 3) v = m; p = dat(p, "xoay", v); }
      const chu = hvGhi(p); va = dbLam(S.ban, L => { const m = L.lay(c.id); if ((m.hinh || "") !== chu) { m.hinh = chu; L.tay.add(c.id); } }); TD.S = va ? { ...S, ban: dbDat(S.ban, va)[0] } : S; TD.X.lai(); tdVeKhung(); };
    const di = v => { cuoi = v; if (!da && Math.hypot(v.clientX - ev.clientX, v.clientY - ev.clientY) < 3) return; da = true; raf ||= requestAnimationFrame(chay); }, het = v => { cancelAnimationFrame(raf); removeEventListener("pointermove", di); removeEventListener("pointerup", het); removeEventListener("pointercancel", het); if (!TD) return; if (da && v.type === "pointerup") { cuoi = v; chay(); } vach(false, false); TD.S = S; if (da && va && v.type === "pointerup") lamDung({ doi: "Dời hình", co: "Đổi cỡ", xoay: "Xoay" }[viec], va); else if (da) { TD.X.lai(); tdVeKhung(); } veTcDung(); };
    addEventListener("pointermove", di); addEventListener("pointerup", het); addEventListener("pointercancel", het);
  };
}
