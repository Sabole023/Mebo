"use strict";
// Các thao tác dựng, tính bằng khung hình, không đụng tới trang (tests/test_dungloi.py).
// Mỗi thao tác trả về bản vá { id: clip mới | null nếu bỏ }, hoặc null nếu không làm được. Hoàn tác là bản vá ngược.

if (typeof module !== "undefined") globalThis.hvDoiGio = require("./hinhve.js").hvDoiGio;
const dbDai = c => c.ra - c.vao, dbCuoi = c => c.dau + c.ra - c.vao;
const dbToc_ = c => c.toc || 1, dbKhung = (B, c) => { const f = B.tep[c.tep]; return f ? Math.floor(f.khung / Math.abs(dbToc_(c)) + 1e-6) : 0; }; // clip đổi tốc độ: vao, ra tính theo khung trên phim, nên độ dài luôn là ra - vao; tua ngược thì đếm từ cuối file
const dbKhoa = c => dbToc_(c) === 1 ? c.tep : `${c.tep}|${dbToc_(c)}`; // tên bản xem nhẹ của clip này
const dbPhat = (B, c, v) => { const t = dbToc_(c); return t > 0 ? v * t : v * -t + (B.tep[c.tep]?.khung ?? 0) - dbKhung(B, c) * -t; }; // khung v của clip nằm ở khung nào của bản xem (tua ngược thì bản xem đã đảo sẵn)
const dbGoc = (B, c, v) => { const t = dbToc_(c); return t > 0 ? Math.floor(v * t + 1e-6) : Math.max(0, Math.ceil((dbKhung(B, c) - v) * -t - 1e-6) - 1); }; // và ở khung nào của file gốc
const dbTheoLop = (ds, lop) => ds.filter(c => c.lop === lop).sort((a, b) => a.dau - b.dau);
const dbPhim = B => Math.max(0, ...B.clip.filter(c => c.lop === "V1").map(dbCuoi));
const dbNhom = (B, ids) => { const n = new Set(B.clip.filter(c => ids.includes(c.id) && c.noi).map(c => c.noi)); return B.clip.filter(c => ids.includes(c.id) || n.has(c.noi)).map(c => c.id); };

function dbMucTai(muc, t) { // dB ở giây t, nối thẳng giữa các mốc như lúc tạo phim
  const m = muc.split(/\s+/).filter(Boolean).map(x => x.split(":").map(Number)); if (!m.length) return 0;
  if (t <= m[0][0]) return m[0][1];
  for (let i = 1; i < m.length; i++) if (t < m[i][0]) return m[i - 1][1] + (m[i][1] - m[i - 1][1]) * (t - m[i - 1][0]) / (m[i][0] - m[i - 1][0]);
  return m.at(-1)[1];
}
const dbGiay = x => +x.toFixed(3);
function dbCatMuc(muc, tu, dai) { // phần của đường âm lượng nằm trong [tu, tu + dai), tính lại từ 0
  if (!muc.trim()) return "";
  const giua = muc.split(/\s+/).filter(Boolean).map(x => x.split(":").map(Number)).filter(([t]) => t > tu + .001 && t < tu + dai - .001).map(([t, v]) => [dbGiay(t - tu), v]);
  const ra = [[0, dbMucTai(muc, tu)], ...giua, [dbGiay(dai), dbMucTai(muc, tu + dai)]].filter(([t], i, a) => !i || t > a[i - 1][0]);
  return ra.every(([, v]) => v === ra[0][1]) ? (ra[0][1] ? `0:${+ra[0][1].toFixed(2)}` : "") : ra.map(([t, v]) => `${t}:${+v.toFixed(2)}`).join(" ");
}
function dbMucFade(c, fps) { // to dần nhỏ dần viết thành đường âm lượng, để cắt đôi không bị hụt tiếng ở chỗ cắt
  const d = dbDai(c) / fps, f = Math.min(c.fade / fps, d / 2); if (!f) return c.muc;
  const cong = [[0, -60], [.125, -18], [.25, -12], [.5, -6], [.75, -2.5], [1, 0]], t = new Set([...cong.map(([k]) => dbGiay(k * f)), ...cong.map(([k]) => dbGiay(d - k * f)), ...c.muc.split(/\s+/).filter(Boolean).map(x => +x.split(":")[0]).filter(x => x > 0 && x < d)]);
  const them = x => { const k = Math.min(1, x / f, (d - x) / f); for (let i = 1; i < cong.length; i++) if (k <= cong[i][0]) return cong[i - 1][1] + (cong[i][1] - cong[i - 1][1]) * (k - cong[i - 1][0]) / (cong[i][0] - cong[i - 1][0]); return 0; };
  return [...t].sort((a, b) => a - b).map(x => `${x}:${+Math.max(-99, dbMucTai(c.muc, x) + them(x)).toFixed(2)}`).join(" ");
}

function dbBao(c, fps) { // [[giây, hệ số]] để phát: âm lượng, đường âm lượng và to dần nhỏ dần, giống loc_tieng của vedit.py
  const d = dbDai(c) / fps, f = Math.min(c.fade / fps || .02, d / 2), m = c.muc.split(/\s+/).filter(Boolean).map(x => x.split(":").map(Number)), t = new Set([0, f, d - f, d]);
  m.forEach(([a, u], i) => { t.add(a); const [b, v] = m[i + 1] || [a, u], n = Math.ceil(Math.abs(v - u)); for (let k = 1; k < n; k++) t.add(a + (b - a) * k / n); });
  return [...t].filter(x => x >= 0 && x <= d).sort((a, b) => a - b).map(x => [x, 10 ** ((c.db + dbMucTai(c.muc, x)) / 20) * Math.max(0, Math.min(1, x / f, (d - x) / f))]);
}

function dbSuaFade(B, ds) { // dissolve thiếu hình dư hoặc clip quá ngắn thì rút lại, đúng luật của vedit.py load
  for (const lop of new Set(ds.filter(c => c.lop[0] === "V").map(c => c.lop))) {
    let truoc = null;
    for (const c of dbTheoLop(ds, lop)) {
      if (c.fade) {
        const du = truoc && dbCuoi(truoc) === c.dau ? Math.min(c.fade, 2 * c.vao, 2 * (dbKhung(B, truoc) - truoc.ra), dbDai(c), dbDai(truoc) - Math.floor(truoc.fade / 2)) : 0;
        c.fade = Math.max(0, Math.floor(du / 2) * 2);
      }
      truoc = c;
    }
  }
}
function dbKiem(B) {
  const loi = [];
  for (const lop of new Set(B.clip.map(c => c.lop))) {
    let t = null;
    for (const c of dbTheoLop(B.clip, lop)) {
      const f = B.tep[c.tep], ten = `${lop} clip ${c.id}`;
      if (![c.vao, c.ra, c.dau, c.fade].every(Number.isInteger)) loi.push(`${ten}: mốc lẻ`);
      if (c.vao < 0 || c.ra <= c.vao || c.dau < 0 || (f && !f.mat && c.ra > dbKhung(B, c))) loi.push(`${ten}: ngoài file`);
      if (t && dbCuoi(t) > c.dau) loi.push(`${ten}: đè clip ${t.id}`);
      if (lop[0] === "V" && c.fade) { const h = c.fade / 2; if (c.fade % 2 || !t || dbCuoi(t) !== c.dau || c.vao < h || t.ra + h > dbKhung(B, t) || Math.min(dbDai(c), dbDai(t)) < c.fade + Math.floor(t.fade / 2)) loi.push(`${ten}: chuyển cảnh thiếu hình`); }
      t = c;
    }
  }
  return loi;
}

// ---------- Khung làm việc ----------
function dbDat(B, va) { // áp bản vá; trả về [bản mới, bản vá ngược]
  const nguoc = {}, m = new Map(B.clip.map(c => [c.id, c])); if (va.lop) { nguoc.lop = B.lop || {}; B = { ...B, lop: va.lop }; }
  for (const [k, c] of Object.entries(va)) { if (k === "lop") continue; const id = +k; nguoc[id] = m.get(id) ?? null; if (c) m.set(id, { ...m.get(id), ...c }); else m.delete(id); }
  return [{ ...B, clip: [...m.values()].sort((a, b) => a.id - b.id) }, nguoc];
}
function dbLam(B, viec) { // viec sửa thẳng trên bản chép; sai luật thì cả thao tác bị bỏ
  const L = { ds: B.clip.map(c => ({ ...c })), tay: new Set(), id: Math.max(0, ...B.clip.map(c => c.id)), noi: Math.max(0, ...B.clip.map(c => c.noi)) };
  L.lay = id => L.ds.find(c => c.id === id); L.bo = ids => (L.ds = L.ds.filter(c => !ids.includes(c.id)));
  L.them = c => { const m = { ...c, id: ++L.id }; L.ds.push(m); L.tay.add(m.id); return m; };
  if (viec(L) === false) return null;
  dbSuaFade(B, L.ds);
  for (const c of L.ds) if (L.tay.has(c.id)) c.giu = true;
  if (dbKiem({ ...B, clip: L.ds }).length) return null;
  const cu = new Map(B.clip.map(c => [c.id, c])), va = {};
  for (const c of L.ds) { if (JSON.stringify(cu.get(c.id)) !== JSON.stringify(c)) va[c.id] = c; cu.delete(c.id); }
  for (const id of cu.keys()) va[id] = null;
  return Object.keys(va).length ? va : null;
}
function dbDay(L, tu, n, tru = []) { // đẩy mọi thứ bắt đầu từ mốc tu đi n khung, cả các lớp khác, để tiếng và chữ còn khớp hình
  if (!n) return; const V1 = L.ds.filter(c => c.lop === "V1"), nen_ = c => n > 0 && c.dau === tu && c.lop[0] === "A" && !c.noi && V1.some(v => v.dau > c.dau && v.dau < dbCuoi(c)); // nhạc chạy dưới nhiều cảnh thì nằm yên khi chèn ngay đầu nó
  for (const lop of new Set(L.ds.map(c => c.lop))) {
    let truoc = null;
    for (const c of dbTheoLop(L.ds, lop)) {
      if (tru.includes(c.id)) continue;
      if (c.dau >= tu && !nen_(c)) {
        let d = c.dau + n;
        if (truoc && d < dbCuoi(truoc)) {
          if (c.noi) { if (d <= truoc.dau) L.bo([truoc.id]); else { truoc.ra = truoc.vao + d - truoc.dau; truoc.noi = 0; } } // tiếng đi liền hình thì phải khớp hình; tiếng tràn của clip trước nhường chỗ
          else d = dbCuoi(truoc);
        }
        c.dau = Math.max(0, d);
      }
      truoc = c;
    }
  }
}
const dbTrong = (ds, lop, dau, dai, tru = []) => !ds.some(c => c.lop === lop && !tru.includes(c.id) && c.dau < dau + dai && dbCuoi(c) > dau);
function dbLopTrong(ds, loai, dau, dai, uuTien, tru = []) { // lớp còn trống ở đúng chỗ đó, ưu tiên lớp đang muốn
  for (const lop of [uuTien, ...Array.from({ length: 98 }, (_, i) => loai + (i + (loai === "V" ? 2 : 1)))]) if (lop && dbTrong(ds, lop, dau, dai, tru)) return lop;
  return null;
}
function dbCho(ds, lop, dau, dai, tru = []) { // chỗ trống gần nhất trên lớp này
  const k = dbTheoLop(ds, lop).filter(c => !tru.includes(c.id)), cho = [0, ...k.map(dbCuoi)].map((a, i) => [a, k[i]?.dau ?? Infinity]).filter(([a, b]) => b - a >= dai).map(([a, b]) => Math.min(Math.max(dau, a), b - dai));
  return cho.reduce((x, y) => Math.abs(y - dau) < Math.abs(x - dau) ? y : x);
}
const dbMoiNoi = (ds, f) => [0, ...dbTheoLop(ds, "V1").map(dbCuoi)].reduce((x, y) => Math.abs(y - f) < Math.abs(x - f) ? y : x);
function dbChen(L, nhom, f) { // đặt nhóm clip vào chỗ nối gần f nhất của lớp Hình, phần sau lùi lại
  const hinh_ = nhom.find(c => c.lop[0] === "V"), cho = dbMoiNoi(L.ds, f), dai = dbDai(hinh_), lech = cho - hinh_.dau;
  dbDay(L, cho, dai); hinh_.lop = "V1"; hinh_.fade = 0; hinh_.dau = cho; L.ds.push(hinh_);
  for (const c of nhom) if (c !== hinh_) { c.dau = Math.max(0, c.dau + lech); c.lop = dbLopTrong(L.ds, c.lop[0], c.dau, dbDai(c), c.lop); L.ds.push(c); }
}
function dbRut(L, ids) { // lấy ra khỏi timeline; lớp Hình khép lại chỗ trống
  const ra = ids.map(L.lay).filter(Boolean), V = ra.filter(c => c.lop === "V1").sort((a, b) => b.dau - a.dau); L.bo(ids);
  for (const c of V) dbDay(L, dbCuoi(c), -dbDai(c));
  return ra;
}

// ---------- Thao tác ----------
const dbXoa = (B, ids, khep = true) => dbLam(B, L => { ids = dbNhom(B, ids); if (!ids.length) return false; if (khep) dbRut(L, ids); else L.bo(ids); });
const dbTach = (B, ids) => dbLam(B, L => { for (const id of dbNhom(B, ids)) L.lay(id).noi = 0; });
const dbLopAm = (B, lop) => { const x = B.lop?.[lop] || {}; return x.tat ? 0 : 10 ** ((x.db || 0) / 20); }; // hệ số của cả lớp
const dbSuaLop = (B, lop, doi) => { const x = { db: 0, tat: false, ...B.lop?.[lop], ...doi }, cu = { db: 0, tat: false, ...B.lop?.[lop] }; return x.db === cu.db && x.tat === cu.tat ? null : { lop: { ...B.lop, [lop]: x } }; };
const dbSua = (B, ids, doi) => dbLam(B, L => { for (const id of ids) { const c = L.lay(id); if (!c) continue; Object.assign(c, doi); L.tay.add(id); } });
const dbToc = (B, ids, toc) => dbLam(B, L => { // giữ đúng đoạn hình đang dùng, chỉ đổi độ dài; cả nhóm đi cùng
  if (!(Math.abs(toc) >= .1 && Math.abs(toc) <= 10)) return false; const fps = B.fps[0] / B.fps[1]; let lam = 0;
  for (const id of dbNhom(B, ids).sort((a, b) => (L.lay(b).lop === "V1") - (L.lay(a).lop === "V1"))) {
    const c = L.lay(id), cu = dbToc_(c); if (!c || cu === toc || B.tep[c.tep]?.anh || B.tep[c.tep]?.mat) continue;
    const day = c.lop === "V1", cuoi = dbCuoi(c), dai0 = dbDai(c), n0 = dbKhung(B, c), a = Math.abs(cu), b = Math.abs(toc), goc = cu < 0 ? n0 - c.ra : c.vao, k = dbKhung(B, { ...c, toc }), dai = Math.min(k, Math.max(1, Math.round(dai0 * a / b))), dau = Math.min(k - dai, Math.round(goc * a / b));
    if (!day && !dbTrong(L.ds, c.lop, c.dau, dai, [id])) return false;
    if (day) dbDay(L, cuoi, dai - dai0, dbNhom(B, [id]));
    c.vao = toc < 0 ? k - dau - dai : dau; c.ra = c.vao + dai; c.toc = toc; L.tay.add(id); lam++;
    if (c.hinh) c.hinh = hvDoiGio(c.hinh, 0, dai / dai0);
    if (c.muc) c.muc = c.muc.split(/\s+/).filter(Boolean).map(m => { const [t, v] = m.split(":"); return `${dbGiay(+t * dai / dai0)}:${v}`; }).filter((m, i, x) => !i || +m.split(":")[0] > +x[i - 1].split(":")[0]).join(" ");
  }
  return lam > 0;
});
const dbCat = (B, f, ids = []) => dbLam(B, L => {
  const fps = B.fps[0] / B.fps[1], trung = c => c.dau < f && dbCuoi(c) > f;
  let ds = L.ds.filter(c => trung(c) && dbNhom(B, ids).includes(c.id));
  if (!ds.length) { const v = L.ds.find(c => c.lop === "V1" && trung(c)); ds = v ? L.ds.filter(c => trung(c) && dbNhom(B, [v.id]).includes(c.id)) : []; }
  if (!ds.length) return false;
  const nhom = {};
  for (const c of ds) {
    if (c.lop[0] === "A") { c.muc = dbMucFade(c, fps); c.fade = 0; }
    const k = f - c.dau, muc = c.muc, dai = dbDai(c), m = L.them({ ...c, vao: c.vao + k, dau: f, fade: 0, muc: dbCatMuc(muc, k / fps, (dai - k) / fps), hinh: hvDoiGio(c.hinh || "", k / fps), noi: c.noi ? nhom[c.noi] ??= ++L.noi : 0 });
    c.ra = c.vao + k; c.muc = dbCatMuc(muc, 0, k / fps); L.tay.add(c.id);
  }
});
// Kéo mép: dau là mép trái. Lớp Hình thì phần sau tự dồn theo; lớp khác thì dừng ở clip bên cạnh.
const dbTia = (B, id, dau, f) => dbLam(B, L => {
  const c = L.lay(id), fps = B.fps[0] / B.fps[1]; if (!c) return false;
  const cung = dbNhom(B, [id]).map(L.lay).filter(x => dau ? x.vao === c.vao && x.dau === c.dau : x.ra === c.ra && dbCuoi(x) === dbCuoi(c)), chinh = c.lop === "V1" || cung.some(x => x.lop === "V1");
  let n = f - (dau ? c.dau : dbCuoi(c));
  for (const x of cung) {
    n = dau ? Math.max(-x.vao, Math.min(n, dbDai(x) - 1)) : Math.max(1 - dbDai(x), Math.min(n, (B.tep[x.tep] ? dbKhung(B, x) : x.ra) - x.ra));
    if (!chinh) { const k = dbTheoLop(L.ds, x.lop), i = k.indexOf(x); n = dau ? Math.max(n, (i ? dbCuoi(k[i - 1]) : 0) - x.dau) : Math.min(n, (k[i + 1]?.dau ?? Infinity) - dbCuoi(x)); }
  }
  if (!n) return false;
  const cuoi = dbCuoi(c);
  if (chinh) dbDay(L, cuoi, dau ? -n : n, n < 0 === dau ? [] : cung.map(x => x.id));
  for (const x of cung) {
    if (dau) { if (x.muc && n > 0) x.muc = dbCatMuc(x.muc, n / fps, (dbDai(x) - n) / fps); else if (x.muc) x.muc = x.muc.split(/\s+/).map(m => { const [t, v] = m.split(":"); return `${dbGiay(+t - n / fps)}:${v}`; }).join(" "); x.vao += n; if (x.hinh) x.hinh = hvDoiGio(x.hinh, n / fps); if (!chinh) x.dau += n; }
    else x.ra += n;
    L.tay.add(x.id);
  }
});
const dbCatDau = (B, f) => { const c = B.clip.find(x => x.lop === "V1" && x.dau < f && dbCuoi(x) > f); return c ? dbTia(B, c.id, true, f) : null; };
const dbCatDuoi = (B, f) => { const c = B.clip.find(x => x.lop === "V1" && x.dau < f && dbCuoi(x) > f); return c ? dbTia(B, c.id, false, f) : null; };
// Dời: vào lớp Hình là đổi thứ tự; lớp khác là nằm đúng chỗ thả, hoặc chỗ trống gần nhất.
const dbDoi = (B, id, f, lop) => dbLam(B, L => {
  const c = L.lay(id); lop ||= c?.lop; if (!c || lop[0] !== c.lop[0] || !/^[VA][1-9]\d?$/.test(lop)) return false;
  const ids = dbNhom(B, [id]); f = Math.max(0, Math.round(f));
  if (lop === "V1") { const ra = dbRut(L, ids); dbChen(L, ra, f); for (const x of ra) L.tay.add(x.id); return; }
  if (c.lop === "V1") { if (dbTheoLop(L.ds, "V1").length < 2) return false; dbRut(L, ids); } else L.bo(ids);
  const n = dbCho(L.ds, lop, f, dbDai(c)) - c.dau; c.lop = lop; c.fade = c.lop[0] === "V" ? 0 : c.fade; c.dau += n; L.ds.push(c); L.tay.add(id);
  for (const x of ids.filter(i => i !== id).map(i => B.clip.find(y => y.id === i))) { const m = { ...x, dau: Math.max(0, x.dau + n), fade: x.lop[0] === "V" ? 0 : x.fade }; m.lop = dbLopTrong(L.ds, x.lop[0], m.dau, dbDai(m), x.lop === "V1" ? null : x.lop); L.ds.push(m); L.tay.add(m.id); }
});
function dbGop(B, ...viec) { // nhiều thao tác liền nhau thành một lần hoàn tác
  let X = B; for (const v of viec) { const va = v(X); if (!va) return null; X = dbDat(X, va)[0]; }
  const cu = new Map(B.clip.map(c => [c.id, c])), va = {}; for (const c of X.clip) { if (JSON.stringify(cu.get(c.id)) !== JSON.stringify(c)) va[c.id] = c; cu.delete(c.id); } for (const id of cu.keys()) va[id] = null;
  return Object.keys(va).length ? va : null;
}
const dbThem = (B, tep, f, lop, note = "", { dai: dai_, lut = "", hinh = "" } = {}) => dbLam(B, L => { // B.tep phải có sẵn thông tin của tep
  const t = B.tep[tep]; if (!t || t.mat || !t.khung) return false;
  const dai = t.anh ? Math.min(t.khung, dai_ ?? Math.round(5 * B.fps[0] / B.fps[1])) : t.khung, goc = { tep, vao: 0, ra: dai, toc: 1, hinh, dau: Math.max(0, Math.round(f)), fade: 0, gain: "0", db: 0, muc: "", lut, note, noi: 0, giu: true, cot: {} }, noi = t.hinh && t.tieng ? ++L.noi : 0;
  if (!t.hinh) { const l = lop?.[0] === "A" ? lop : "A1"; goc.dau = lop ? dbCho(L.ds, l, goc.dau, t.khung) : goc.dau; L.them({ ...goc, lop: lop ? l : dbLopTrong(L.ds, "A", goc.dau, t.khung, "A1") }); return; }
  const v = { ...goc, id: ++L.id, lop: "V1", noi }, a = noi && { ...goc, id: ++L.id, lop: "A1", noi };
  if ((lop ?? "V1") === "V1") return void dbChen(L, a ? [v, a] : [v], f);
  v.dau = dbCho(L.ds, lop, v.dau, dai); v.lop = lop; L.ds.push(v);
  if (a) { a.dau = v.dau; a.lop = dbLopTrong(L.ds, "A", a.dau, t.khung, "A1"); L.ds.push(a); }
});
function dbHut(B, f, gan, tru = [], them = []) { // mốc để hút tới: mép các clip, đầu phim, kim
  let tot = null; for (const m of [0, ...them, ...B.clip.filter(c => !tru.includes(c.id)).flatMap(c => [c.dau, dbCuoi(c)])]) if (Math.abs(m - f) <= gan && (tot === null || Math.abs(m - f) < Math.abs(tot - f))) tot = m;
  return tot;
}

// ---------- Lịch sử ----------
function dbGhi(S, ten, va) { // S: { ban, lich, vi } ; trả về trạng thái mới
  if (!va) return S; const [ban, day] = dbDat(S.ban, va), nguoc = {}; // cả hai chỉ còn giữ phần đã đổi, để bản nháp nhẹ
  va = { ...va };
  for (const [id, cu] of Object.entries(day)) { const moi = va[id]; if (id !== "lop" && cu && moi) { const k = Object.keys(moi).filter(x => JSON.stringify(cu[x]) !== JSON.stringify(moi[x])); va[id] = Object.fromEntries(k.map(x => [x, moi[x]])); nguoc[id] = Object.fromEntries(k.map(x => [x, cu[x]])); } else nguoc[id] = cu; }
  const lich = [...S.lich.slice(0, S.vi), { ten, xuoi: va, nguoc }].slice(-100);
  return { ...S, ban, lich, vi: lich.length };
}
const dbLui = S => S.vi ? { ...S, ban: dbDat(S.ban, S.lich[S.vi - 1].nguoc)[0], vi: S.vi - 1 } : S;
const dbToi = S => S.vi < S.lich.length ? { ...S, ban: dbDat(S.ban, S.lich[S.vi].xuoi)[0], vi: S.vi + 1 } : S;
const dbTc = (f, fps) => { const n = Math.round(fps), s = Math.floor(f / n), p = x => String(x).padStart(2, "0"); return `${p(Math.floor(s / 3600))}:${p(Math.floor(s / 60) % 60)}:${p(s % 60)}:${p(f % n)}`; };

if (typeof module !== "undefined") module.exports = { dbBao, dbCat, dbCatDau, dbCatDuoi, dbCatMuc, dbCuoi, dbDai, dbDat, dbDoi, dbGhi, dbGoc, dbGop, dbHut, dbKhoa, dbKhung, dbKiem, dbLopAm, dbLui, dbMucTai, dbPhat, dbPhim, dbSua, dbSuaLop, dbTach, dbTc, dbThem, dbTia, dbToc, dbToi, dbXoa };
