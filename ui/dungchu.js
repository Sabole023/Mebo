"use strict";
// Chữ và phụ đề trong màn Tự chỉnh: phông, kiểu, danh sách câu, vạch canh và vùng an toàn.

// ---------- Phông ----------
const TC_NAP = new Map(); // phông đã nạp vào trang, dùng lại cho mọi dự án
async function tcLayPhong() { const T = TD, ds = await goi("phong_chu", { ten: T.ten }); if (!ds || TD !== T) return; T.phong = ds; tcNapHet(); if ("c" === T.tab) veKhoDung(); veTcDung(); }
function tcNap(ten) { // nạp nét thường và nét đậm của một phông
  const f = TD?.phong.find(x => x.ten === ten); if (!f) return Promise.resolve(false); let x = TC_NAP.get(ten); if (x) return x;
  TC_NAP.set(ten, x = Promise.all([["400", f.thuong], ["700", f.dam]].map(async ([weight, ma]) => document.fonts.add(await new FontFace(ten, `url("../font/${ma}")`, { weight }).load()))).then(() => true, () => { TC_NAP.delete(ten); return false; })); return x;
}
function tcNapHet() { const T = TD; if (!T?.phong.length) return; for (const p of new Set(T.S.ban.clip.filter(c => c.chu).flatMap(c => cvCacPhong(cvDoc(c.kieu))))) if (!TC_NAP.has(p)) tcNap(p).then(co => { if (co && TD === T) { T.X.phong(); tdVeKhung(); } }); }

// ---------- Thao tác ----------
const tcKieuMoi = () => tdB().h > tdB().w ? "k:pd_tiktok" : "k:pd_gon", tcPd = () => tdB().clip.filter(dbPd).sort((a, b) => a.dau - b.dau);
const tcVaKieu = (B, ds, doi) => dbLam(B, L => { for (const { id } of ds) { const c = L.lay(id), o = cvDoc(c.kieu), v = cvGhi({ ...o, ...doi(o, c) }); if (v !== c.kieu) { c.kieu = v; L.tay.add(id); } } });
const tcSua = (ten, doi, gop = false, ds = tcDs()) => lamDung(ten, tcVaKieu(tdB(), ds, typeof doi === "function" ? doi : () => doi), gop);
function tcDs() { const ds = tdB().clip.filter(c => c.chu && TD.chon.has(c.id)); return ds.some(dbPd) && TD.pdHet || !ds.length && TD.pd ? tcPd() : ds; } // phụ đề mặc định áp cho cả phim
const tcTheoMau = (k, o) => ({ ...cvDoc("k:" + k), pd: o.pd, gio: o.gio });
function tcThem(k, f, lop) { // k: kiểu có sẵn
  if (CV_MAU[k][1] === "Phụ đề") { if (tcPd().length) { if (tcSua("Đổi kiểu phụ đề", o => tcTheoMau(k, o), false, TD.pdHet || !tcDs().some(dbPd) ? tcPd() : tcDs())) tcMoPd("kieu"); return; } return tcThemCau(f, "k:" + k); }
  const ds = tdB().clip.filter(c => TD.chon.has(c.id)); if (ds.length && !lop && ds.every(c => c.chu && !dbPd(c) && !cvDoc(c.kieu).dh)) { if (tcSua("Đổi kiểu chữ", o => tcTheoMau(k, o), false, ds)) veTcDung(); return; } // đang chọn chữ thì đổi kiểu chữ đó
  const dai = Math.round(3 * tdFps()); if (tpThemLop("Thêm chữ", f, { dai, chu: "Chữ của bạn", kieu: "k:" + k, lop })) { tcToi(tdB().clip.find(c => TD.chon.has(c.id))); const o = $("#td-loi"); o?.focus(); o?.select(); }
}
const tcToi = c => { TD.X.dung(); TD.X.toi(c.dau + Math.min(dbDai(c) - 1, Math.round(.7 * tdFps()))); tdDuoi(); }; // qua đoạn chữ đang hiện dần, để thấy chữ mà sửa
function tcThemCau(f, kieu) { // câu mới ở kim, dừng trước câu kế
  const cu = tcPd(), k = kieu || (cu[0] ? cvGhi({ ...cvDoc(cu[0].kieu), gio: "" }) : tcKieuMoi()); f = Math.round(f); if (cu.some(c => c.dau <= f && dbCuoi(c) > f)) return void bao("Chỗ kim đã có một câu"); const sau = cu.find(c => c.dau > f), dai = Math.min(Math.round(2 * tdFps()), sau ? sau.dau - f : Infinity);
  if (tpThemLop("Thêm câu phụ đề", f, { dai, chu: "Lời thoại", kieu: cvGhi({ ...cvDoc(k), pd: 1 }), lop: cu[0]?.lop })) { TD.tcPd = "cau"; veTcDung(); const o = $(`#td-pd li[data-id="${[...TD.chon][0]}"] textarea`); o?.focus(); o?.select(); }
}
function tcMoPd(the) { TD.chon.clear(); TD.noi = null; TD.lop = null; TD.pd = true; TD.tcPd = the === "kieu" ? "kieu" : "cau"; tdChonDoi(); veTl(); }
function tcLoi(id, chu) { const c = tdB().clip.find(x => x.id === id); chu = chu.replace(/[ \t]+/g, " ").trim(); if (!c || c.chu === chu) return; if (!chu) return lamDung("Xóa câu", dbXoa(tdB(), [id], false)); return lamDung("Sửa lời", dbLam(tdB(), L => { const x = L.lay(id), dem = s => s.split(/\s+/).filter(Boolean).length; if (dbPd(x) && dem(x.chu) !== dem(chu)) dbDatGio(x, null); x.chu = chu; L.tay.add(id); })); }
async function tcDatCa(ds, ten) { // thay toàn bộ phụ đề
  const cu = tcPd(); if (cu.length && !await hop("Thay phụ đề đang có?", h("p", {}, `${cu.length} câu đang có sẽ được thay bằng ${ds.length} câu mới. Hoàn tác được.`), ["Hủy", null], ["Thay", true, "chinh"]) || !TD) return;
  if (lamDung(ten, dbDatPd(tdB(), ds, cu[0]?.kieu || tcKieuMoi()))) { tcMoPd(); bao(`Đã đặt ${tcPd().length} câu phụ đề`); }
}
const TC_FILE = {
  nhap: async () => { const T = TD, ds = await goi("doc_srt", { ten: T.ten }); if (ds?.length && TD === T) tcDatCa(ds, "Nhập phụ đề"); },
  xuat: async () => { const f = await goi("ghi_srt", { ten: TD.ten, dong: tcPd().map(c => [c.dau / tdFps(), dbCuoi(c) / tdFps(), c.chu.replace(/\*/g, "")]) }); if (f) bao(`Đã lưu ${f}`); },
  nghe: async () => { const T = TD, { tep, ...ban } = T.S.ban; if (T.dangNghe) return; T.dangNghe = true; veTcDung(); bao("Đang nghe lời trong phim, bạn cứ chỉnh tiếp"); const ds = await goi("nghe_phu_de", { ten: T.ten, ban: { ...ban, tep: {} } }); T.dangNghe = false; if (TD !== T) return; veTcDung(); if (ds) ds.length ? tcDatCa(ds, "Tạo phụ đề từ lời nói") : bao("Không nghe thấy lời nói nào trong phim"); } };

// ---------- Ô chữ trên màn xem ----------
let tcGiay = null; function tcO(c, s) { const o1 = cvDoc(c.kieu); if (o1.dh) return dhKhung(tdB().w, tdB().h, c.chu, o1, dbDai(c) / tdFps(), s); tcGiay ||= document.createElement("canvas").getContext("2d"); const B = tdB(), L = cvXep(tcGiay, B.w, B.h, c.chu, cvDoc(c.kieu)); return { cx: L.X + s.x * B.w, cy: L.Y + s.y * B.h, w: (L.w + 2 * L.nen + L.px * .3) * s.co, h: (L.h + L.nen) * s.co, goc: s.xoay }; }
function tcDoiLe(c, k, dy) { // kéo phụ đề lên xuống: canh theo mép gần nhất, để câu một dòng hay hai dòng đều ngồi đúng chỗ
  const H = tdB().h, y = Math.min(H, Math.max(0, k.cy + dy)), cot = cvDoc(c.kieu).vt[1], tren = y < H * .4, le = tren ? y - k.h / 2 : H - y - k.h / 2; return { vt: (tren ? "t" : "d") + cot, ley: +Math.min(45, Math.max(0, le / H * 100)).toFixed(1) };
}
function tcVeCanh() { // vạch canh và vùng an toàn
  const san = $(".td-san"); if (!san) return; let e = $("#td-canh"); if (!TD.canh) return void e?.remove(); if (!e) san.append(e = h("div", { id: "td-canh", "aria-hidden": "true" }, h("i", { class: "b1" }), h("i", { class: "b2" }), h("i", { class: "n1" }), h("i", { class: "n2" }), h("i", { class: "an" }, h("span"))));
  const o = tdOPhim(), r = $("#td-hinh").getBoundingClientRect(), B = tdB(), doc = B.h > B.w; Object.assign(e.style, { left: o.x - r.left + "px", top: o.y - r.top + "px", width: B.w * o.k + "px", height: B.h * o.k + "px" }); e.classList.toggle("doc", doc); $("span", e).textContent = doc ? "Ngoài khung này dễ bị nút TikTok, Reels che" : "Vùng an toàn";
}

// ---------- Bảng kiểu chữ ----------
function tcBang(ds, khoa_) {
  if (cvDoc(ds[0].kieu).dh) return ddBang(ds.filter(c => cvDoc(c.kieu).dh), khoa_);
  const c = ds[0], loi = h("textarea", { id: "td-loi", rows: "3", disabled: khoa_, "aria-label": "Nội dung chữ", oninput: e => { const v = e.target.value; v.trim() && lamDung("Sửa chữ", dbSua(tdB(), ds.map(x => x.id), { chu: v }), true); }, onchange: () => { TD.gop = null; veTcDung(); } }); loi.value = c.chu;
  return [h("label", { class: "td-loi" }, loi, h("small", { class: "mo" }, "Bọc *từ* bằng dấu sao để tô màu nhấn")), tcKieu(c, khoa_)];
}
function tcKieu(c, khoa_) {
  const o = cvDoc(c.kieu), ve = () => veTcDung(), dat = (ten, d, gop) => tcSua(ten, d, gop);
  const truot = (chu, k, lo, hi, buoc, don = "%") => { const chu_ = x => k === "dong" && !x ? "tự do" : `${so(x)}${don}`, so_ = h("output", { class: "so" }, chu_(o[k])); return h("label", { class: "td-truot" }, h("span", {}, chu), so_, h("input", { type: "range", min: String(lo), max: String(hi), step: String(buoc), value: String(o[k]), disabled: khoa_, "aria-label": chu, oninput: e => { so_.textContent = chu_(+e.target.value); dat(`Đổi ${chu.toLowerCase()}`, { [k]: +e.target.value }, true); }, onchange: e => { TD.gop = null; e.target.blur(); ve(); } })); };
  const mau = (chu, k) => { const e = h("input", { type: "color", value: "#" + (o[k] || "ffffff"), disabled: khoa_, "aria-label": chu, oninput: x => dat(`Đổi ${chu.toLowerCase()}`, { [k]: x.target.value.slice(1) }, true), onchange: () => { TD.gop = null; } }); return h("label", { class: "td-mau" }, h("span", {}, chu), e); };
  const chon = (chu, k, ds) => h("label", { class: "td-chon" }, h("span", {}, chu), h("select", { disabled: khoa_, onchange: e => { dat(`Đổi ${chu.toLowerCase()}`, { [k]: e.target.value }); ve(); } }, ds.map(([v, t]) => h("option", { value: v, selected: v === o[k] }, t))));
  const bat = (chu, title, co, d) => h("button", { type: "button", disabled: khoa_, title, "aria-label": title, "aria-pressed": String(co), onclick: () => { dat(title, d); ve(); } }, chu), can = { trai: "M4 6h16M4 12h10M4 18h13", giua: "M4 6h16M7 12h10M5.500 18h13", phai: "M4 6h16M10 12h10M7 18h13" };
  const xep = (k, chu, ...con) => h("details", { class: "td-xep", open: (TD.moKieu ||= new Set()).has(k), ontoggle: e => { e.target.open ? TD.moKieu.add(k) : TD.moKieu.delete(k); } }, h("summary", {}, chu), con), vao = [["", "Không"], ...Object.entries(CV_VAO)];
  return [tcChonPhong(o, khoa_), truot("Cỡ chữ", "co", 2, 40, .5), h("div", { class: "td-nutnho bon" }, bat(h("b", {}, "B"), "Đậm", o.dam === 1, { dam: 1 - o.dam }), bat(h("em", {}, "I"), "Nghiêng", o.ng === 1, { ng: 1 - o.ng }), bat("AA", "Viết hoa hết", o.hoa === 1, { hoa: 1 - o.hoa })),
    h("div", { class: "td-nutnho bon" }, ["trai", "giua", "phai"].map(k => bat(hinh(can[k]), { trai: "Canh trái", giua: "Canh giữa", phai: "Canh phải" }[k], o.can === k, { can: k }))), mau("Màu chữ", "mau"),
    xep("vien", "Viền và bóng", truot("Độ dày viền", "vien", 0, 20, .5), mau("Màu viền", "mauv"), truot("Bóng", "bong", 0, 100, 5), truot("Phát sáng", "sang", 0, 100, 5), mau("Màu bóng, ánh sáng", "maub"), h("div", { class: "td-nutnho" }, bat("Chuyển hai màu", "Chữ chuyển hai màu", !!o.mau2, { mau2: o.mau2 ? "" : "ff8a00" })), o.mau2 && mau("Màu thứ hai", "mau2"), mau("Màu nhấn", "maut")),
    xep("nen", "Nền", chon("Kiểu nền", "nen", [["", "Không"], ["hop", "Một ô"], ["dong", "Từng dòng"]]), o.nen && [mau("Màu nền", "maun"), truot("Độ đậm nền", "don", 0, 100, 5), truot("Bo góc", "bo", 0, 60, 5)]),
    xep("cho", "Vị trí và khoảng cách", h("div", { class: "td-vt", role: "group", "aria-label": "Chỗ đặt chữ" }, CV_CHON.vt.map(k => h("button", { type: "button", disabled: khoa_, "aria-pressed": String(o.vt === k), "aria-label": `${{ t: "Trên", g: "Giữa", d: "Dưới" }[k[0]]} ${{ t: "trái", g: "giữa", p: "phải" }[k[1]]}`, onclick: () => { dat("Đổi chỗ đặt", { vt: k }); ve(); } }, h("i")))), truot("Cách mép trên dưới", "ley", 0, 45, .5), truot("Cách mép trái phải", "le", 0, 40, .5), truot("Bề ngang tối đa", "rong", 20, 100, 1), truot("Giãn chữ", "gc", -8, 50, 1), truot("Giãn dòng", "gd", .8, 2.2, .05, ""), truot("Số dòng tối đa", "dong", 0, 4, 1, "")),
    xep("dong", "Chuyển động", chon("Lúc hiện", "vao", vao), o.vao && truot("Hiện trong", "tv", .1, 3, .05, " giây"), chon("Lúc mất", "ra", vao), o.ra && truot("Mất trong", "tr", .1, 3, .05, " giây"), chon("Lặp lại", "lap", [["", "Không"], ...Object.entries(CV_LAP)]), chon("Từ đang nói", "tu", [["", "Không tô"], ...Object.entries(CV_TU)]))];
}
function tcChonPhong(o, khoa_) { // danh sách phông hiện bằng chính phông đó
  const ten = cvPhong(o), ds = h("div", { class: "td-phong", hidden: true, role: "listbox", "aria-label": "Phông chữ" }), nut_ = h("button", { type: "button", class: "td-chonphong", disabled: khoa_, "aria-expanded": "false", onclick: () => { ds.hidden = !ds.hidden; nut_.ariaExpanded = String(!ds.hidden); if (!ds.hidden) ve(); } }, ten); tcNap(ten).then(() => { nut_.style.fontFamily = `"${ten}"`; });
  const ve = () => { if (ds.firstChild) return; const xem = new IntersectionObserver(x => { for (const { isIntersecting, target: e } of x) if (isIntersecting) { xem.unobserve(e); tcNap(e.dataset.ten).then(co => { if (co) e.style.fontFamily = `"${e.dataset.ten}"`; }); } }, { root: ds }), kem = TD.phong.filter(f => f.kem), rieng = TD.phong.filter(f => !f.kem);
    const o1 = f => { const e = h("button", { type: "button", role: "option", "data-ten": f.ten, "aria-selected": String(f.ten === ten), onclick: () => { tcNap(f.ten).then(() => { tcSua("Đổi phông", { phong: f.ten.replaceAll(" ", "_") }); veTcDung(); }); } }, f.ten); xem.observe(e); return e; }; thay(ds, kem.map(o1), rieng.length > 0 && [h("h3", { class: "td-nhom" }, "Phông trong thư viện của bạn"), rieng.map(o1)]); $("[aria-selected=true]", ds)?.scrollIntoView({ block: "center" }); };
  return h("div", { class: "td-ophong" }, nut_, ds);
}

// ---------- Phụ đề ----------
function tcBangPd(e, chon) { // sửa lời tại chỗ, không vẽ lại cả danh sách khi chỉ một câu đổi
  const ds = tcPd(), khoa_ = !tdDuoc(), the = TD.tcPd || "cau", c = chon[0] || ds[0], k = [the, TD.pdHet, khoa_, !!TD.dangNghe, ds.map(x => x.id).join(), the === "kieu" ? c?.kieu : ""].join("|"), cu = $("#td-pd", e);
  const dong = (li, x) => { const o = $("textarea", li); if (o !== document.activeElement) o.value = x.chu; li.classList.toggle("chon", TD.chon.has(x.id)); $(".moc", li).textContent = phut(x.dau / tdFps()); };
  if (cu && cu.dataset.k === k) { if (the === "cau") for (const x of ds) dong($(`li[data-id="${x.id}"]`, cu), x); return tcCuon(cu); }
  const nho = cu ? e.scrollTop : 0, nut_ = (chu, lam, tt = {}) => h("button", { type: "button", onclick: lam, ...tt }, chu), goc = h("div", { id: "td-pd", "data-k": k });
  const li = x => { const o = h("textarea", { rows: "2", disabled: khoa_, "aria-label": `Câu lúc ${phut(x.dau / tdFps())}`, onfocus: () => { if (!TD.chon.has(x.id)) { TD.chon = new Set([x.id]); TD.noi = null; for (const y of document.querySelectorAll(".td-clip")) y.classList.toggle("chon", +y.dataset.id === x.id); veCcDung(); } const n = tdB().clip.find(y => y.id === x.id); if (n && (TD.X.f < n.dau || TD.X.f >= dbCuoi(n))) { tcToi(n); } for (const y of goc.querySelectorAll("li")) y.classList.toggle("chon", +y.dataset.id === x.id); tdVeKhung(); }, onchange: () => tcLoi(x.id, o.value),
      onkeydown: ev => { if (ev.isComposing) return; const i = tcPd().findIndex(y => y.id === x.id), toi = (id, cuoi) => { veTcDung(); const m = $(`#td-pd li[data-id="${id}"] textarea`); m?.focus(); if (m) m.selectionStart = m.selectionEnd = cuoi ?? 0; };
        if (ev.key === "Enter" && !ev.shiftKey) { ev.preventDefault(); const n = o.value.slice(0, o.selectionStart).split(/\s+/).filter(Boolean).length, va = dbTachPd(tdB(), x.id, n, o.value); if (va) { o.value = o.value.split(/\s+/).filter(Boolean).slice(0, n).join(" "); lamDung("Tách câu", va); toi(tcPd()[i + 1].id); } else { tcLoi(x.id, o.value); const s = tcPd()[i + 1]; if (s) toi(s.id); } }
        else if (ev.key === "Backspace" && !o.selectionStart && !o.selectionEnd && i > 0) { ev.preventDefault(); const t = tcPd()[i - 1], n = t.chu.length + 1; tcLoi(x.id, o.value); if (lamDung("Gộp câu", dbGopPd(tdB(), t.id))) toi(t.id, n); } } });
    const r = h("li", { "data-id": String(x.id) }, h("button", { type: "button", class: "moc so", title: "Nhảy tới câu này", onclick: () => o.focus() }), o, h("button", { type: "button", class: "phang", title: "Xóa câu", "aria-label": "Xóa câu", disabled: khoa_, onclick: () => lamDung("Xóa câu", dbXoa(tdB(), [x.id], false)) }, hinh(VE.rac))); dong(r, x); return r; };
  thay(goc, h("div", { class: "td-fxdau" }, h("h2", {}, ds.length ? `Phụ đề, ${ds.length} câu` : "Phụ đề"), hoi("Bấm vào một câu để sửa lời. Enter tách câu tại con trỏ. Backspace ở đầu câu gộp với câu trước. Kéo câu trên timeline để đổi giờ.")), ds.length > 0 && h("div", { class: "bp-tab td-ngan" }, [["cau", "Các câu"], ["kieu", "Kiểu chữ"]].map(([v, chu]) => nut_(chu, () => { TD.tcPd = v; veTcDung(); }, { "aria-pressed": String(v === the) }))),
    ds.length > 0 && the === "kieu" ? [h("div", { class: "td-nutnho hai" }, nut_("Cả phim", () => { TD.pdHet = true; veTcDung(); tdVeKhung(); }, { "aria-pressed": String(TD.pdHet || !chon.length) }), nut_("Chỉ câu này", () => { TD.pdHet = false; veTcDung(); tdVeKhung(); }, { disabled: !chon.length, "aria-pressed": String(!TD.pdHet && chon.length > 0) })), nut_("Chọn kiểu có sẵn", () => { TD.tab = "c"; veKhoDung(); [...document.querySelectorAll("#td-kho .td-nhom")].find(x => x.textContent === "Phụ đề")?.scrollIntoView(); }), tcKieu(c, khoa_)]
    : [h("div", { class: "td-nutnho hai" }, nut_(TD.dangNghe ? "Đang nghe" : "Nghe và tạo", TC_FILE.nghe, { disabled: khoa_ || TD.dangNghe, title: "Máy nghe lời trong phim rồi chép thành phụ đề. Chạy trên máy này, không gửi đi đâu" }), nut_("Thêm câu", () => tcThemCau(TD.X.f), { disabled: khoa_ }), nut_("Nhập .srt", TC_FILE.nhap, { disabled: khoa_ }), nut_("Xuất .srt", TC_FILE.xuat, { disabled: !ds.length })),
      ds.length ? [h("ul", { class: "td-pdds" }, ds.map(li))] : h("p", { class: "mo" }, "Chưa có câu nào.")]);
  thay(e, goc); e.scrollTop = nho; tcCuon(goc);
}
function tcCuon(goc) { const x = $("li.chon", goc); if (x && !goc.contains(document.activeElement)) x.scrollIntoView({ block: "nearest" }); }
