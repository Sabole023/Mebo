"use strict";
// Bộ xem trước của màn Tự chỉnh: ghép các lớp bằng card hình, tiếng phát theo từng mẫu và làm đồng hồ cho hình.

const XEM_CAO = { nhe: 360, vua: 540, net: 720 };
const xemTre = ms => new Promise(r => setTimeout(r, ms));

function xemGl(cv) {
  const g = cv.getContext("webgl2", { alpha: false, antialias: false, depth: false }); if (!g) return null;
  const V = hvGl(g); if (!V) return null; const { kieu } = V; g.enable(g.BLEND); g.blendFuncSeparate(g.SRC_ALPHA, g.ONE_MINUS_SRC_ALPHA, g.ONE, g.ONE_MINUS_SRC_ALPHA);
  g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); g.pixelStorei(g.UNPACK_ALIGNMENT, 1);
  const G = { g, V, tex() { const t = g.createTexture(); g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, t); kieu(g.TEXTURE_2D); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, 1, 1, 0, g.RGBA, g.UNSIGNED_BYTE, new Uint8Array(4)); return t; },
    nap(t, x) { g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, t); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, x); },
    lut({ n, so }) { const t = g.createTexture(), a = new Uint8Array(n ** 3 * 4); for (let i = 0; i < n ** 3; i++) { for (let k = 0; k < 3; k++) a[i * 4 + k] = Math.round(Math.min(1, Math.max(0, so[i * 3 + k])) * 255); a[i * 4 + 3] = 255; }
      g.activeTexture(g.TEXTURE1); g.bindTexture(g.TEXTURE_3D, t); kieu(g.TEXTURE_3D); g.texImage3D(g.TEXTURE_3D, 0, g.RGBA8, n, n, n, 0, g.RGBA, g.UNSIGNED_BYTE, a); return { t, n }; },
    xoa() { g.viewport(0, 0, cv.width, cv.height); g.clearColor(0, 0, 0, 1); g.clear(g.COLOR_BUFFER_BIT); },
    den: a => V.den(a, cv.width, cv.height), ve: (t, w, h, a = 1, lut = null, s) => V.ve(t, w, h, cv.width, cv.height, { a, lut, s }) }; // không có s thì nằm trọn trong khung
  return G;
}

// Phát tiếng: lấy từng giây của bản tiếng, xếp đúng mẫu, nên các đoạn nối nhau không hở và hình bám theo được.
const XEM_TAN = 48000, XEM_BU = .906; // bộ chặn đỉnh của trình duyệt tự nâng tiếng lên một chút
function xemTieng() {
  let ctx, tong, chung, do2, lopG = new Map(), day = [], da = new Set(), T0 = 0, tu = 0, kho = new Map(), lan = 0, muc = 1;
  const mo = () => { if (ctx) return; ctx = new AudioContext({ sampleRate: XEM_TAN, latencyHint: "interactive" }); tong = ctx.createGain(); tong.gain.value = muc * XEM_BU; chung = ctx.createGain(); chung.connect(tong); const ch = ctx.createChannelSplitter(2); chung.connect(ch); do2 = [0, 1].map(i => { const a = ctx.createAnalyser(); a.fftSize = 2048; ch.connect(a, i); return a; }); const c = ctx.createDynamicsCompressor(); c.threshold.value = -1.5; c.knee.value = 0; c.ratio.value = 20; c.attack.value = .002; c.release.value = .1; tong.connect(c).connect(ctx.destination); };
  const giay = (url, i) => { // giây thứ i của file
    const k = `${url}|${i}`; let x = kho.get(k); if (x) { kho.delete(k); kho.set(k, x); return x; }
    x = fetch(url, { headers: { Range: `bytes=${44 + i * XEM_TAN * 4}-${43 + (i + 1) * XEM_TAN * 4}` } }).then(r => r.status === 206 ? r.arrayBuffer() : null).then(b => {
      const n = b ? Math.floor(b.byteLength / 4) : 0; if (!n) return null; const s = new Int16Array(b, 0, n * 2), a = ctx.createBuffer(2, n, XEM_TAN), L = a.getChannelData(0), R = a.getChannelData(1);
      for (let j = 0; j < n; j++) { L[j] = s[2 * j] / 32768; R[j] = s[2 * j + 1] / 32768; } return a; }).catch(() => { kho.delete(k); return null; });
    kho.set(k, x); if (kho.size > 90) kho.delete(kho.keys().next().value); return x;
  };
  const dung = () => { lan++; for (const x of day) try { x.disconnect(); x.stop?.(); } catch { /* đã hết */ } day = []; da = new Set(); };
  return {
    datLop(B, rieng) { for (const [l, g] of lopG) g.gain.setTargetAtTime(rieng.size && !rieng.has(l) ? 0 : dbLopAm(B, l), ctx.currentTime, .01); }, // âm lượng cả lớp, nghe riêng
    dinh: () => !ctx || ctx.state !== "running" ? [0, 0] : do2.map(a => { const x = new Float32Array(2048); a.getFloatTimeDomainData(x); let m = 0; for (const v of x) m = Math.max(m, Math.abs(v)); return m; }), // đỉnh trái, phải trước nút âm lượng nghe
    datMuc(v) { muc = v; if (tong) tong.gain.value = v * XEM_BU; },
    async bat(t) { mo(); await ctx.resume(); dung(); tu = t; T0 = Math.ceil((ctx.currentTime + .06) * XEM_TAN) / XEM_TAN; },
    dung() { dung(); ctx?.suspend(); }, dong() { dung(); ctx?.close(); ctx = null; lopG.clear(); kho.clear(); },
    nay: () => ctx && ctx.state === "running" ? tu + ctx.currentTime - T0 - (ctx.outputLatency || ctx.baseLatency || 0) : null, // giây trên phim đang nghe thấy
    xep(B, duong, rieng = new Set()) { // xếp trước hai giây
      if (!ctx) return; const fps = B.fps[0] / B.fps[1], het = tu + ctx.currentTime - T0 + 2, l = lan;
      for (const c of B.clip) {
        const url = c.lop[0] === "A" && duong(c), dau = c.dau / fps, cuoi = dbCuoi(c) / fps; if (!url || dau > het || cuoi <= tu) continue;
        const lech = c.vao / fps - dau; let vol = null; // giây trong file = giây trên phim + lech
        for (let i = Math.floor(Math.max(tu, dau) + lech + 1e-6); i < c.ra / fps && i - lech < het; i++) {
          const k = `${c.id}|${i}`; if (da.has(k)) continue; da.add(k);
          if (!vol) { vol = day.find(x => x.clip === c.id); if (!vol) { vol = ctx.createGain(); vol.clip = c.id; let g = lopG.get(c.lop); if (!g) { lopG.set(c.lop, g = ctx.createGain()); g.gain.value = rieng.size && !rieng.has(c.lop) ? 0 : dbLopAm(B, c.lop); g.connect(chung); } vol.connect(g); day.push(vol); const bao = dbBao(c, fps), t = x => T0 + dau + x - tu; let dat = false;
            bao.forEach(([x, v], j) => { if (t(x) < T0) return; if (!dat) { dat = true; const [px, pv] = bao[j - 1] || [x, v]; vol.gain.setValueAtTime(j && x > px ? pv + (v - pv) * (tu - dau - px) / (x - px) : v, Math.max(T0, t(px))); } vol.gain.linearRampToValueAtTime(v, t(x)); }); } }
          giay(url, i).then(a => { if (!a || l !== lan) return;
            const a0 = Math.max(i, c.vao / fps, tu + lech), a1 = Math.min(i + a.length / XEM_TAN, c.ra / fps); let khi = T0 + a0 - lech - tu, tre = Math.max(0, ctx.currentTime + .005 - khi); if (a1 - a0 - tre <= 0) return;
            const s = ctx.createBufferSource(); s.buffer = a; s.connect(vol); s.start(khi + tre, a0 - i + tre, a1 - a0 - tre); day.push(s); s.onended = () => { day = day.filter(x => x !== s); }; });
        }
      }
    } };
}

// lay(): { B, duong(tep, "hinh" | "tieng"), lut } hiện tại. bao: { nhip(khung), doi(đang phát), tut(), net(tep, giây) }
function taoXem(cv, lay, bao) {
  const G = xemGl(cv); if (!G) return null;
  const tieng = xemTieng(), o = new Map(), luts = new Map(); let ranh = [], F = 0, chay = false, song = true, raf = 0, goc = null, can = true, henNet, lanNet = 0, net = new Map(), do_ = null, tocMay = 0, soKhung = 0;
  const B = () => lay().B, fps = () => B().fps[0] / B().fps[1], cuoi = () => dbPhim(B());
  const noiTiep = (() => { let ban, m; return () => { if (ban === B()) return m; ban = B(); m = new Map(); // đoạn vừa cắt đôi thì hai nửa dùng chung một trình phát, không bị khựng ở chỗ cắt
    for (const lop of new Set(ban.clip.map(c => c.lop))) { let t = null; for (const c of dbTheoLop(ban.clip, lop)) { m.set(c.id, t && dbKhoa(t) === dbKhoa(c) && t.ra === c.vao && dbCuoi(t) === c.dau && !dbRong(c) ? m.get(t.id) : c.id); t = c; } } return m; }; })();
  // Các hình cần có ở khung f: [clip, độ đậm], dưới lên trên. them: tính cả thứ sắp tới
  function canCo(f, them = 0) {
    const ra = [], ds = B().clip.filter(c => c.lop[0] === "V"), V1 = dbTheoLop(ds, "V1");
    V1.forEach((c, i) => { const h0 = c.fade / 2, h1 = (V1[i + 1]?.dau === dbCuoi(c) ? V1[i + 1].fade : 0) / 2; if (f + them >= c.dau - h0 && f < dbCuoi(c) + h1) ra.push([c, c.fade && f < c.dau + h0 ? Math.max(0, (f - c.dau + h0) / c.fade) : 1]); });
    for (const c of ds.filter(c => c.lop !== "V1").sort((a, b) => a.lop.slice(1) - b.lop.slice(1))) if (f + them >= c.dau && f < dbCuoi(c)) ra.push([c, 1]);
    return ra;
  }
  const laAnh = c => !!B().tep[c.tep]?.anh || dbRong(c), o_ = (c, f) => laAnh(c) ? c.vao + f - c.dau : Math.min(Math.max(1, dbKhung(B(), c)) - 1, Math.max(0, c.vao + f - c.dau)); // chuyển cảnh hết hình dư thì đứng ở khung mép
  const luc = (c, f) => Math.max(0, dbPhat(B(), c, o_(c, f)) / fps()) + .008, dong_ = ds => ds.filter(([c]) => !laAnh(c)), khoaNet = (c, f) => `${c.tep}|${dbGoc(B(), c, o_(c, f))}`;
  let hinhDoc = new Map(); const docHinh = chu => { let o = hinhDoc.get(chu); if (!o) { if (hinhDoc.size > 200) hinhDoc = new Map(); hinhDoc.set(chu, o = hvDoc(chu)); } return o; };
  const nho = f => { const m = new Map(); return chu => { let x = m.get(chu); if (!x) { if (m.size > 200) m.clear(); m.set(chu, x = f(chu)); } return x; }; }, docFx = nho(huDoc), docKieu = nho(cvDoc), chuTex = new Map(), anhMg = new Map(); dhXoaKho();
  function napMg(o1) { for (const ten of dhAnhCua(o1)) if (!anhMg.has(ten)) { const i = new Image(); anhMg.set(ten, i); i.onload = () => { if (!song) return; const k = Math.min(1, 1920 / Math.max(i.naturalWidth, i.naturalHeight)), c = document.createElement("canvas"); c.width = Math.max(1, Math.round(i.naturalWidth * k)); c.height = Math.max(1, Math.round(i.naturalHeight * k)); const g = c.getContext("2d"); g.imageSmoothingQuality = "high"; g.drawImage(i, 0, 0, c.width, c.height); dhNap(ten, c, c.width, c.height); can = true; if (!chay) ve(); bao.anhMg?.(); }; i.src = lay().anhMg(ten); } } // ảnh trong motion graphic
  function chuCua(c) { // chữ vẽ thẳng ở cỡ màn xem; đứng yên thì chỉ vẽ một lần
    const t = (F - c.dau) / fps(), dai = dbDai(c) / fps(), o1 = docKieu(c.kieu || ""), s = c.hinh ? hvTai(docHinh(c.hinh), t) : null, k = [cv.width, cv.height, c.chu, c.kieu, s && [s.x, s.y, s.co, s.xoay, s.mo], cvMoc(B().w, B().h, c.chu, o1, t, dai, F), phongLan, o1.anh && dhKhoLan].join("|"); if (o1.anh) napMg(o1); let x = chuTex.get(c.id);
    if (!x) { for (const [id, y] of chuTex) if (chuTex.size > 6 && !B().clip.some(b => b.id === id && b.dau <= F && dbCuoi(b) > F)) { G.g.deleteTexture(y.t); chuTex.delete(id); } chuTex.set(c.id, x = { t: G.tex(), cv: document.createElement("canvas") }); x.g = x.cv.getContext("2d"); }
    if (x.k !== k) { x.k = k; if (x.cv.width !== cv.width || x.cv.height !== cv.height) { x.cv.width = cv.width; x.cv.height = cv.height; } x.g.setTransform(1, 0, 0, 1, 0, 0); x.g.clearRect(0, 0, cv.width, cv.height); const { w, h } = B(); x.g.setTransform(cv.width / w, 0, 0, cv.height / h, 0, 0); x.o = cvVe(x.g, w, h, c.chu, o1, t, dai, s); G.nap(x.t, x.cv); }
    return x;
  }
  let phongLan = 0, M = null, henDich = 0;
  function dichSan() { // dịch sẵn công thức của các hiệu ứng trong phim, để lúc phát không khựng
    if (henDich || !song) return; const ds = []; for (const c of B().clip) { for (const x of docFx(c.fx || "")) ds.push([x.k, "fx"]); if (c.chuyen) ds.push([dbTenCh(c), "ch"]); } if (!ds.length) return; M ||= huGl(G.g, G.V); M.datNhe(caoNay <= 360);
    const lam = () => { henDich = 0; if (!song || chay) return; const t = performance.now(); while (ds.length && performance.now() - t < 12) M.dich(...ds.shift()); if (ds.length) henDich = setTimeout(lam, 30); }; henDich = setTimeout(lam, 60);
  }
  const anh = new Map(); // ảnh tĩnh: nạp một lần, dùng cho mọi khung
  function anhCua(c) { const src = lay().duong(c, "hinh"); if (!src) return null; let x = anh.get(src); if (!x) { anh.set(src, x = { t: G.tex(), w: 0, h: 0 }); const i = new Image(); i.onload = () => { if (!song) return; G.nap(x.t, i); x.w = i.naturalWidth; x.h = i.naturalHeight; can = true; if (!chay) ve(); }; i.src = src; } return x.w ? x : null; }
  function oCua(c) { // trình phát của clip này
    const k = noiTiep().get(c.id), src = lay().duong(c, "hinh"); let x = o.get(k);
    if (x && x.src !== src) { bo(k); x = null; } if (!src) return null; if (x) return x;
    x = ranh.pop() || { v: document.createElement("video"), t: G.tex() }; x.v.muted = true; x.v.preload = "auto"; x.v.playsInline = true; x.src = src; x.moi = x.co = false; x.v.src = src;
    const khung = () => { if (o.get(k) !== x) return; x.moi = can = true; soKhung++; x.v.requestVideoFrameCallback(khung); }; o.set(k, x); x.v.requestVideoFrameCallback(khung); x.v.onseeked = () => { x.moi = can = true; if (!chay) tua(); }; x.v.onloadeddata = x.v.onseeked; return x;
  }
  function bo(k) { const x = o.get(k); if (!x) return; o.delete(k); x.v.onseeked = x.v.onloadeddata = null; x.v.pause(); x.v.removeAttribute("src"); x.v.load(); if (ranh.length < 4) ranh.push(x); else G.g.deleteTexture(x.t); }
  function don(giu) { const k = new Set(giu.map(([c]) => noiTiep().get(c.id))); for (const x of [...o.keys()]) if (!k.has(x)) bo(x); }
  function layHinh(c) { // [ảnh, rộng, cao, thông số, lut] của clip ở khung F; null khi chưa có
    if (c.chu) return [chuCua(c).t, B().w, B().h, c.hinh ? { ...hvTai({}, 0), hoa: docHinh(c.hinh).hoa || "thuong" } : undefined, null];
    const n = laAnh(c) ? anhCua(c) || {} : !chay && net.get(khoaNet(c, F)), x = o.get(noiTiep().get(c.id)), { lut } = lay(); let t, w, h;
    if (n) { if (!n.w) return null; [t, w, h] = [n.t, n.w, n.h]; }
    else if (x && x.v.readyState >= 2) { if (x.moi || !x.co) { G.nap(x.t, x.v); x.moi = false; x.co = true; } [t, w, h] = [x.t, x.v.videoWidth, x.v.videoHeight]; }
    else if (x?.co) [t, w, h] = [x.t, x.v.videoWidth || 16, x.v.videoHeight || 9]; else return null;
    if (c.lut && lut[c.lut] && !luts.has(c.lut)) luts.set(c.lut, G.lut(lut[c.lut])); return [t, w, h, c.hinh ? hvTai(docHinh(c.hinh), (F - c.dau) / fps()) : undefined, luts.get(c.lut) || null];
  }
  function ve() {
    can = false; const ds = canCo(F); let thieu = false; if (ds.some(([c, a]) => c.fx || dbHu(c) || c.lop !== "V1" && (docHinh(c.hinh || "").hoa || "thuong") !== "thuong" || a < 1 && dbTenCh(c) !== "mo")) return veGhep(ds);
    G.xoa();
    for (const [c, a] of ds) {
      const x = layHinh(c); if (!x) { thieu = true; continue; } const [t, w, h, s, lut] = x;
      const mo = a < 1 && c.lop === "V1"; if (mo) { G.den(a); G.g.blendFunc(G.g.SRC_ALPHA, G.g.ONE); } // hình sau cộng vào phần hình trước đã nhạt đi, viền đen cũng mờ theo
      G.ve(t, w, h, a, lut, s); if (mo) G.g.blendFuncSeparate(G.g.SRC_ALPHA, G.g.ONE_MINUS_SRC_ALPHA, G.g.ONE, G.g.ONE_MINUS_SRC_ALPHA);
    }
    return !thieu;
  }
  function veGhep(ds) { // có hiệu ứng, chuyển cảnh riêng hay hòa lớp: vẽ từng lớp ra ảnh rồi ghép, cùng thứ tự với lúc tạo phim
    M ||= huGl(G.g, G.V); M.co(cv.width, cv.height, [B().w, B().h]); M.datNhe(caoNay <= 360); let nen = null, thieu = false;
    const mot = (c, trong) => { const x = layHinh(c); if (!x) thieu = true; const y = M.ve(() => x && G.ve(x[0], x[1], x[2], 1, x[4], x[3]), trong); return c.fx ? M.fx(y, docFx(c.fx), (F - c.dau) / fps()) : y; };
    for (const [c, a] of ds) {
      if (c.lop === "V1") { const x = mot(c, false); if (nen && a < 1) { const y = M.chuyen(dbTenCh(c), nen, x, a); M.tra(nen); M.tra(x); nen = y; } else { M.tra(nen); nen = x; } continue; }
      nen ||= M.ve(() => {}, false); if (dbHu(c)) { nen = M.fx(nen, docFx(c.fx || ""), (F - c.dau) / fps()); continue; }
      const x = mot(c, true), k = docHinh(c.hinh || "").hoa || "thuong"; if (k === "thuong") M.dan(x, nen); else { const y = M.hoa(k, nen, x); M.tra(nen); nen = y; } M.tra(x);
    }
    M.vao(null); G.xoa(); if (nen) { M.dan(nen, null); M.tra(nen); } return !thieu;
  }
  // Đang dừng: đưa mọi hình tới đúng khung rồi mới vẽ, để không chớp đen
  function tua() {
    const ds = dong_(canCo(F)); don(dong_(canCo(F, fps() * 1.5))); let doi = false;
    for (const [c] of ds) { const x = oCua(c); if (!x) continue; const t = luc(c, F); if (x.v.readyState < 1) doi = true; else if (Math.abs(x.v.currentTime - t) > .004) { doi = true; if (!x.v.seeking) x.v.currentTime = t; } else if (x.v.seeking || x.v.readyState < 2) doi = true; }
    if (!doi) ve(); return !doi;
  }
  async function lamNet() { // dừng yên thì lấy khung nét từ source
    const l = ++lanNet, f = F; await xemTre(350); if (l !== lanNet || chay || !song) return;
    const ds = dong_(canCo(f)).map(([c]) => c); if (!ds.length) return;
    try { const ra = await Promise.all(ds.map(async c => { const k = khoaNet(c, f); if (net.has(k)) return; const a = new Image(); a.src = await bao.net(c.tep, dbGoc(B(), c, o_(c, f)) / fps()); await a.decode(); return [k, a]; }));
      if (l !== lanNet || chay || !song) return; for (const [k, x] of net) if (net.size > 8) { G.g.deleteTexture(x.t); net.delete(k); }
      for (const x of ra) if (x) { const t = G.tex(); G.nap(t, x[1]); net.set(x[0], { t, w: x[1].naturalWidth, h: x[1].naturalHeight }); } co(true); ve();
    } catch { /* không lấy được thì giữ hình nhẹ */ }
  }
  let caoNay = 540;
  function co(to = false) { const { w, h } = B(), c = Math.min(h > w ? w : h, to ? 1080 : caoNay), k = c / Math.min(w, h), W = Math.round(w * k / 2) * 2, H = Math.round(h * k / 2) * 2; if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; } }
  function vong() {
    if (!chay || !song) return; raf = requestAnimationFrame(vong);
    const t = tieng.nay() ?? goc.t + (performance.now() - goc.luc) / 1000, f = Math.max(goc.f, Math.floor(t * fps() + 1e-4)), het = cuoi();
    if (f >= het) { API.dung(); API.toi(het - 1); return; }
    if (f !== F) { F = f; can = true; bao.nhip(F); }
    const ds = dong_(canCo(F)), sap = canCo(F, fps() * 1.5), truoc = dong_(sap); for (const [c] of sap) laAnh(c) && !dbRong(c) && anhCua(c); don(truoc);
    for (const [c] of truoc) { const x = oCua(c); if (!x || x.v.readyState < 1) continue;
      if (!ds.some(([d]) => noiTiep().get(d.id) === noiTiep().get(c.id))) { const d = luc(c, c.dau - c.fade / 2); if (!x.v.seeking && Math.abs(x.v.currentTime - d) > .02) x.v.currentTime = d; continue; } // sắp tới lượt: chờ sẵn ở khung đầu
    }
    for (const [c] of ds) { const x = o.get(noiTiep().get(c.id)); if (!x || x.v.readyState < 2) continue; const k = Math.abs(dbToc_(c)), v = c.vao - c.dau + t * fps(), q = Math.min(dbKhung(B(), c) - 1, Math.max(0, v)), muon = dbPhat(B(), c, q) / fps(), d = (x.v.currentTime - muon) / k;
      if (q !== v) { x.v.pause(); if (Math.abs(x.v.currentTime - muon - .008) > .02 && !x.v.seeking) x.v.currentTime = muon + .008; continue; } // đang đứng hình ở mép
      if (x.v.paused) x.v.play().catch(() => {}); if (Math.abs(d) > .3 && !x.v.seeking) x.v.currentTime = Math.max(0, muon + .05 * k); else x.v.playbackRate = Math.abs(d) < .02 ? k : k * (1 - Math.max(-.25, Math.min(.25, d * 2))); }
    if (can) ve(); theoDoi(ds);
  }
  function theoDoi(ds) { // máy không kịp thì tự hạ mức
    const n = performance.now(), rot = ds.reduce((s, [c]) => { const q = o.get(noiTiep().get(c.id))?.v.getVideoPlaybackQuality(); return s + (q?.droppedVideoFrames || 0); }, 0);
    if (!do_ || document.hidden || rot < do_.rot || n - do_.cuoi > 1000) do_ = { luc: n, vong: 0, rot, cuoi: n }; do_.vong++; do_.cuoi = n;
    if (n - do_.luc > 2000) { const nhip = do_.vong / (n - do_.luc) * 1000, mat = (rot - do_.rot) / ((n - do_.luc) / 1000); tocMay = nhip; do_ = null; if (nhip < 22 || mat > 12) bao.tut(); }
  }
  const henXep = setInterval(() => chay && xepTieng(), 200);
  const anDi = () => document.hidden && API.dung(); document.addEventListener("visibilitychange", anDi); // thu nhỏ cửa sổ thì trình duyệt ngừng vẽ, nên dừng luôn cả tiếng
  function xepTieng() { tieng.xep(B(), c => lay().duong(c, "tieng"), lay().rieng); }
  const API = {
    lopAm: () => tieng.datLop(B(), lay().rieng || new Set()), dinh: () => tieng.dinh(),
    get f() { return F; }, get chay() { return chay; }, get toc() { return tocMay; }, get soKhung() { return soKhung; }, may: () => { const e = G.g.getExtension("WEBGL_debug_renderer_info"); return e ? G.g.getParameter(e.UNMASKED_RENDERER_WEBGL) : ""; },
    async phat() { if (chay || !cuoi()) return; if (F >= cuoi() - 1) F = 0; chay = true; lanNet++; co(); tieng.datLop(B(), lay().rieng || new Set()); do_ = null; goc = { t: F / fps(), f: F, luc: performance.now() }; bao.doi(true);
      try { await Promise.race([tieng.bat(F / fps()), xemTre(600)]); } catch { /* máy không có loa thì hình tự chạy theo đồng hồ */ } if (!chay) return tieng.dung(); goc.luc = performance.now(); xepTieng(); raf = requestAnimationFrame(vong); },
    dung() { if (!chay) return; chay = false; cancelAnimationFrame(raf); tieng.dung(); for (const x of o.values()) { x.v.pause(); x.v.playbackRate = 1; } bao.doi(false); tua(); lamNet(); },
    toi(f) { const p = chay; if (p) API.dung(); F = Math.max(0, Math.min(Math.max(0, cuoi() - 1), Math.round(f))); bao.nhip(F); if (p) API.phat(); else { co(); tua(); lamNet(); } },
    lai() { const p = chay; if (F >= cuoi()) F = Math.max(0, cuoi() - 1); if (p) { API.dung(); API.phat(); } else { co(); tua() || setTimeout(() => song && !chay && tua(), 300); lamNet(); } dichSan(); }, // bản dựng hoặc bản nhẹ vừa đổi
    dat(m) { caoNay = XEM_CAO[m]; if (!chay) co(); API.lai(); }, muc: v => tieng.datMuc(v),
    thu() { const t = performance.now(), px = new Uint8Array(4), a = G.tex(); let n = 0; do { for (let i = 0; i < 4; i++) G.ve(a, 16, 9, .5); G.g.readPixels(0, 0, 1, 1, G.g.RGBA, G.g.UNSIGNED_BYTE, px); n++; } while (performance.now() - t < 150); G.g.deleteTexture(a); return (performance.now() - t) / n; },
    diem(x, y) { ve(); const p = new Uint8Array(4); G.g.readPixels(Math.round(x * cv.width), Math.round((1 - y) * cv.height) - 1, 1, 1, G.g.RGBA, G.g.UNSIGNED_BYTE, p); return [...p.slice(0, 3)]; },
    phong() { phongLan++; if (!chay) ve(); }, oChu: id => chuTex.get(id)?.o, // phông vừa nạp xong thì vẽ lại chữ; ô chữ của clip
    mau(cv2, ve2) { ve(); const { width: w, height: h } = cv; cv2.width = Math.round(120 * w / h); cv2.height = 120; cv2.getContext("2d").drawImage(cv, 0, 0, cv2.width, 120); }, // hình thu nhỏ của khung đang xem
    dong() { song = chay = false; clearTimeout(henDich); document.removeEventListener("visibilitychange", anDi); cancelAnimationFrame(raf); clearInterval(henXep); clearTimeout(henNet); tieng.dong(); for (const k of [...o.keys()]) bo(k); ranh = []; G.g.getExtension("WEBGL_lose_context")?.loseContext(); } };
  return API;
}
