// @page key=storage title=存储 icon=📦 order=60 group=
/* ---------------- 存储：GitHub Pages 容量（扇形）+ 文档占用排查 ----------------
   数据来源：/api/pages/size（gh-pages 分支各版本目录实占）、/api/docs/size（docs 目录）
   改这个文件不会影响其他页面；删掉它顶栏就没有「存储」这一项。 */

/* 内网站点地址跟着当前访问的主机走：换服务器 IP 时按钮自动跟着变 */
const KB_HOST = location.hostname || "localhost";
const ARC_URL = location.protocol + "//" + KB_HOST + ":8000/%E5%BE%85%E5%BD%92%E6%A1%A3/";
const ARC_TITLE = "归档文章只在 " + KB_HOST + ":8000 显示，不进 GitHub Pages";

const SZ_COLORS = ["#4f7cff", "#22c1a4", "#f5a623", "#e5556e", "#9b6bff",
  "#3aa0ff", "#7bc043", "#e58a3b", "#5bc0de", "#b06bb8", "#8a94a6"];

function fmtG(b) {
  b = Number(b) || 0;
  return b >= 1073741824 ? (b / 1073741824).toFixed(2) + " GB" : fmtB(b);
}

/* 环形（扇形）图：每段一个版本目录，最后一段是剩余配额 */
function donutSVG(items, limit, size) {
  size = size || 230;
  const R = size / 2 - 8, cx = size / 2, cy = size / 2, C = 2 * Math.PI * R;
  const used = items.reduce((a, b) => a + b.size, 0);
  const rest = Math.max(0, limit - used);
  const segs = items.concat(rest > 0 ? [{ name: "剩余可用", size: rest, color: "var(--line)" }] : []);
  const total = Math.max(limit, used) || 1;
  let off = 0, out = "";
  segs.forEach(s => {
    const len = Math.max(0, Math.min(1, s.size / total)) * C;
    if (len > 0.5) {
      out += `<circle cx="${cx}" cy="${cy}" r="${R}" fill="none" stroke="${s.color}" stroke-width="26"
        stroke-dasharray="${len} ${C - len}" stroke-dashoffset="${-off}"
        transform="rotate(-90 ${cx} ${cy})"><title>${esc(s.name)} · ${fmtG(s.size)}</title></circle>`;
    }
    off += len;
  });
  const pct = limit ? Math.round(used / limit * 1000) / 10 : 0;
  return `<svg viewBox="0 0 ${size} ${size}" width="${size}" height="${size}" role="img">
    <circle cx="${cx}" cy="${cy}" r="${R}" fill="none" stroke="var(--line)" stroke-width="26" opacity=".35"/>
    ${out}
    <text x="${cx}" y="${cy - 6}" text-anchor="middle" font-size="20" font-weight="700" fill="var(--fg)">${pct}%</text>
    <text x="${cx}" y="${cy + 14}" text-anchor="middle" font-size="11" fill="var(--dim)">${fmtG(used)} 已用</text>
    <text x="${cx}" y="${cy + 30}" text-anchor="middle" font-size="10" fill="var(--dim)">配额 ${fmtG(limit)}</text>
  </svg>`;
}

function hbar(frac, color) {
  const w = Math.max(1, Math.min(100, frac * 100));
  return `<span class="hbar"><i style="width:${w}%;background:${color || "var(--acc)"}"></i></span>`;
}

async function vStorage() {
  V().innerHTML = `<div class="card"><div class="spread"><div class="row">
    <b>存储与配额</b><span class="muted" id="szTip">正在统计…</span></div>
    <div class="row"><a class="btn" id="szArc" href="${ARC_URL}" target="_blank" rel="noopener" title="${ARC_TITLE}">📦 待归档（8000）</a>
    <button class="btn" id="szRe">重新统计</button></div></div></div>
   <div class="card" style="margin-top:12px" id="szPages"></div>
   <div class="card" style="margin-top:12px" id="szDocs"></div>`;
  if ($("#szRe")) $("#szRe").onclick = () => load(true);
  const alive = () => TAB === "storage";

  async function load(force) {
    const q = force ? "?force=1" : "";
    let pages = null, docs = null;
    try { pages = await api("/api/pages/size" + q); } catch (e) { pages = { ok: false, error: e.message }; }
    if (!alive()) return;
    renderPages(pages);
    $("#szTip").textContent = "正在扫描 docs…";
    try { docs = await api("/api/docs/size" + q); } catch (e) { docs = { ok: false, error: e.message }; }
    if (!alive()) return;
    window._szDocs = docs;
    renderDocs(docs, "");
    $("#szTip").textContent = "扫描于 " + ((docs && docs.at) || (pages && pages.at) || "-");
  }

  function renderPages(d) {
    const box = $("#szPages"); if (!box) return;
    if (!d || d.ok === false) {
      box.innerHTML = `<h3>GitHub Pages</h3><div class="muted">统计失败：${esc((d && d.error) || "未知错误")}</div>
        <div class="muted" style="margin-top:6px">发布过一次（mike 部署到 gh-pages 分支）之后这里才有数据。</div>`;
      return;
    }
    const items = (d.versions || []).slice(0, 8).map((v, i) => ({ name: v.name, size: v.size, color: SZ_COLORS[i % SZ_COLORS.length] }));
    const used = d.total;
    const pct = d.limit ? used / d.limit : 0;
    const warn = pct > 0.9 ? "bad" : pct > 0.7 ? "warn" : "ok";
    box.innerHTML = `<h3>GitHub Pages 容量（gh-pages 分支）</h3>
     <div class="row" style="gap:26px;align-items:flex-start;flex-wrap:wrap">
      <div>${donutSVG(items, d.limit, 230)}</div>
      <div style="flex:1;min-width:280px">
       <div class="row" style="gap:18px;flex-wrap:wrap">
        <div><div class="muted">已用</div><div class="kpi">${fmtG(used)}</div></div>
        <div><div class="muted">配额</div><div class="kpi">${fmtG(d.limit)}</div></div>
        <div><div class="muted">剩余</div><div class="kpi">${fmtG(Math.max(0, d.limit - used))}</div></div>
        <div><div class="muted">占比</div><div class="kpi">${Math.round(pct * 1000) / 10}%</div></div>
        <div><div class="muted">文件数</div><div class="kpi">${d.files || 0}</div></div>
       </div>
       <div class="muted" style="margin-top:10px">${pct > 0.9 ? "⚠️ 已接近上限，建议压缩历史图片或清掉旧版本目录。" : "各版本目录占用如下，点击可查看对应文档量。"}</div>
       <table style="margin-top:8px"><thead><tr><th>版本目录</th><th style="width:46%">占比</th><th style="text-align:right">大小</th></tr></thead>
        <tbody>${items.map(v => `<tr><td><i class="dot" style="background:${v.color}"></i>${esc(v.name)}</td>
         <td>${hbar(v.size / (d.total || 1), v.color)}</td>
         <td style="text-align:right">${fmtG(v.size)}</td></tr>`).join("")}
         ${d.root ? `<tr><td><i class="dot" style="background:#8a94a6"></i>根文件</td><td>${hbar(d.root / (d.total || 1), "#8a94a6")}</td><td style="text-align:right">${fmtG(d.root)}</td></tr>` : ""}
        </tbody></table>
      </div></div>`;
  }

  function renderDocs(d, kb) {
    const box = $("#szDocs"); if (!box) return;
    if (!d || d.ok === false) {
      box.innerHTML = `<h3>文档占用排查</h3><div class="muted">统计失败：${esc((d && d.error) || "未知错误")}</div>`;
      return;
    }
    const t = d.total || { bytes: 0, md: 0, img: 0, files: 0 };
    const kbs = d.kbs || [];
    const maxKb = Math.max(1, ...kbs.map(k => k.bytes));
    const list = (d.docs || []).filter(x => !kb || x.kb === kb).slice(0, 40);
    const A = d.arc || {docs:0,bytes:0,md:0,img:0,files:0};
box.innerHTML = `<h3>docs 占用排查</h3>
     <div class="card" style="margin:0 0 12px;background:var(--bg2)">
      <div class="spread"><div><b>待归档（内网 8000，不进 GitHub Pages）</b>
       <div class="muted" style="margin-top:4px">${A.docs||0} 篇 · 合计 ${fmtG(A.bytes||0)} = 正文 ${fmtB(A.md||0)} + 图片 ${fmtB(A.img||0)} · 文件 ${A.files||0} 个</div></div>
       <a class="btn" href="${ARC_URL}" target="_blank" rel="noopener" title="${esc(ARC_TITLE)}">📦 打开待归档</a></div>
     </div>
     <div class="row" style="gap:18px;flex-wrap:wrap;margin-bottom:10px">
      <div><div class="muted">文档合计（不含待归档）</div><div class="kpi">${fmtG(t.bytes)}</div></div>
      <div><div class="muted">Markdown</div><div class="kpi">${fmtG(t.md)}</div></div>
      <div><div class="muted">图片</div><div class="kpi">${fmtG(t.img)}</div></div>
      <div><div class="muted">文件数</div><div class="kpi">${t.files || 0}</div></div>
     </div>
     <table><thead><tr><th>知识库</th><th style="width:38%">占比</th><th style="text-align:right">合计</th><th style="text-align:right">正文</th><th style="text-align:right">图片</th><th style="text-align:right">文档</th></tr></thead>
      <tbody>${kbs.map(k => `<tr data-kb="${esc(k.name)}" style="cursor:pointer">
        <td>${esc(k.name)}</td><td>${hbar(k.bytes / maxKb)}</td>
        <td style="text-align:right">${fmtG(k.bytes)}</td><td style="text-align:right">${fmtB(k.md)}</td>
        <td style="text-align:right">${fmtB(k.img)}</td><td style="text-align:right">${k.docs || 0}</td></tr>`).join("")}
      </tbody></table>
     <div class="row" style="margin-top:14px;gap:10px;align-items:center">
      <b style="font-size:13px">占空间最多的文档目录</b>
      <select id="szKb"><option value="">全部知识库</option>
       ${kbs.map(k => `<option value="${esc(k.name)}"${k.name === kb ? " selected" : ""}>${esc(k.name)}</option>`).join("")}</select>
      <span class="muted">点目录名可在面板里直接看正文</span>
     </div>
     <table style="margin-top:6px"><thead><tr><th>目录</th><th style="width:34%">占比</th><th style="text-align:right">合计</th><th style="text-align:right">正文</th><th style="text-align:right">图片</th><th style="text-align:right">文件</th></tr></thead>
      <tbody>${list.map(x => `<tr><td><a href="javascript:void 0" data-open="${esc(x.path)}" title="${esc(x.path)}">${esc(x.path)}</a>${x.has_index ? "" : ' <span class="muted">·散文件</span>'}</td>
        <td>${hbar(x.bytes / Math.max(1, list[0] ? list[0].bytes : 1), "var(--warn)")}</td>
        <td style="text-align:right">${fmtG(x.bytes)}</td><td style="text-align:right">${fmtB(x.md)}</td>
        <td style="text-align:right">${fmtB(x.img)}</td><td style="text-align:right">${x.files}</td></tr>`).join("")}
      </tbody></table>`;
    box.querySelectorAll("tr[data-kb]").forEach(tr => tr.onclick = () => renderDocs(window._szDocs, tr.dataset.kb));
    if ($("#szKb")) $("#szKb").onchange = e => renderDocs(window._szDocs, e.target.value);
    box.querySelectorAll("a[data-open]").forEach(a => a.onclick = () => openArchived(a.dataset.open));
  }

  load(false);
}

kbRegister({ key: "storage", render: vStorage });