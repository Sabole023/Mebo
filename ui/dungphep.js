"use strict";
// Kho kiểu chữ, hiệu ứng, chuyển cảnh, bộ lọc của màn Tự chỉnh, và bảng chỉnh chúng. Ô mẫu vẽ bằng đúng công thức của phim, lên hình của phim đang làm.

const TP_TAB = { v: "Media", m: "Nhạc", a: "Âm thanh", c: "Chữ", d: "Đồ họa", s: "Sticker", f: "Hiệu ứng", n: "Chuyển cảnh", l: "Bộ lọc" }, TP_CO = [192, 120];
const tpKho = k => k === "d" ? ddKho() : k === "f" ? HU_FX : k === "n" ? HU_CHUYEN : k === "l" ? HU_LOC : CV_MAU, tpNhom = (k, x) => k === "l" ? "" : x[1];
const tpTen = k => (HU_FX[k] || HU_LOC[k] || [k])[0], tpBoDau = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/gi, "d").toLowerCase();

// ---------- Ô mẫu ----------
function tpMay() { // một bộ vẽ nhỏ dùng chung cho mọi ô mẫu
  if (TD.mayMau !== undefined) return TD.mayMau; const [w, cao] = TP_CO, cv = document.createElement("canvas"); cv.width = w; cv.height = cao; const g = cv.getContext("webgl2", { antialias: false, depth: false }), V = g && hvGl(g); if (!V) return TD.mayMau = null;
  g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); const M = huGl(g, V); M.datNhe(true); M.co(w, cao, [1920, 1200]); const hinh_ = [0, 1].map(() => { const t = g.createTexture(); g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, t); V.kieu(g.TEXTURE_2D); return { t, w: 1, h: 1 }; });
  const kin = { ...hvTai({}, 0), vua: "kin" }, ve = i => M.ve(() => V.ve(hinh_[i].t, hinh_[i].w, hinh_[i].h, w, cao, { s: kin }), false);
  return TD.mayMau = { nap(i, c) { g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, hinh_[i].t); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, c); hinh_[i].w = c.width; hinh_[i].h = c.height; },
    ve(loai, k, t, dich) { const x = loai === "n" ? (() => { const a = ve(0), b = ve(1), y = M.chuyen(k, a, b, Math.min(1, Math.max(0, t))); M.tra(a); M.tra(b); return y; })() : M.fx(ve(0), huDoc(k), t); M.vao(null); M.sach(false); M.dan(x, null); M.tra(x); dich.getContext("2d").drawImage(cv, 0, 0); },
    dong() { g.getExtension("WEBGL_lose_context")?.loseContext(); } };
}
function tpHinhMau() { // hình của clip đang ở kim và clip kế, chưa có thì lấy khung đang xem
  const m = tpMay(); if (!m) return; const V1 = dbTheoLop(tdB().clip, "V1"), i = Math.max(0, V1.findIndex(c => dbCuoi(c) > TD.X.f)), anh = c => c && TD.anh[tdKhoaAnh(c)]?.cv; const nay = anh(V1[i]) || h("canvas"); if (!nay.width || nay.width === 300) TD.X.mau(nay); m.nap(0, nay);
  let sau = anh(V1[i + 1]) || anh(V1[i - 1]); if (!sau || sau === nay) { sau = h("canvas", { width: "192", height: "120" }); const g = sau.getContext("2d"), G = g.createLinearGradient(0, 0, 192, 120); G.addColorStop(0, "#d3202a"); G.addColorStop(1, "#2a0a0c"); g.fillStyle = G; g.fillRect(0, 0, 192, 120); } m.nap(1, sau);
}
function tpVeMau(loai, k, cv, t = null) { // t: giây khi đang chạy thử, null là hình đứng
  if (loai === "d") return ddVeMau(k, cv, t); if (loai !== "c") return tpMay()?.ve(loai, k, t === null ? (loai === "n" ? .45 : .6) : loai === "n" ? (t % 1.6) / 1.1 : t, cv);
  const g = cv.getContext("2d"), o = cvDoc("k:" + k); g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = "#3b4149"; g.fillRect(0, 0, cv.width, cv.height); g.setTransform(cv.width / 960, 0, 0, cv.height / 600, 0, 0);
  cvVe(g, 960, 600, o.tu ? "Xin chào bạn" : "Xin chào", { ...o, co: Math.max(17, Math.min(24, o.co * 1.7)), vt: "gg", can: "giua", rong: 92, dong: 1 }, t === null ? 1.2 : t % 2.4, 2.4);
}
function tpXepMau(o, loai) { // chỉ vẽ ô đang nhìn thấy, mỗi nhịp màn hình một ô; rê chuột vào thì ô đó chạy thử
  const T = TD, hang = new Set(); let raf = 0; const lam = async () => { raf = 0; if (TD !== T || !o.isConnected) return; const e = hang.values().next().value; if (!e) return; hang.delete(e); if (loai === "c") await tcNap(cvPhong(cvDoc("k:" + e.dataset.phep))); if (loai === "d") await Promise.all(dhPhong({ dh: e.dataset.phep }).map(tcNap)); if (TD !== T) return; tpVeMau(loai, e.dataset.phep, $("canvas", e)); e.dataset.ve = "1"; if (hang.size) raf ||= requestAnimationFrame(lam); };
  const xem = new IntersectionObserver(ds => { for (const x of ds) if (x.isIntersecting && !x.target.dataset.ve) hang.add(x.target); else hang.delete(x.target); if (hang.size) raf ||= requestAnimationFrame(lam); }, { root: o.closest("#td-kho") || o, rootMargin: "120px" }); for (const e of o.querySelectorAll("[data-phep]")) xem.observe(e);
  let nay = null; const thoi = () => { if (nay) { const e = nay; nay = null; if (TD === T && e.isConnected) tpVeMau(loai, e.dataset.phep, $("canvas", e)); } };
  o.onpointerover = ev => { const e = ev.target.closest("[data-phep]"); if (e === nay) return; thoi(); if (!e || TD.X.chay) return; nay = e; const t0 = performance.now(), chay = () => { if (nay !== e || TD !== T || !e.isConnected) return; tpVeMau(loai, e.dataset.phep, $("canvas", e), (performance.now() - t0) / 1000); requestAnimationFrame(chay); }; requestAnimationFrame(chay); }; o.onpointerleave = thoi;
}
function tpLuoi(loai, q) { // các ô của một thẻ, chia theo nhóm
  const nhom = {}; q = tpBoDau(q); for (const [k, x] of Object.entries(tpKho(loai))) if (!q || tpBoDau(`${x[0]} ${tpNhom(loai, x)}`).includes(q)) (nhom[tpNhom(loai, x)] ||= []).push([k, x[0]]);
  if (loai === "n" && !q) { const hay = Object.entries(HU_HAY).map(([ten, ds]) => [ten, ds.map(k => [k, HU_CHUYEN[k][0]])]), con = Object.entries(nhom); for (const k in nhom) delete nhom[k]; if (con.find(x => x[0] === "Của tôi")) nhom["Của tôi"] = con.find(x => x[0] === "Của tôi")[1]; for (const [k, v] of [...hay, ...con]) nhom[k] ??= v; }
  const viec = { c: "Thêm vào chỗ kim", d: "Thêm vào chỗ kim", f: "Thêm hiệu ứng", n: "Đặt vào chỗ nối gần kim nhất", l: "Dùng bộ lọc này" }[loai];
  return Object.keys(nhom).length ? Object.entries(nhom).sort(([a], [b]) => (b === "Của tôi") - (a === "Của tôi")).map(([ten, ds]) => [ten && h("h3", { class: "td-nhom" }, ten), ds.map(([k, chu]) => h("div", { class: "td-the phep", title: chu, "data-phep": k, "data-loai": loai }, h("i", { class: "td-khung" }, h("canvas", { width: String(TP_CO[0]), height: String(TP_CO[1]) })), h("span", {}, chu), k.startsWith("rieng_") && h("button", { type: "button", class: "td-bo", title: "Bỏ khỏi Của tôi", "aria-label": `Bỏ ${chu} khỏi Của tôi` }, "×"), h("button", { type: "button", class: "td-them", title: viec, "aria-label": `${viec}: ${chu}` }, hinh("M5 12h14M12 5v14"))))]) : h("p", { class: "mo" }, "Không có tên nào như vậy");
}

function ddDiem(c, khoa_) { // chọn điểm mà zoom xuyên qua, ngay trên hình của clip trước
  const [, d] = huChDiem(dbTenCh(c)), truoc = dbTruoc(tdB(), c), cv = h("canvas", { width: "240", height: String(Math.round(240 * tdB().h / tdB().w)) }), g = cv.getContext("2d"), a = TD.anh[tdKhoaAnh(truoc)]?.cv; g.fillStyle = "#2a2a2a"; g.fillRect(0, 0, cv.width, cv.height); if (a) { const k = Math.max(cv.width / a.width, cv.height / a.height); g.drawImage(a, (cv.width - a.width * k) / 2, (cv.height - a.height * k) / 2, a.width * k, a.height * k); }
  const cham = h("i"); cham.style.left = d[0] * 100 + "%"; cham.style.top = d[1] * 100 + "%"; return h("div", {}, h("p", { class: "mo td-file" }, "Bấm vào chỗ muốn zoom xuyên qua"), h("button", { type: "button", class: "dd-diem", disabled: khoa_, "aria-label": "Chọn điểm zoom xuyên qua", onclick: e => { if (!e.detail) return; const r = cv.getBoundingClientRect(), k = (x, a, b) => +Math.min(1, Math.max(0, (x - a) / b)).toFixed(2); if (lamDung("Đổi điểm zoom", dbDatCh(tdB(), c.id, `zoom_xuyen@${k(e.clientX, r.left, r.width)},${k(e.clientY, r.top, r.height)}`, c.fade, dbGiu(c)))) veTcDung(); } }, cv, cham));
}

// ---------- Áp dụng ----------
const tpGopFx = (cu, k) => { const x = huDoc(k), ds = huDoc(cu).filter(y => y.k !== k && !(HU_LOC[k] && HU_LOC[y.k])); return huGhi(HU_LOC[k] ? [...x, ...ds] : [...ds, ...x]); }; // mỗi clip một bộ lọc, nằm trước hiệu ứng
function tpSuaFx(ten, sua, gop = false, ds = tdHinhDs()) { // sua([{k, toc, v}], giây, clip) trả về danh sách mới
  const m = new Map(ds.map(c => [c.id, huGhi(sua(huDoc(c.fx), tdGiayClip(c), c))])); return lamDung(ten, dbLam(tdB(), L => { for (const [id, v] of m) { const c = L.lay(id); if ((c.fx || "") !== v) { c.fx = v; L.tay.add(id); } } }), gop);
}
function tpGan(k, ds) { const ten = HU_LOC[k] ? "Dùng bộ lọc" : "Thêm hiệu ứng"; if (ds.every(c => huDoc(c.fx).some(x => x.k === k))) return void bao("Clip này đã có rồi"); if (tpSuaFx(ten, (_, __, c) => huDoc(tpGopFx(c.fx, k)), false, ds)) { TD.tc = "fx"; tdChonDoi(); return true; } }
function tpLopMoi(k, f, lop) { // lớp riêng, phủ lên mọi thứ nằm dưới nó
  const B = tdB(), het = dbPhim(B), V = B.clip.find(c => c.lop === "V1" && c.dau <= f && dbCuoi(c) > f); if (!het) return void bao("Chưa có hình nào để đặt hiệu ứng"); let a = Math.max(0, Math.min(Math.round(f), het - 1)), dai = Math.min(Math.round(3 * tdFps()), het - a); if (HU_LOC[k] && V && !lop) { a = V.dau; dai = dbDai(V); }
  return tpThemLop(HU_LOC[k] ? "Dùng bộ lọc" : "Thêm hiệu ứng", a, { dai, fx: huGhi(huDoc(k)), lop });
}
function tpThemLop(ten, f, them) { const cu = new Set(tdB().clip.map(c => c.id)); if (!lamDung(ten, dbThemLop(tdB(), f, them))) return; TD.chon = new Set(tdB().clip.filter(c => !cu.has(c.id)).map(c => c.id)); TD.noi = null; TD.tc = them.chu ? "chu" : "fx"; tdChonDoi(); return true; }
const tpCacNoi = () => { const V1 = dbTheoLop(tdB().clip, "V1"); return V1.filter((c, i) => i && dbCuoi(V1[i - 1]) === c.dau); }, tpNoiGan = f => tpCacNoi().reduce((x, y) => !x || Math.abs(y.dau - f) < Math.abs(x.dau - f) ? y : x, null);
async function tpChuyen(id, k, dai) { // đặt chuyển cảnh k vào đầu clip id; thiếu hình dư thì hỏi
  const B = tdB(), c = B.clip.find(x => x.id === id), t = c && dbTruoc(B, c); if (!t) return void bao("Chuyển cảnh cần hai clip nằm sát nhau ở lớp Hình"); const c0 = { ...c, fade: 0 }, day = dbMaxFade(B, t, c0, true), du = dbMaxFade(B, t, c0, false), muon = Math.min(day, dai ?? (c.fade || Math.round(.3 * tdFps()) * 2)); let giu = false, d = muon;
  if (muon < 2) return void bao("Hai clip này quá ngắn để đặt chuyển cảnh"); if (du < muon) { if (dbGiu(c)) giu = true; else { const v = await hop("Hai clip hết hình dư ở chỗ nối", h("p", {}, "Chuyển cảnh cần vài khung hình nằm ngoài chỗ cắt, mà hai clip này không còn đủ."), ["Hủy", null], du >= 2 && [`Rút còn ${so(du / tdFps())} giây`, "rut"], ["Giữ hình đứng ở mép", "giu", "chinh"]); if (!v || !TD) return; giu = v === "giu"; if (!giu) d = du; } }
  if (lamDung(c.fade ? "Đổi chuyển cảnh" : "Thêm chuyển cảnh", dbDatCh(tdB(), id, k, d, giu), false)) tpChonNoi(id);
}
function tpChonNoi(id) { TD.chon.clear(); TD.lop = null; TD.noi = id; tdChonDoi(); veTl(); }
const tpBoNoi = () => { const id = TD.noi; TD.noi = null; if (lamDung("Bỏ chuyển cảnh", dbDatCh(tdB(), id, "mo", 0))) tdChonDoi(); };
function tpBam(the) { // nút + trên ô
  if (!tdDuoc()) return void bao("AI đang làm việc nên chỉ xem được"); const { phep: k, loai } = the.dataset, f = TD.X.f;
  if (loai === "n") { const c = tpNoiGan(f); return c ? tpChuyen(c.id, k) : void bao("Cần ít nhất hai clip nằm sát nhau ở lớp Hình"); } if (loai === "c") return tcThem(k, f); if (loai === "d") return ddThem(k, f);
  const ds = tdHinhDs().filter(c => !c.chu || loai === "f"); return ds.length ? tpGan(k, ds) : tpLopMoi(k, f);
}
function tpKeo(e, the) { // kéo ô thả vào timeline: chỗ nối sáng lên, clip nhận hiệu ứng có viền
  const { keo, khung, vach, bong, hut, lopO } = TD.chuot, { phep: k, loai } = the.dataset; let dich = null; if (!tdDuoc()) return void bao("AI đang làm việc nên chỉ xem được"); const sang = x => { for (const y of document.querySelectorAll(".td-clip.nhan, .td-moinoi.nhan")) if (y !== x) y.classList.remove("nhan"); x?.classList.add("nhan"); };
  keo(e, ev => { const l = lopO(ev), f = Math.max(0, khung(ev)); dich = null; bong(ev, the.title, 150); if (loai === "n") tpSangNoi(true);
    if (!l || l[0] !== "V") { sang(null); return vach(null); }
    if (loai === "n") { const c = tpNoiGan(f); if (c) { dich = { noi: c.id }; sang(document.querySelector(`.td-moinoi[data-id="${c.id}"]`)); } return; }
    if (loai === "c" || loai === "d") { const g = Math.max(0, hut(f)); dich = { f: g, lop: l === "V1" ? undefined : l }; return vach(g); }
    const o = document.elementsFromPoint(ev.clientX, ev.clientY).find(x => x.classList?.contains("td-clip")); if (o) { dich = { clip: +o.dataset.id }; sang(o); return vach(null); } sang(null); const g = Math.max(0, hut(f)); dich = { f: g, lop: l === "V1" ? undefined : l }; vach(g);
  }, (ev, da) => { sang(null); tpSangNoi(false); if (!da || !dich) return; if (dich.noi) return void tpChuyen(dich.noi, k); if (dich.clip) { const c = tdB().clip.find(x => x.id === dich.clip); if (c) { TD.chon = new Set([c.id]); TD.noi = null; tpGan(k, [c]); } return; } loai === "d" ? ddThem(k, dich.f, dich.lop) : loai === "c" ? tcThem(k, dich.f, dich.lop) : tpLopMoi(k, dich.f, dich.lop); });
}
function tpSangNoi(co) { const e = $(".td-lopkim"); if (!e) return; for (const x of e.querySelectorAll(".td-moinoi")) if (!co) x.remove(); if (co && !$(".td-moinoi", e)) { const r = $('[data-lop="V1"]')?.parentElement; for (const c of tpCacNoi()) { const m = h("i", { class: "td-moinoi", "data-id": String(c.id) }); m.style.left = c.dau * TD.z + "px"; m.style.top = r.offsetTop + "px"; m.style.height = r.offsetHeight + "px"; e.append(m); } } }

// ---------- Bảng chỉnh ----------
const tpCoNhip = k => /\bT\b|buoc\(/.test(HU_FX[k]?.[2] || "");
function tpDatCuong(x, v, t) { if (!Array.isArray(x.v)) return { ...x, v }; const m = x.v.map(y => [...y]), i = m.findIndex(y => Math.abs(y[0] - t) < tdGan()); if (i < 0) m.push([t, v, "em"]); else m[i][1] = v; return { ...x, v: m.sort((a, b) => a[0] - b[0]) }; }
function tpBatMoc(x, t) { const nay = huCuong(x.v, t), co = Array.isArray(x.v) ? x.v : [], i = co.findIndex(y => Math.abs(y[0] - t) < tdGan()), m = i < 0 ? [...co, [t, nay, "em"]].sort((a, b) => a[0] - b[0]) : co.filter((_, j) => j !== i); return { ...x, v: m.length ? m : nay }; }
function tpBangFx(ds, khoa_) {
  const c = ds[0], list = huDoc(c.fx), t = tdGiayClip(c), sua = (ten, f, gop) => tpSuaFx(ten, (l, s) => f(l, s), gop, ds), xong = e => { TD.gop = null; e.target.blur(); veTcDung(); };
  if (!list.length) return h("p", { class: "mo td-goi" }, "Kéo một ô ở thẻ Hiệu ứng hoặc Bộ lọc thả vào clip này.");
  return list.map((x, i) => { const v = huCuong(x.v, t), tai = Array.isArray(x.v) && x.v.some(y => Math.abs(y[0] - t) < tdGan()), so_ = h("output", { class: "so" }, `${Math.round(v * 100)}%`), nhip = h("output", { class: "so" }, `${so(x.toc)} lần`), o1 = f => l => l.map(y => y.k === x.k ? f(y) : y);
    return h("div", { class: "td-fx" }, h("div", { class: "td-fxdau" }, h("b", {}, tpTen(x.k)), i > 0 && !HU_LOC[x.k] && h("button", { type: "button", disabled: khoa_, title: "Chạy trước cái bên trên", "aria-label": `Đưa ${tpTen(x.k)} lên trước`, onclick: () => { sua("Đổi thứ tự hiệu ứng", l => { const j = l.findIndex(y => y.k === x.k); if (j > 0) [l[j - 1], l[j]] = [l[j], l[j - 1]]; return l; }); veTcDung(); } }, hinh("M12 19V5M6 11l6-6 6 6")), h("button", { type: "button", disabled: khoa_, title: "Bỏ", "aria-label": `Bỏ ${tpTen(x.k)}`, onclick: () => { sua("Bỏ hiệu ứng", l => l.filter(y => y.k !== x.k)); veTcDung(); } }, hinh(VE.rac))),
      h("div", { class: "td-hs" }, h("span", {}, "Độ mạnh"), h("button", { type: "button", class: "td-thoi" + (tai ? " tai" : Array.isArray(x.v) ? " co" : ""), disabled: khoa_, title: tai ? "Bỏ mốc tại kim" : "Đặt mốc tại kim, để độ mạnh đổi dần theo thời gian", "aria-label": `Mốc độ mạnh ${tpTen(x.k)}`, "aria-pressed": String(tai), onclick: () => { sua(tai ? "Bỏ mốc" : "Đặt mốc", (l, s) => o1(y => tpBatMoc(y, s))(l)); veTcDung(); } }, h("i")), so_, h("input", { type: "range", min: "0", max: "100", value: String(Math.round(v * 100)), disabled: khoa_, "aria-label": `Độ mạnh ${tpTen(x.k)}`, oninput: e => { so_.textContent = `${e.target.value}%`; sua("Đổi độ mạnh", (l, s) => o1(y => tpDatCuong(y, +e.target.value / 100, s))(l), true); }, onchange: xong })),
      tpCoNhip(x.k) && h("label", { class: "td-truot" }, h("span", {}, "Nhanh chậm"), nhip, h("input", { type: "range", min: "0.2", max: "4", step: "0.1", value: String(x.toc), disabled: khoa_, "aria-label": `Nhanh chậm ${tpTen(x.k)}`, oninput: e => { nhip.textContent = `${so(+e.target.value)} lần`; sua("Đổi nhanh chậm", o1(y => ({ ...y, toc: +e.target.value })), true); }, onchange: xong }))); });
}
function tpBangNoi(id, khoa_) {
  const B = tdB(), c = B.clip.find(x => x.id === id), t = c && dbTruoc(B, c); if (!t) { TD.noi = null; return h("p", { class: "mo td-goi" }, "Bấm vào một clip để chỉnh."); } const fps = tdFps(), day_ = dbTenCh(c), nay = huChDiem(day_)[0], day = Math.max(c.fade, dbMaxFade(B, t, { ...c, fade: 0 }, dbGiu(c))), nhom = {}; for (const [k, x] of Object.entries(HU_CHUYEN)) (nhom[x[1]] ||= []).push([k, x[0]]);
  if (!c.fade) return [h("h2", {}, "Chuyển cảnh"), h("p", { class: "mo" }, "Chỗ nối này đang cắt thẳng."), h("button", { type: "button", disabled: khoa_, onclick: () => tpChuyen(id, "mo") }, "Thêm mờ dần"), h("button", { type: "button", onclick: () => { TD.tab = "n"; veKhoDung(); } }, "Chọn kiểu khác")];
  const so_ = h("output", { class: "so" }, `${so(c.fade / fps)} giây`), keo = h("input", { type: "range", min: String(2 / fps), max: String(Math.min(day / fps, 3)), step: String(2 / fps), value: String(c.fade / fps), disabled: khoa_, "aria-label": "Độ dài chuyển cảnh", oninput: e => { so_.textContent = `${so(+e.target.value)} giây`; lamDung("Đổi độ dài chuyển cảnh", dbDatCh(tdB(), id, day_, Math.round(+e.target.value * fps / 2) * 2, dbGiu(c)), true); }, onchange: e => { TD.gop = null; e.target.blur(); veTcDung(); } });
  return [h("h2", {}, "Chuyển cảnh"), h("select", { disabled: khoa_, "aria-label": "Kiểu chuyển cảnh", onchange: e => tpChuyen(id, e.target.value, c.fade) }, Object.entries(nhom).map(([ten, ds]) => h("optgroup", { label: ten }, ds.map(([k, chu]) => h("option", { value: k, selected: k === nay }, chu))))), h("label", { class: "td-truot" }, h("span", {}, "Dài"), so_, keo), nay === "zoom_xuyen" && ddDiem(c, khoa_), dbGiu(c) && h("p", { class: "mo td-file" }, "Hình đứng lại ở mép vì hai clip hết hình dư."),
    h("div", { class: "td-nutnho hai" }, h("button", { type: "button", onclick: () => { TD.X.dung(); TD.X.toi(Math.max(0, c.dau - c.fade / 2 - Math.round(fps / 2))); TD.X.phat(); } }, "Xem thử"), h("button", { type: "button", disabled: khoa_, onclick: tpBoNoi }, "Bỏ")), h("button", { type: "button", disabled: khoa_, title: "Chỗ nào thiếu hình dư thì hình đứng lại ở mép", onclick: () => { const va = dbDatChHet(tdB(), day_, c.fade); va ? lamDung("Áp chuyển cảnh cho cả phim", va) : bao("Mọi chỗ nối đã giống nhau"); } }, "Áp cho mọi chỗ nối")];
}
const tpChonHoa = (ds, khoa_) => ds.every(c => c.lop !== "V1") && h("label", { class: "td-chon" }, h("span", {}, "Hòa với hình dưới"), h("select", { disabled: khoa_, onchange: e => { const v = e.target.value; tdSuaHinh("Đổi cách hòa", ({ hoa: _, ...o }) => v === "thuong" ? o : { ...o, hoa: v }); veTcDung(); } }, Object.entries(HU_HOA).map(([k, chu]) => h("option", { value: k, selected: k === (hvDoc(ds[0].hinh).hoa || "thuong") }, chu))));
