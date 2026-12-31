"use strict";
// Công thức hình của một clip: vị trí, cỡ, xoay, cắt khung, màu, keyframe. Màn xem và lúc tạo phim (vehinh.py) cùng dùng file này, nên hai bên giống nhau.

const HV_GOC = { x: 0, y: 0, co: 1, xoay: 0, mo: 1, sang: 0, tuong: 0, am: 0, bao: 0, ct: 0, cl: 0, cp: 0, cd: 0, lat: "", vua: "tron", nen: "den", hoa: "thuong" }; // ct cl cp cd: cắt mép trên, trái, phải, dưới
const HV_HAN = { x: [-3, 3], y: [-3, 3], co: [.05, 10], xoay: [-3600, 3600], mo: [0, 1], sang: [-1, 1], tuong: [-1, 1], am: [-1, 1], bao: [-1, 1], ct: [0, .9], cl: [0, .9], cp: [0, .9], cd: [0, .9] };
const HV_CHU = { lat: ["", "n", "d", "nd"], vua: ["tron", "kin"], nen: ["den", "mo"], hoa: ["thuong", "nhan", "sang", "chong", "cong", "toi"] }, HV_NHIP = { deu: x => x, vao: x => x * x, ra: x => 1 - (1 - x) * (1 - x), em: x => x * x * (3 - 2 * x) };
const hvSo = x => String(+(+x).toFixed(4)), hvHan = (k, v) => Math.min(HV_HAN[k][1], Math.max(HV_HAN[k][0], v));

function hvDoc(chu) { // "co:1@0~em>1.2@2 mo:0.8" thành { co: [[0, 1, "em"], [2, 1.2, "em"]], mo: .8 }; chỗ viết sai thì bỏ qua
  const o = {};
  for (const x of (chu || "").split(/\s+/).filter(Boolean)) {
    const i = x.indexOf(":"), k = x.slice(0, i), v = x.slice(i + 1);
    if (HV_CHU[k]) { if (HV_CHU[k].includes(v)) o[k] = v; continue; } if (!HV_HAN[k] || !v) continue;
    if (!v.includes("@")) { if (Number.isFinite(+v)) o[k] = hvHan(k, +v); continue; }
    const m = v.split(">").map(y => y.match(/^(-?[\d.]+)@(-?[\d.]+)(?:~(\w+))?$/)).filter(y => y && Number.isFinite(+y[1]) && Number.isFinite(+y[2])).map(y => [+y[2], hvHan(k, +y[1]), HV_NHIP[y[3]] ? y[3] : "em"]).sort((a, b) => a[0] - b[0]).filter((y, j, d) => !j || y[0] > d[j - 1][0]);
    if (m.length) o[k] = m;
  }
  return o;
}
const hvGhi = o => Object.keys(HV_GOC).filter(k => o[k] !== undefined && o[k] !== HV_GOC[k]).map(k => `${k}:${Array.isArray(o[k]) ? o[k].map(([t, v, n]) => `${hvSo(v)}@${hvSo(t)}~${n}`).join(">") : HV_CHU[k] ? o[k] : hvSo(o[k])}`).join(" ");
function hvGiua(m, t) {
  if (t <= m[0][0]) return m[0][1];
  for (let i = 1; i < m.length; i++) if (t < m[i][0]) { const [a, u, n] = m[i - 1], [b, v] = m[i]; return u + (v - u) * HV_NHIP[n]((t - a) / (b - a)); }
  return m.at(-1)[1];
}
const hvTai = (o, t) => Object.fromEntries(Object.keys(HV_GOC).map(k => [k, Array.isArray(o[k]) ? hvGiua(o[k], t) : o[k] ?? HV_GOC[k]])); // mọi thông số ở giây t của clip
const hvDoiGio = (chu, lech, nhan = 1) => { if (!chu || !chu.includes("@")) return chu; const o = hvDoc(chu); for (const k in o) if (Array.isArray(o[k])) o[k] = o[k].map(([t, v, n]) => [t * nhan - lech, v, n]); return hvGhi(o); }; // cắt đầu clip thì các mốc lùi theo, kể cả ra ngoài mép, để hình không nhảy
const hvCoMax = o => Array.isArray(o.co) ? Math.max(...o.co.map(x => x[1])) : o.co ?? 1;

const HV_VS = `#version 300 es
in vec2 p;uniform vec4 cat;uniform vec2 co,khung,doi;uniform vec3 goc;uniform float lat;out vec2 u;
void main(){u=mix(cat.xy,1.-cat.zw,p);vec2 q=(u-.5)*co*goc.z;float c=cos(goc.x),s=sin(goc.x);q=vec2(q.x*c-q.y*s,q.x*s+q.y*c)+doi*khung;q=q/khung*2.;gl_Position=vec4(q.x,-q.y*lat,0,1);}`;
const HV_FS = `#version 300 es
precision highp float;precision highp sampler3D;in vec2 u;uniform sampler2D h;uniform sampler3D l;uniform float a,n,nhoe,bien;uniform vec2 lap;uniform vec4 mau,cat;out vec4 r;
void main(){if(a<0.){r=vec4(0,0,0,-a);return;}
vec2 q=vec2(lap.x>0.?1.-u.x:u.x,lap.y>0.?1.-u.y:u.y);vec4 c;
if(nhoe>0.){c=vec4(0);float t=0.;vec2 b=exp2(nhoe)/vec2(textureSize(h,0));for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){float w=exp(-float(i*i+j*j)*.35);c+=w*textureLod(h,q+vec2(i,j)*b,nhoe);t+=w;}c/=t;}else c=texture(h,q);
if(n>0.)c.rgb=texture(l,(clamp(c.rgb,0.,1.)*(n-1.)+.5)/n).rgb;
c.rgb*=exp2(mau.x);c.rgb*=vec3(1.+.25*mau.z,1.,1.-.25*mau.z);c.rgb=(c.rgb-.5)*(1.+mau.y)+.5;c.rgb=mix(vec3(dot(c.rgb,vec3(.2126,.7152,.0722))),c.rgb,1.+mau.w);
if(nhoe>0.)c.rgb*=.55;float m=1.;if(bien>0.){vec2 w=fwidth(u),d=min(u-cat.xy,1.-cat.zw-u)/max(w,1e-6);m=clamp(min(d.x,d.y)+.5,0.,1.);}
r=vec4(clamp(c.rgb,0.,1.),c.a*a*m);}`;
function hvGl(g) { // dùng trên một WebGL2 có sẵn; null nếu máy không dịch được
  const P = g.createProgram(); for (const [k, s] of [[g.VERTEX_SHADER, HV_VS], [g.FRAGMENT_SHADER, HV_FS]]) { const x = g.createShader(k); g.shaderSource(x, s); g.compileShader(x); g.attachShader(P, x); }
  g.linkProgram(P); if (!g.getProgramParameter(P, g.LINK_STATUS)) return null; g.useProgram(P);
  g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), g.STATIC_DRAW); const p = g.getAttribLocation(P, "p"); g.enableVertexAttribArray(p); g.vertexAttribPointer(p, 2, g.FLOAT, false, 0, 0);
  const U = Object.fromEntries(["cat", "co", "khung", "doi", "goc", "lat", "h", "l", "a", "n", "nhoe", "bien", "lap", "mau"].map(k => [k, g.getUniformLocation(P, k)])); g.uniform1i(U.h, 0); g.uniform1i(U.l, 1);
  const kieu = dich => { for (const k of [g.TEXTURE_WRAP_S, g.TEXTURE_WRAP_T, ...(dich === g.TEXTURE_3D ? [g.TEXTURE_WRAP_R] : [])]) g.texParameteri(dich, k, g.CLAMP_TO_EDGE); for (const k of [g.TEXTURE_MIN_FILTER, g.TEXTURE_MAG_FILTER]) g.texParameteri(dich, k, g.LINEAR); };
  const goc0 = hvTai({}, 0);
  return { kieu,
    den(a, W, H) { g.useProgram(P); g.uniform2f(U.khung, W, H); g.uniform2f(U.co, W, H); g.uniform2f(U.doi, 0, 0); g.uniform3f(U.goc, 0, 0, 1); g.uniform4f(U.cat, 0, 0, 0, 0); g.uniform1f(U.lat, 1); g.uniform1f(U.a, -a); g.drawArrays(g.TRIANGLE_STRIP, 0, 4); },
    // t: hình w x h (net: cạnh ngắn thật của ảnh đưa vào, khi nó đã thu nhỏ), vẽ vào khung W x H. s: thông số từ hvTai. dao: lật dọc để đọc điểm ảnh ra đúng chiều
    ve(t, w, h, W, H, { s = goc0, a = 1, lut = null, dao = false, net = Math.min(w, h) } = {}) {
      g.useProgram(P); g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, t); if (lut) { g.activeTexture(g.TEXTURE1); g.bindTexture(g.TEXTURE_3D, lut.t); g.activeTexture(g.TEXTURE0); }
      const tron = Math.min(W / w, H / h), kin = Math.max(W / w, H / h), to = (k, nhoe) => { g.uniform2f(U.co, w * k, h * k); g.uniform1f(U.nhoe, nhoe); g.drawArrays(g.TRIANGLE_STRIP, 0, 4); };
      g.uniform2f(U.khung, W, H); g.uniform1f(U.lat, dao ? -1 : 1); g.uniform1f(U.n, lut ? lut.n : 0); g.uniform4f(U.mau, s.sang, s.tuong, s.am, s.bao); g.uniform2f(U.lap, s.lat.includes("n") ? 1 : 0, s.lat.includes("d") ? 1 : 0); g.uniform1f(U.a, a);
      if (s.nen === "mo") { g.generateMipmap(g.TEXTURE_2D); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR); g.uniform2f(U.doi, 0, 0); g.uniform3f(U.goc, 0, 0, 1); g.uniform4f(U.cat, 0, 0, 0, 0); g.uniform1f(U.bien, 0); to(kin * 1.1, Math.max(.01, Math.log2(net / 36))); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR); }
      g.uniform1f(U.a, a * s.mo); g.uniform2f(U.doi, s.x, s.y); g.uniform3f(U.goc, s.xoay * Math.PI / 180, 0, s.co); g.uniform4f(U.cat, s.cl, s.ct, s.cp, s.cd); g.uniform1f(U.bien, s.xoay % 90 ? 1 : 0); to(s.vua === "kin" ? kin : tron, 0);
    } };
}

if (typeof module !== "undefined") module.exports = { HV_GOC, HV_HAN, hvGiua, hvSo, hvHan, hvCoMax, hvDoc, hvDoiGio, hvGhi, hvTai };
