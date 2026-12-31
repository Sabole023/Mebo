"use strict";
// Học hiệu ứng từ link: hỏi link, AI viết công thức, thử có chạy và có nhẹ không, cho xem mẫu rồi mới nhận.

async function hhNap(ten) { const ds = await goi("hieu_ung_rieng", { ten }); if (ds) huThem(ds); return ds; } // phải xong trước khi mở bản dựng, để tên hiệu ứng riêng không bị coi là lạ
function hhThu(x) { // "" là dùng được, còn lại là câu báo cho AI sửa
  if (x.loi) return x.loi; const kho = x.loai === "n" ? HU_CHUYEN : HU_FX, co = kho[x.ma]; const W = 960, H = 540, cv = h("canvas"); cv.width = W; cv.height = H;
  const g = cv.getContext("webgl2", { antialias: false, depth: false }), V = g && hvGl(g); if (!V) return "Máy này chưa vẽ được WebGL"; const M = huGl(g, V); M.co(W, H, [1920, 1080]);
  const anh = i => { const c = h("canvas"); c.width = 320; c.height = 180; const d = c.getContext("2d"), G = d.createLinearGradient(0, 0, 320, 180); G.addColorStop(0, i ? "#205080" : "#c06030"); G.addColorStop(1, i ? "#a0d0b0" : "#402050"); d.fillStyle = G; d.fillRect(0, 0, 320, 180); d.fillStyle = "#fff"; d.fillRect(60 + 90 * i, 40, 50, 90); d.fillStyle = "#111"; d.fillRect(200 - 80 * i, 70, 60, 40);
    const t = g.createTexture(); g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, t); V.kieu(g.TEXTURE_2D); g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, c); return t; };
  const hai = [anh(0), anh(1)], nguon = i => M.ve(() => V.ve(hai[i], 320, 180, W, H, { s: hvTai({}, 0) }), false), doc = () => { const b = new Uint8Array(W * H * 4); g.readPixels(0, 0, W, H, g.RGBA, g.UNSIGNED_BYTE, b); return b; };
  const lech = (a, b) => { let s = 0, n = 0; for (let i = 0; i < a.length; i += 404) { s += Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]); n += 3; } return s / n; };
  const mot = (k, v, t) => { const A = nguon(0); let r; if (x.loai === "n") { const B = nguon(1); r = M.chuyen(k, A, B, t); M.tra(A); M.tra(B); } else r = M.fx(A, k ? [{ k, toc: 1, v }] : [], t); M.vao(r); const b = doc(); M.tra(r); return b; }, goc = i => { const A = nguon(i); M.vao(A); const b = doc(); M.tra(A); return b; };
  const gio = k => { mot(k, 1, .5); const ds = []; for (let i = 0; i < 7; i++) { const t0 = performance.now(); mot(k, 1, .1 + i * .13); ds.push(performance.now() - t0); } return ds.sort((a, b) => a - b)[3]; };
  try {
    huThem([x]); if (!kho[x.ma]) return "Công thức không đạt kiểm tra an toàn"; const l = M.loi(x.ma, x.loai === "n" ? "ch" : "fx"); if (l) return "Không dịch được: " + l.slice(0, 400);
    const a = goc(0), b = goc(1);
    if (x.loai === "n") { if (lech(mot(x.ma, 1, 0), a) > 5) return "p=0 chưa ra đúng A(u)"; if (lech(mot(x.ma, 1, 1), b) > 5) return "p=1 chưa ra đúng B(u)"; const m = mot(x.ma, 1, .5); if (lech(m, a) < 1 || lech(m, b) < 1) return "Giữa chừng chưa thấy chuyển cảnh, p=0.5 phải khác cả A lẫn B"; }
    else { if (lech(mot(x.ma, .001, .6), a) > 5) return "a gần 0 phải ra đúng hình gốc"; const d = [.05, .4, .9, 1.7].map(t => mot(x.ma, 1, t)); if (d.every(y => lech(y, a) < .8)) return "a=1 mà hình gần như không đổi"; if (d.every(y => y.reduce((s, v, i) => i % 4 < 3 ? s + v : s, 0) < W * H * 6)) return "Hình ra gần như đen hết"; }
    const nen = gio(x.loai === "n" ? "mo_net" : "mo"), nay = gio(x.ma); if (nay > Math.max(9, nen * 3)) return `Quá nặng: mất ${nay.toFixed(1)} ms mỗi khung, cần dưới ${Math.max(9, nen * 3).toFixed(1)} ms. Giảm số lần đọc hình`;
    return g.getError() ? "Máy vẽ báo lỗi khi chạy" : "";
  } finally { if (!co) delete kho[x.ma]; g.getExtension("WEBGL_lose_context")?.loseContext(); }
}
async function hhHoc(loai, cu = {}) {
  if (!tdDuoc()) return bao("AI đang làm việc nên chỉ xem được"); const T = TD, ten = loai === "n" ? "chuyển cảnh" : "hiệu ứng";
  const link = h("input", { type: "text", inputmode: "url", value: cu.link || "", placeholder: "https://", "aria-label": "Link" }), ta = h("textarea", { rows: "3", maxlength: "600", placeholder: "Ví dụ: hình xoắn lại như bị hút vào giữa rồi bung ra", "aria-label": "Tả hiệu ứng" }); ta.value = cu.ta || "";
  const v = await hop(`Học ${ten} từ link`, h("div", { class: "hh-o" }, h("label", {}, "Link", link), h("label", {}, h("span", {}, "Bạn thích gì ở nó? ", hoi("AI chỉ đọc được chữ trên trang, không xem được video. Trang ít chữ thì lời tả của bạn quyết định kết quả.")), ta), h("p", { class: "mo" }, "Tốn một ít hạn mức AI. Không tải hay cài gì từ trang.")), ["Hủy", null], ["Học", "hoc", "chinh"]);
  if (!v || TD !== T) return; const o = { link: link.value, ta: ta.value }; if (!o.link.trim() && !o.ta.trim()) { bao("Dán link, hoặc tả hiệu ứng bạn muốn"); return hhHoc(loai, o); }
  let huy = false, x = null, loi = ""; const chu = h("p", { role: "status" }, "AI đang đọc trang và viết công thức"), cho = hop(`Học ${ten} từ link`, h("div", { class: "hh-cho" }, h("span", { class: "kb-cho" }, h("i", {}), h("i", {}), h("i", {})), chu), ["Dừng", "dung"]).then(r => { if (r !== "xong") { huy = true; goi("dung_hoc"); } });
  for (let i = 0; i < 3 && !huy; i++) { // hỏng thì đưa đúng lỗi của máy cho AI sửa, nhiều nhất hai lần
    try { x = await goiThang("hoc_hieu_ung", { ten: T.ten, link: o.link, mo_ta: o.ta, loai, cu: loi ? x.ct : "", loi }); } catch (e) { if (!huy) { $("#hop").close(); bao(e.message, true); } return; }
    if (huy) return; chu.textContent = "Đang chạy thử"; await new Promise(r => setTimeout(r, 60)); loi = hhThu(x); if (!loi) break; chu.textContent = "Chưa đạt, AI đang sửa";
  }
  if (huy || TD !== T) return; if (loi) { $("#hop").close(); const l = await hop("Chưa học được", h("p", {}, "AI đã sửa hai lần mà công thức vẫn chưa chạy tốt. Tả rõ hơn hoặc thử link khác."), ["Đóng", null], ["Thử lại", "lai", "chinh"]); return l && hhHoc(loai, o); }
  huThem([x]); tpHinhMau(); const cv = h("canvas", { class: "hh-mau" }); cv.width = TP_CO[0]; cv.height = TP_CO[1]; let chay = true; const t0 = performance.now(), ve = () => { if (!chay || TD !== T) return; tpVeMau(loai, x.ma, cv, (performance.now() - t0) / 1000 % 4); requestAnimationFrame(ve); }; requestAnimationFrame(ve);
  const oTen = h("input", { type: "text", value: x.ten, maxlength: "30", "aria-label": "Tên" }); $("#hop").close(); const n = await hop("Xem thử", h("div", { class: "hh-o" }, cv, h("label", {}, "Tên", oTen), x.ghi_chu && h("p", { class: "mo" }, x.ghi_chu)), ["Bỏ", null], ["Làm lại", "lai"], ["Nhận", "nhan", "chinh"]); chay = false;
  if (n !== "nhan") { delete (loai === "n" ? HU_CHUYEN : HU_FX)[x.ma]; return n === "lai" ? hhHoc(loai, o) : undefined; }
  x.ten = oTen.value.trim() || x.ten; if (await goi("nhan_hieu_ung", { ten: T.ten, x }) === undefined) return; huThem([x]); if (TD === T) { TD.tab = loai; veKhoDung(); } bao(`Đã thêm ${x.ten} vào nhóm Của tôi`);
}
async function hhBo(loai, ma) { const kho = loai === "n" ? HU_CHUYEN : HU_FX; if (!await hop("Bỏ khỏi Của tôi?", h("p", {}, `“${kho[ma][0]}” sẽ không còn trong kho cho phim mới. Phim đã dùng vẫn giữ.`), ["Hủy", null], ["Bỏ", true, "chinh"])) return; if (await goi("bo_hieu_ung", { ten: TD.ten, ma }) !== undefined) await hhNap(TD.ten); veKhoDung(); }
