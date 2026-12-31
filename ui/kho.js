"use strict";
// Tab Phân loại: lướt, sắp xếp, chọn clip; bên dưới có tab âm thanh. Bấm là chọn ngay, app gửi cho AI ở lần duyệt kế tiếp.

const KHO = { ten: null, tab: "v", loc: "tat", neo: null, roll: null, danh: null, giu: new Set(), lan: 0, hang: Promise.resolve(), song: {}, phat: null };
const KIEU_AM = { mic: "Thu rời", music: "Music", sfx: "Soundfx", amb: "Ambience", other: "Others" };
const TICH = "M5 12.5l4.5 4.5L19 7";
const XEP = { v: [["canh", "Theo kịch bản"], ["ten", "Tên"], ["ngay", "Ngày quay"], ["giay", "Độ dài"], ["nhom", "Nhóm AI xếp"]], a: [["kieu", "Loại"], ["ten", "Tên"], ["ngay", "Ngày ghi"], ["giay", "Độ dài"]] };
const ROLL = { a: "A-roll", b: "B-roll", c: "C-roll" };
const CHIEU = { canh: ["Đầu đến cuối", "Cuối về đầu"], ten: ["A đến Z", "Z đến A"], ngay: ["Cũ trước", "Mới trước"], giay: ["Ngắn trước", "Dài trước"], nhom: ["Dùng trước", "Loại trước"], kieu: ["Thu rời trước", "Others trước"] };
const KIEU_XEM = { ds: ["Danh sách", "M4 6h16M4 12h16M4 18h16"], nho: ["Lưới nhỏ", "M4 4h4v4H4zM10 4h4v4h-4zM16 4h4v4h-4zM4 10h4v4H4zM10 10h4v4h-4zM16 10h4v4h-4zM4 16h4v4H4zM10 16h4v4h-4zM16 16h4v4h-4z"],
  vua: ["Ảnh vừa", "M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"], lon: ["Ảnh lớn", "M4 5h16v14H4z"] };

const loaiKho = (t = KHO.tab) => D.canh.filter(c => (c.loai === "tieng") === (t === "a"));
const cachXem = () => CH.cd.kho[KHO.tab];
const dangLoc = () => locKho(loaiKho(), KHO.loc, [...KHO.giu]).filter(c => KHO.tab === "a" || !KHO.roll || c.roll === KHO.roll);
const dsKho = () => xepKho(dangLoc(), cachXem().xep, cachXem().nguoc, D.canh_kb.map(c => c.ma));
const canhThieu = () => { const co = new Set(D.canh.map(c => c.ma)); return D.canh_kb.filter(c => !co.has(c.ma) && !c.phu); };
const soDoi = () => D.canh.filter(c => c.tay && c.chon !== c.ai).length;
const demChon = t => loaiKho(t).filter(c => c.chon).length;
const tomKho = () => [demChon("v") + " video", loaiKho("a").length > 0 && demChon("a") + " âm thanh"].filter(Boolean).join(", ");
const loiDoi = () => !D.doi_kho ? "Đã tới bước dựng nên ở đây chỉ xem. Muốn thay clip thì ghi chú trên bản dựng." : soDoi() ? `Bạn đã đổi ${soDoi()} file so với AI` : D.canh.some(c => c.chon === null) ? "AI chưa xếp xong, bạn chọn trước cũng được" : "Đúng như AI đề xuất";

function datXem(moi) { // nhớ cho lần sau, trên máy này
  CH.cd.kho = { ...CH.cd.kho, [KHO.tab]: { ...cachXem(), ...moi } };
  goi("dat_xem_kho", { kho: CH.cd.kho }); veLaiKho();
}
const veLaiKho = () => { khoa.kho = khoa.chon = null; veDuAn(); };
function nutLoc(lop) {
  const ds = loaiKho(), so_ = k => ds.filter(LOC_KHO[k]).length;
  if (KHO.loc === "chua" && !so_("chua")) KHO.loc = "tat";
  return [["tat", "Tất cả"], ["chon", "Đã chọn"], ["khong", "Không chọn"], ["chua", "Chưa xếp"]].filter(([k]) => k !== "chua" || so_(k)).map(([k, chu]) =>
    h("button", { type: "button", class: lop, "aria-pressed": String(k === KHO.loc), onclick: () => { KHO.loc = k; KHO.giu.clear(); KHO.neo = null; veLaiKho(); } }, h("span", {}, chu), h("b", { class: "so" }, String(so_(k)))));
}

// Khung chỉ dựng một lần; thanh trên, danh sách và tab vẽ lại khi có đổi
function khungKho(coLoc = false) {
  if (KHO.ten !== D.ten) { Object.assign(KHO, { ten: D.ten, tab: "v", loc: "tat", neo: null, roll: null, danh: null, song: {} }); KHO.giu.clear(); ngungNghe(); }
  khoa.kho = khoa.chon = null;
  return h("div", { id: "kho", "data-loc": coLoc ? "1" : null }, h("div", { class: "k-thanh" }), h("div", { class: "k-ds", onclick: bamKho, onkeydown: phimKho, onkeyup: e => { if (e.key === " " && e.target.matches(".k-bam")) e.preventDefault(); }, onpointermove: luotKho, onpointerout: thoiLuot }), h("div", { class: "k-tab" }));
}
function capNhatKho() {
  if (!$("#kho")) return;
  neuDoi("kho", [D.doi_kho, D.doi_ma, D.canh_kb, KHO.tab, D.canh.map(({ chon, tay, kieu, lon, ...c }) => c), cachXem().xep === "kieu" && D.canh.map(c => c.kieu)], veKho);
  neuDoi("chon", D.canh.map(c => [c.chon, c.tay, c.kieu, c.lon]), vaKho);
}
function veKho() {
  const x = cachXem(), t = KHO.tab, ds = dsKho(), e = $("#kho .k-ds"), cu = e.scrollTop, focus = document.activeElement?.closest?.(".k-the")?.dataset.id;
  if (KHO.danh && (!D.doi_ma || t === "a")) KHO.danh = null;
  if (KHO.danh) veDatMa(); else thay($("#kho .k-thanh"), $("#kho").dataset.loc && h("div", { class: "k-loc" }, nutLoc("")),
    h("select", { "aria-label": "Sắp xếp theo", title: "Sắp xếp theo", onchange: ev => datXem({ xep: ev.target.value, nguoc: false }) }, XEP[t].map(([k, chu]) => h("option", { value: k, selected: k === x.xep }, chu))),
    h("button", { type: "button", title: "Đảo thứ tự", onclick: () => datXem({ nguoc: !x.nguoc }) }, CHIEU[x.xep][+x.nguoc]),
    t === "v" && loaiKho().some(c => c.roll) && h("div", { class: "k-roll-loc", role: "group", "aria-label": "Loại cảnh" }, Object.entries(ROLL).map(([k, chu]) =>
      h("button", { type: "button", "aria-pressed": String(k === KHO.roll), onclick: () => { KHO.roll = KHO.roll === k ? null : k; KHO.neo = null; KHO.giu.clear(); veLaiKho(); } }, h("i", { class: "k-roll r-" + k }), h("span", {}, chu), h("b", { class: "so" }, String(loaiKho().filter(c => c.roll === k).length))))),
    t === "v" && D.doi_ma && h("button", { type: "button", title: "Đặt mã cảnh và loại A/B/C cho một hay nhiều clip", onclick: () => batDat() }, "Đặt mã"),
    D.doi_kho && h("button", { type: "button", id: "k-het", onclick: () => { const d = dsKho(), v = !d.every(c => c.chon); doiKho(d.filter(c => c.chon !== v), { chon: v }); } }),
    h("div", { class: "k-xem", role: "group", "aria-label": "Kiểu xem" }, Object.entries(KIEU_XEM).filter(([k]) => t === "v" || k === "ds" || k === "vua").map(([k, [chu, d]]) => { const ten = t === "a" && k === "vua" ? "Thẻ sóng tiếng" : chu;
      return h("button", { type: "button", title: ten, "aria-label": ten, "aria-pressed": String(k === x.xem), onclick: () => datXem({ xem: k }) }, hinh(d)); })));
  e.className = `k-ds k-${t === "a" ? "am-" + x.xem : x.xem === "ds" ? "hang" : x.xem}`;
  const trong = !loaiKho().length ? (t === "a" ? "Source không có file âm thanh rời. Tiếng trong video thì nghe ở tab Video." : "Source không có video.") : "Không có gì ở đây.";
  const theoCanh = t === "v" && x.xep === "canh" && D.canh_kb.length > 0;
  if (theoCanh && (ds.length || (KHO.loc === "tat" && !KHO.roll))) thay(e, ...khoiCanh(ds, x.nguoc));
  else if (!ds.length) thay(e, h("p", { class: "mo" }, trong));
  else if (t === "a" && x.xep === "kieu") thay(e, Object.keys(KIEU_AM).map(k => [k, ds.filter(c => c.kieu === k)]).sort((a, b) => x.nguoc ? -1 : 0).filter(([, d]) => d.length).map(([k, d]) => [h("h2", { class: "k-loai" }, KIEU_AM[k], h("span", { class: "so" }, String(d.length))), d.map(theAm)]));
  else thay(e, ds.map(t === "a" ? theAm : theVideo));
  thay($("#kho .k-tab"), [["v", "Video"], ["a", "Âm thanh"]].map(([k, chu]) => h("button", { type: "button", "aria-pressed": String(k === t), onclick: () => { if (k === KHO.tab) return; KHO.tab = k; KHO.loc = "tat"; KHO.neo = null; KHO.giu.clear(); ngungNghe(); veLaiKho(); $("#kho .k-ds").scrollTop = 0; } }, chu, h("span", { class: "so" }, String(loaiKho(k).length)))));
  e.scrollTop = cu; khoa.chon = null;
  if (focus) $(`.k-the[data-id="${focus}"] .k-bam`)?.focus({ preventScroll: true });
  if (t === "a" && loaiKho().some(c => !KHO.song[c.id])) taiSong();
  if (t === "v" && x.xem === "lon" && ds.some(c => c.anh && !c.lon)) goi("anh_lon", { ten: D.ten });
}
// Mỗi cảnh một khối, đúng thứ tự kịch bản; cảnh chưa quay vẫn hiện để biết còn thiếu
function khoiCanh(ds, nguoc) {
  const het = KHO.loc === "tat" && !KHO.roll, dau = (ma, ten, chu, lop = "", mic = []) => h("h2", { class: "k-loai k-canh " + lop }, ma && h("b", {}, ma), ten && h("em", {}, ten), h("span", {}, chu), mic.map(nutMic));
  const kb = (nguoc ? [...D.canh_kb].reverse() : D.canh_kb).map(k => { const c = ds.filter(x => x.ma === k.ma), n = D.canh.filter(x => x.ma === k.ma).length;
    const mic = D.canh.filter(x => x.canh?.includes(k.ma)); return c.length ? [dau(k.ma, k.ten, n > 1 ? `${n} bản quay` : "", "", mic), c.map(theVideo)] : het && !n && dau(k.ma, k.ten, k.phu ? "Nằm trong clip khác" : "Chưa có clip", k.phu ? "" : "thieu"); });
  const ngoai = ds.filter(c => !c.ma); return [kb, ngoai.length > 0 && [dau("", "Ngoài kịch bản", `${ngoai.length} clip`), ngoai.map(theVideo)]];
}
// Tiếng thu rời của cảnh: bấm là sang tab Âm thanh, đúng file đó
const nutMic = c => h("button", { type: "button", class: "k-mic", title: `Tiếng thu rời của cảnh này: ${c.file}`, onclick: e => { e.stopPropagation(); KHO.tab = "a"; KHO.loc = "tat"; KHO.neo = null; KHO.giu.clear(); veLaiKho(); const t = $(`.k-the[data-id="${c.id}"]`); t?.scrollIntoView({ block: "center" }); $(".k-bam", t)?.focus({ preventScroll: true }); } }, hinh(VE.mic), h("span", {}, c.ten));
// ---------- Đặt mã cảnh: đánh dấu riêng, không lẫn với dấu tích chọn vào phim ----------
function batDat(id) { KHO.danh = new Set(id ? [id] : []); KHO.neo = id || null; veLaiKho(); $("#k-ma")?.select(); }
const dangDanh = () => D.canh.filter(c => KHO.danh?.has(c.id));
function veDatMa() {
  const ds = dangDanh(), mot = ds.length === 1 ? ds[0] : null, cu = $("#k-ma"), co = $(".k-dat")?.dataset.cho === [...KHO.danh].join();
  const o = h("input", { id: "k-ma", type: "text", maxLength: 20, autocomplete: "off", placeholder: "A5", "aria-label": "Mã cảnh", value: co && cu ? cu.value : mot?.ma_day || "", disabled: !ds.length });
  const gui = async ma => { const ids = ds.map(c => c.id); KHO.lan++; await KHO.hang; if (await goi("dat_ma", { ten: D.ten, ids, ma }) === undefined) return; KHO.danh?.clear(); KHO.lan++; await taiDuAn(); veLaiKho(); };
  const them = mot && D.canh.filter(c => c.ma === mot.ma && c.ma).length > 1 && mot.ma_day !== mot.ma;
  thay($("#kho .k-thanh"), h("form", { class: "k-dat", "data-cho": [...KHO.danh].join(), onsubmit: e => { e.preventDefault(); if (ds.length) gui(o.value); } },
    h("b", {}, ds.length ? `${ds.length} clip` : "Bấm các clip cần đặt mã"), o, h("button", { class: "chinh", disabled: !ds.length }, "Đặt mã"),
    hoi("Gõ A5 thì clip thành một bản quay của cảnh A5. Nhiều clip cùng mã thì Mebo tự thêm .1, .2 theo giờ quay. Để trống là đưa ra ngoài kịch bản.", "Đặt mã cảnh"),
    them && nut("Làm bản gốc", () => gui(mot.ma + (D.canh_kb.some(c => /\.\d+$/.test(c.ma)) ? "-0" : ".0"))),
    ds.length > 0 && h("div", { class: "k-roll-loc" }, Object.entries(ROLL).map(([k, chu]) => h("button", { type: "button", "aria-pressed": String(ds.every(c => c.roll === k)), onclick: () => { doiKho(ds, { roll: k }); veDatMa(); } }, h("i", { class: "k-roll r-" + k }), h("span", {}, chu)))),
    nut("Xong", () => { KHO.danh = null; veLaiKho(); }, "k-xong")));
}
const daiChu = c => c.giay ? phut(Math.max(1, c.giay)) : "";
const ngayChu = s => { const m = /^(\d{4})-(\d\d)-(\d\d)/.exec(s); return m ? `${+m[3]}/${+m[2]}/${m[1]}` : ""; };
const NHAN_NHOM = { du_phong: "dự phòng", loai: "loại" };
const lyDo = c => c.ly_do || (c.nhom === "du_phong" || c.nhom === "loai" ? NHAN_NHOM[c.nhom] : "");
const giaiClip = c => [`${c.noi}/${c.file}`, ngayChu(c.ngay), c.ma_phu?.length && `Có cả cảnh ${c.ma_phu.join(", ")}`, NHAN_NHOM[c.nhom] && `AI xếp ${NHAN_NHOM[c.nhom]}`, c.ly_do].filter(Boolean).join("\n");
function theVideo(c) {
  const ds = cachXem().xem === "ds", k = h("i", { class: "k-khung" });
  if (c.ti_le && c.ti_le < 16 / 9) k.classList.add("doc"); if (c.ti_le) k.style.aspectRatio = String(c.ti_le);
  datKhung(k, c);
  const roll = [c.roll && h("small", { class: "k-roll r-" + c.roll }, ROLL[c.roll]), c.thu_roi?.length > 0 && h("small", { class: "k-co-mic", title: "Có tiếng thu rời khớp với clip này" }, hinh(VE.mic))].filter(Boolean);
  return h("div", { class: "k-the" + (c.ma ? " co-ma" : ""), "data-id": c.id }, h("button", { type: "button", class: "k-bam", title: giaiClip(c) },
      h("span", { class: "k-dau" }, hinh(TICH)), h("span", { class: "k-anh" }, c.anh ? k : hinh(VE.phat), !ds && c.giay > 0 && h("small", { class: "k-dai so" }, phut(c.giay)), !ds && (roll.length > 0 || lyDo(c)) && h("span", { class: "k-goc" }, roll, lyDo(c) && h("small", { class: "k-ly" }, lyDo(c))), h("i", { class: "k-vach" })),
      h("span", { class: "k-ten", title: D.doi_ma ? "Bấm để đặt mã cảnh" : null }, c.ma_day && h("b", { class: "k-ma" }, c.ma_day), c.ten), ds && [h("span", {}, roll),h("span", { class: "mo" }, `${c.noi}/${c.file}`), h("span", { class: "mo" }, ngayChu(c.ngay)), h("span", { class: "mo so" }, daiChu(c)), h("span", { class: "mo" }, lyDo(c))]),
    h("button", { type: "button", class: "k-mo", "aria-label": `Xem ${c.ten}`, title: "Xem clip (phím cách)" }, hinh(VE.phat)));
}
// Ảnh quét là lưới 3x3: ô thứ k của clip. Có ảnh lớn thì lúc không lướt sẽ hiện ảnh lớn
function datKhung(k, c, o = null) {
  const lon = o === null && c.lon && cachXem().xem === "lon", p = o ?? 4, anh = lon ? c.lon : c.anh; if (!anh) return;
  if (k.dataset.a !== anh) { k.dataset.a = anh; k.style.backgroundImage = `url("${media(D.ten, anh)}")`; }
  k.style.backgroundSize = lon ? "cover" : "300% 300%"; k.style.backgroundPosition = lon ? "center" : `${p % 3 * 50}% ${Math.floor(p / 3) * 50}%`;
}
const clipO = e => { const t = e.target.closest?.(".k-the"); return t && D?.canh.find(c => c.id === t.dataset.id); };
function luotKho(e) {
  const a = e.target.closest(".k-anh"), c = a && clipO(e); if (!c?.anh || KHO.tab === "a" || cachXem().xem === "ds" || e.pointerType === "touch") return;
  const r = a.getBoundingClientRect(), o = Math.max(0, Math.min(8, Math.floor((e.clientX - r.left) / r.width * 9))); if (a.dataset.o === String(o)) return;
  a.dataset.o = o; datKhung($(".k-khung", a), c, o); $(".k-vach", a).style.width = (o + 1) / 9 * 100 + "%";
}
function thoiLuot(e) { const a = e.target.closest?.(".k-anh"), c = a && clipO(e); if (!c?.anh || !a.dataset.o || a.contains(e.relatedTarget)) return; delete a.dataset.o; datKhung($(".k-khung", a), c); $(".k-vach", a).style.width = ""; }
function theAm(c) {
  return h("div", { class: "k-the k-am", "data-id": c.id }, h("button", { type: "button", class: "k-bam", title: giaiClip(c) }, h("span", { class: "k-dau" }, hinh(TICH)), h("span", { class: "k-ten" }, c.canh?.length > 0 && h("b", { class: "k-ma" }, c.canh.slice(0, 4).join(", ") + (c.canh.length > 4 ? "..." : "")), c.ten, h("small", { class: "mo" }, c.thu_roi?.length ? `Khớp ${c.thu_roi.length} video, ${c.file}` : `${c.noi}/${c.file}`))),
    h("button", { type: "button", class: "k-nghe tron" }), h("div", { class: "k-song", title: "Bấm để nghe từ chỗ này" }), h("span", { class: "mo so" }, daiChu(c)),
    h("select", { "aria-label": `Loại của ${c.ten}`, disabled: !D.doi_kho, onchange: e => doiKho([c], { kieu: e.target.value }) }, Object.entries(KIEU_AM).map(([k, chu]) => h("option", { value: k }, chu))));
}
function vaKho() { // chỉ sửa đúng thứ đã đổi, để bấm chọn không giật và không mất chỗ đang xem
  const co = Object.fromEntries(D.canh.map(c => [c.id, c]));
  for (const t of document.querySelectorAll("#kho .k-the")) {
    const c = co[t.dataset.id], b = $(".k-bam", t); if (!c) continue;
    t.classList.toggle("danh", !!KHO.danh?.has(c.id)); t.classList.toggle("chon", c.chon === true); t.classList.toggle("bo", c.chon === false);
    if (D.doi_kho) b.setAttribute("aria-pressed", String(c.chon === true)); else b.removeAttribute("aria-pressed");
    if (KHO.tab === "a") { $("select", t).value = c.kieu; veSongKho(t, c); veNgheKho(t, c); } else { const a = $(".k-anh", t), k = $(".k-khung", t); if (k && !a.dataset.o) datKhung(k, c); }
  }
  const n = $("#k-het"), ds = n && dsKho(); if (n) { n.textContent = ds.length && ds.every(c => c.chon) ? "Bỏ chọn hết" : "Chọn hết"; n.disabled = !ds.length; }
  const l = $("#kho .k-loc"); if (l) thay(l, nutLoc(""));
}

// ---------- Bấm chọn ----------
function bamKho(e) {
  const c = clipO(e); if (!c) return;
  if (e.target.closest(".k-mo")) return moClip(c.id);
  if (e.target.closest(".k-nghe")) return ngheAm(c);
  const s = e.target.closest(".k-song"); if (s) { const r = s.getBoundingClientRect(); return ngheAm(c, (e.clientX - r.left) / r.width); }
  if (!e.target.closest(".k-bam")) return;
  if (KHO.danh || (D.doi_ma && KHO.tab === "v" && e.target.closest(".k-ten"))) {
    if (!KHO.danh) return batDat(c.id);
    const ds = dsKho(), i = ds.indexOf(c), n = ds.findIndex(x => x.id === KHO.neo);
    if (e.shiftKey && n >= 0) for (const x of ds.slice(Math.min(i, n), Math.max(i, n) + 1)) KHO.danh.add(x.id); else if (!KHO.danh.delete(c.id)) KHO.danh.add(c.id);
    KHO.neo = c.id; khoa.chon = null; veDatMa(); return capNhatKho();
  }
  if (!D.doi_kho) return KHO.tab === "a" ? ngheAm(c) : moClip(c.id);
  const ds = dsKho(), i = ds.indexOf(c), n = ds.findIndex(x => x.id === KHO.neo);
  if (e.shiftKey && n >= 0) { const v = ds[n].chon === true; return doiKho(ds.slice(Math.min(i, n), Math.max(i, n) + 1).filter(x => x.chon !== v), { chon: v }); }
  KHO.neo = c.id; doiKho([c], { chon: c.chon !== true });
}
function doiKho(ds, doi) {
  const ma = new Set(ds.map(c => c.id)); ds = D.canh.filter(c => ma.has(c.id)); // thẻ có thể vẽ từ lần tải trước, phải sửa đúng dữ liệu đang dùng
  if (!ds.length || !D.doi_kho) return;
  const ten = D.ten;
  for (const c of ds) { KHO.giu.add(c.id); Object.assign(c, doi); if ("chon" in doi) c.tay = c.chon !== c.ai; }
  KHO.lan++; // lần tải dự án đang dở không còn đúng nữa
  KHO.hang = KHO.hang.then(() => goiThang("chon", { ten, doi: Object.fromEntries(ds.map(c => [c.id, doi])) })).catch(e => { bao(e.message, true); KHO.lan++; setTimeout(taiDuAn); });
  veDuAn();
}
function phimKho(e) {
  if (!e.target.matches(".k-bam")) return;
  const t = [...document.querySelectorAll("#kho .k-the")], i = t.indexOf(e.target.closest(".k-the")), c = clipO(e);
  if (e.key === " ") { e.preventDefault(); return e.repeat ? undefined : KHO.tab === "a" ? ngheAm(c) : moClip(c.id); }
  const tren = t[i].offsetTop, cot = Math.max(1, t.filter(x => x.offsetTop === tren).length), d = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -cot, ArrowDown: cot }[e.key];
  if (d) { e.preventDefault(); const b = t[i + d] && $(".k-bam", t[i + d]); b?.focus(); }
}

// ---------- Xem clip ----------
async function moClip(id) {
  const d = $("#xem-clip"), c = D.canh.find(x => x.id === id), ten = D.ten; if (!c) return;
  const ds = dsKho(), i = ds.findIndex(x => x.id === id), sang = n => ds[i + n] && moClip(ds[i + n].id);
  const san = h("div", { class: "xc-san" }, c.anh && h("img", { src: media(ten, c.anh), alt: "9 khung hình của clip" }), h("p", { class: "nhan-m trai" }, "Đang mở clip..."));
  const chon = h("button", { type: "button", id: "xc-chon", onclick: () => { doiKho([c], { chon: nay().chon !== true }); nhan(); } }), nay = () => D.canh.find(x => x.id === id) || c, nhan = () => { const c = nay(); chon.textContent = c.chon ? "Đã chọn" : "Chọn"; chon.className = c.chon ? "chinh" : ""; chon.setAttribute("aria-pressed", String(!!c.chon)); };
  nhan(); KHO.xem = id; ngungNghe();
  thay(d, san, h("div", { class: "xc-duoi" }, h("div", {}, h("b", {}, [c.ma_day, c.ten].filter(Boolean).join("  ")), h("small", { class: "mo" }, [`${c.noi}/${c.file}`, c.giay && phut(c.giay), lyDo(c)].filter(Boolean).join(", "))),
    h("button", { type: "button", disabled: i <= 0, onclick: () => sang(-1) }, "Trước"), h("button", { type: "button", disabled: i < 0 || i >= ds.length - 1, onclick: () => sang(1) }, "Sau"), D.doi_kho && chon, h("button", { type: "button", onclick: () => d.close() }, "Đóng")));
  d.onclose = () => { KHO.xem = null; thay(d); $(`.k-the[data-id="${id}"] .k-bam`)?.focus(); };
  d.onkeydown = e => { const n = { ArrowLeft: -1, ArrowRight: 1 }[e.key], v = $("video", d); if (n) { e.preventDefault(); sang(n); } else if (e.key === " " && v && !e.target.matches("button")) { e.preventDefault(); v.paused ? v.play() : v.pause(); } };
  if (!d.open) d.showModal(); d.tabIndex = -1; d.focus();
  try {
    const p = await goiThang("xem_clip", { ten, id });
    if (KHO.xem === id && san.isConnected) { const v = h("video", { src: media(ten, p), controls: true, autoplay: true, tabIndex: -1 }); thay(san, v); v.play().catch(() => {}); }
  } catch (e) { if (KHO.xem === id && san.isConnected) $("p", san).textContent = e.message; } // đã sang clip khác thì thôi
}

// ---------- Nghe ----------
async function taiSong() {
  const ten = D.ten; if (KHO.dangSong === ten) return; KHO.dangSong = ten;
  const s = await goiThang("song_kho", { ten }).catch(() => null); KHO.dangSong = null;
  if (s && D?.ten === ten && KHO.ten === ten) { KHO.song = { ...Object.fromEntries(loaiKho("a").map(c => [c.id, []])), ...s }; khoa.chon = null; capNhatKho(); }
}
function veSongKho(t, c) {
  const o = $(".k-song", t), s = KHO.song[c.id]; if (o.dataset.co || !s) return; o.dataset.co = "1";
  if (!s.length) return thay(o, h("small", { class: "mo" }, "Không đọc được"));
  const v = document.createElementNS(SVG, "svg"), p = v.appendChild(document.createElementNS(SVG, "path")); v.setAttribute("viewBox", `0 0 ${s.length} 100`); v.setAttribute("preserveAspectRatio", "none"); v.setAttribute("aria-hidden", "true");
  p.setAttribute("d", s.map((x, i) => `M${i + .5} ${50 - Math.max(2, x / 2)}V${50 + Math.max(2, x / 2)}`).join("")); thay(o, v, h("i", { class: "k-kim", hidden: true }));
}
function veNgheKho(t, c) {
  const p = KHO.phat, dang = p?.id === c.id, chay = dang && (p.cho || !p.a.paused), n = $(".k-nghe", t), nhan = `${chay ? "Dừng" : "Nghe"} ${c.ten}`, k = $(".k-kim", t);
  if (n.ariaLabel !== nhan) { n.ariaLabel = nhan; n.title = chay ? "Dừng" : "Nghe"; thay(n, hinh(chay ? VE.dung : VE.phat)); }
  n.classList.toggle("cho", !!(dang && p.cho)); if (k) { k.hidden = !dang || p.cho; if (dang && p.a?.duration) k.style.left = p.a.currentTime / p.a.duration * 100 + "%"; }
}
const veNgheLai = () => { const p = KHO.phat, t = p && $(`#kho .k-am[data-id="${p.id}"]`), c = p && D?.canh.find(x => x.id === p.id); if (t && c) veNgheKho(t, c); else if (p && !$("#kho")) ngungNghe(); };
function ngungNghe() { const p = KHO.phat; KHO.phat = null; p?.a?.pause(); const t = p && $(`#kho .k-am[data-id="${p.id}"]`), c = p && D?.canh.find(x => x.id === p.id); if (t && c) veNgheKho(t, c); }
async function ngheAm(c, cho = null) {
  const cu = KHO.phat, ten = D.ten;
  if (cu?.id === c.id && cu.a) { if (cho !== null && cu.a.duration) { cu.a.currentTime = cho * cu.a.duration; cu.a.play(); } else cu.a.paused ? cu.a.play() : cu.a.pause(); return; }
  if (cu?.id === c.id) return;
  ngungNghe(); const p = KHO.phat = { id: c.id, cho: true, a: null }; veNgheLai();
  try {
    const f = await goiThang("xem_clip", { ten, id: c.id }); if (KHO.phat !== p) return;
    const a = p.a = new Audio(media(ten, f)); p.cho = false;
    for (const s of ["timeupdate", "play", "pause", "ended"]) a.addEventListener(s, () => KHO.phat === p && veNgheLai());
    a.addEventListener("loadedmetadata", () => { if (cho !== null) a.currentTime = cho * a.duration; }); a.onerror = () => { if (KHO.phat === p) { ngungNghe(); bao("Không phát được file này", true); } };
    await a.play().catch(() => veNgheLai()); // chờ lâu quá thì trình duyệt đòi bấm lại, nút vẫn là Nghe
  } catch (e) { if (KHO.phat === p) { ngungNghe(); bao(e.message, true); } }
}
