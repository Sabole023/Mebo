// Dán vào console của trang thu_ui.py: đo xem màn đang mở có nút tràn, chồng nhau, chữ nhỏ hay thừa nút đỏ không. Trả [] là đạt.
window.doUi = () => {
  const goc = [...document.querySelectorAll("dialog[open]")].at(-1) || document.body, loi = [], ten = e => (e.id ? "#" + e.id + " " : "") + (e.textContent.trim() || e.title || e.className).slice(0, 30);
  const cat = e => { // phần còn thấy được sau khi trừ các khung cuộn
    let r = e.getBoundingClientRect(), o = { l: r.left, t: r.top, r: r.right, b: r.bottom };
    for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) if (getComputedStyle(p).overflow !== "visible") { const q = p.getBoundingClientRect(); o = { l: Math.max(o.l, q.left), t: Math.max(o.t, q.top), r: Math.min(o.r, q.right), b: Math.min(o.b, q.bottom) }; }
    return o.r - o.l > 1 && o.b - o.t > 1 ? o : null;
  };
  const nut = [...goc.querySelectorAll("button, select, input, textarea")].filter(e => e.checkVisibility({ opacityProperty: true }) && !e.closest(".an") && !(goc === document.body && e.closest("dialog"))).map(e => [e, cat(e)]).filter(([, r]) => r);
  for (const [e, r] of nut) {
    if (r.l < -1 || r.t < -1 || r.r > innerWidth + 1 || r.b > innerHeight + 1) loi.push("tràn: " + ten(e));
    if (e.tagName === "BUTTON" && e.clientWidth && (e.scrollWidth > e.clientWidth + 1 || (e.scrollHeight > e.clientHeight + 1 && !e.matches(".hoi")))) loi.push("chữ tràn nút: " + ten(e));
    if (e.matches(".cc, .lon, .co-hinh") && e.getBoundingClientRect().height < 40) loi.push("nút thấp: " + ten(e));
  }
  for (let i = 0; i < nut.length; i++) for (let j = i + 1; j < nut.length; j++) {
    const [a, x] = nut[i], [b, y] = nut[j]; if (a.contains(b) || b.contains(a) || [a, b].some(e => e.matches(".mo-dau, .lc-link, .sohieu, input[type=radio]"))) continue;
    if (Math.min(x.r, y.r) - Math.max(x.l, y.l) > 2 && Math.min(x.b, y.b) - Math.max(x.t, y.t) > 2) loi.push(`chồng: ${ten(a)} | ${ten(b)}`);
  }
  const chu = new Set(); for (const e of goc.querySelectorAll("*")) if (e.checkVisibility() && [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim()) && parseFloat(getComputedStyle(e).fontSize) < 14) chu.add(ten(e)); if (chu.size) loi.push("chữ nhỏ: " + [...chu].join(", "));
  const doDo = nut.filter(([e]) => e.matches(".chinh") && getComputedStyle(e).backgroundColor === "rgb(211, 32, 42)"); if (doDo.length > 1) loi.push("nhiều nút đỏ: " + doDo.map(([e]) => ten(e)).join(", "));
  const v = goc.querySelector("#giua-man .khung"); if (v && v.clientHeight < 160) loi.push("phim thấp: " + v.clientHeight);
  if (document.documentElement.scrollWidth > innerWidth) loi.push("trang cuộn ngang");
  if (goc !== document.body && goc.scrollWidth > goc.clientWidth + 1) loi.push("hộp cuộn ngang");
  return loi;
};
