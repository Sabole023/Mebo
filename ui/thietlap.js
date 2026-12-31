"use strict";
// Màn thiết lập lần đầu: dò máy, hỏi gói AI, đề xuất. Người dùng bấm nhận thì mới đổi gì.
const MUC_AI = { nhe: "Nhẹ", tiet_kiem: "Cân bằng", chat_luong: "Chất lượng cao nhất" };
const TEN_CARD = { nvidia: "NVIDIA", intel: "Intel", amd: "AMD" }, GOI_G = [["mien_phi", "Miễn phí"], ["pro", "Pro"], ["ultra", "Ultra"], ["", "Không rõ"]];
const TEN_GOI = { pro: "Pro", max: "Max", ultra: "Ultra", team: "Team", enterprise: "Enterprise", api: "API key" };
const VI_SAO = { nhe: "Tốn ít hạn mức nhất. Chọn cảnh và kể chuyện kém hơn hai mức kia.", tiet_kiem: "Model mạnh chỉ dùng cho dựng và màu.", chat_luong: "Model mạnh ở mọi bước, có AI khác soát phim. Tốn hạn mức nhất." };
async function trangThietLap() {
  const ve = xem.trang === "cai_dat" ? trangCaiDat : trangDau; xem = { trang: "thiet_lap", ve }; D = null; veTren();
  let goi_ = CH.cd.goi_gemini || null, d = null, lan = 0; // goi_: null là chưa trả lời
  const cot = h("div", { class: "form tl" }), xong = () => (CH.cd.da_thiet_lap = true, ve());
  const dau = () => h("div", {}, h("h1", {}, "Thiết lập Mebo cho máy của bạn"));
  const o = (ten, giai, ...than) => h("div", { class: "o" }, h("div", { class: "nhan" }, ten, giai && hoi(giai, ten)), h("div", {}, than));
  const chon = (ds, nay, f) => h("div", { class: "kb-luoi tl-chon", role: "group" }, ds.map(([v, chu, phu]) => h("button", { type: "button", "aria-pressed": String(v === nay), onclick: () => f(v) }, h("b", {}, chu), phu && h("small", {}, phu))));
  const lay = async moi => { const n = ++lan; const r = await goi("do_may", { goi: goi_ || "", moi }); if (n !== lan || xem.trang !== "thiet_lap") return; if (r) d = r; else if (!d) return ve(); veTl_(); };
  const dong = ([dat, chu]) => h("li", { class: dat ? "" : "can" }, h("span", { "aria-hidden": "true" }, dat ? "✓" : "!"), h("span", {}, chu));
  function veTl_() {
    const gem = CH.cd.bo_may === "antigravity", x = d?.de_xuat, m = d?.may;
    thay(cot, dau(),
      o("AI", "Mỗi AI dùng tài khoản riêng của bạn. Mebo không thấy mật khẩu.", chon([["antigravity", "Gemini", "Miễn phí hoặc gói Google AI, thử nghiệm"], ["claude", "Claude", "Cần gói trả tiền hoặc API key"]], CH.cd.bo_may, async v => { if (await goi("dat_ai", { v }) === undefined) return; CH = await goi("cau_hinh"); lay(false); })),
      gem ? o("Gói", "Google không cho Mebo biết gói, nên bạn chọn giúp. Không chắc thì chọn Không rõ.", chon(GOI_G, goi_, v => { goi_ = v; lay(false); })) : d && o("Gói", "", h("p", {}, d.goi ? `Claude ${TEN_GOI[d.goi] || d.goi}` : "Đăng nhập Claude rồi Mebo tự nhận ra")),
      !d ? o("Máy", "", h("p", { class: "mo", role: "status" }, "Đang dò máy...")) : [
        o("Máy", "Kết quả chỉ nằm trên máy này.", h("ul", { class: "tl-may" }, [[!m.yeu, `${m.nhan} luồng CPU, RAM ${m.ram} GB${m.yeu ? ", hơi yếu nên Mebo làm ít việc cùng lúc" : ""}`],
          [!!m.card, m.card ? `Card ${TEN_CARD[m.card]}, xuất phim nhanh được` : "Không có card nén phim, xuất bằng CPU nên lâu hơn"], d.o && [d.o.trong >= d.nen_co, `Ổ ${d.o.o.slice(0, 2)} còn ${so(d.o.trong)} GB${d.o.trong >= d.nen_co ? "" : `, nên có ${d.nen_co} GB`}`]].filter(Boolean).map(dong))),
        o("Đề xuất", "Đổi lại được trong Cài đặt.", h("dl", { class: "tl-dx" }, [["Mức AI", MUC_AI[x.che_do], VI_SAO[x.che_do]], ["Xem lúc chỉnh", x.muc_xem === "nhe" ? "Nhẹ" : "Tự động", ""], ["Xuất phim", m.card ? `Nhanh, card ${TEN_CARD[m.card]}` : "Bằng CPU", ""], ["Folder dự án", x.goc.replaceAll("/", "\\"), ""]]
          .map(([a, b, c]) => h("div", {}, h("dt", {}, a), h("dd", {}, b, c && h("small", {}, c))))))],
      h("div", { class: "tl-nut" }, nut("Để sau", async () => { if (await goi("bo_thiet_lap") !== undefined) xong(); }), nut("Tự chỉnh", async () => { if (await goi("bo_thiet_lap") !== undefined) { CH.cd.da_thiet_lap = true; xem = { trang: "dau" }; trangCaiDat(); } }),
        Object.assign(nut("Dùng thiết lập này", async () => { if (await goi("nhan_thiet_lap", { v: { ...x, goi_gemini: gem ? goi_ || "" : CH.cd.goi_gemini } }) === undefined) return; CH = await goi("cau_hinh"); bao("Đã thiết lập xong"); xong(); }, "chinh"), { disabled: !d || gem && goi_ === null })));
  }
  thay($("#chinh"), h("div", { class: "giua" }, cot)); veTl_(); await lay(true);
}
