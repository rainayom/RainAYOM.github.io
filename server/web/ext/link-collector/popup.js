/* 知识库链接采集器 —— 两种来源：当前窗口标签页 / 浏览器收藏夹（按文件夹）
 * 都送往面板 /api/links/add，默认只入「待处理」。
 */
const DEF = { api: "http://192.168.7.130:8090", user: "admin", pass: "" };
const DEF_SKIP = ["192.168.7.130", "localhost", "127.0.0.1"];
const DEF_DIR = "知识库采集";
const normDir = v => {
  const d = String(v || "").replace(/\\/g, "/").replace(/^[\/\s]+|[\/\s]+$/g, "").replace(/\/{2,}/g, "/");
  return d && d.length <= 60 ? d : DEF_DIR;
};
const RE = /^https?:\/\/(?:[^/]+\.)?(?:yuque\.com|mp\.weixin\.qq\.com)\//i;
const VER = (function () {
  try { return (chrome.runtime.getManifest() || {}).version || "1.6.0"; } catch (e) { return "1.6.0"; }
})();
const DL_URL = "https://github.com/rainayom/RainAYOM.github.io/raw/main/server/web/ext/link-collector.zip";

let cfg = Object.assign({}, DEF);
let skip = DEF_SKIP.slice();  // 不采集的站点
let mode = "tabs";            // tabs | marks
let rows = [];                // [{url,title,kind,folder}]
let picked = new Set();
let marks = [];               // 全部书签
let folderPath = "";          // "" = 全部
let q = "";
let paused = false;           // 采集是否暂停
let serverPaused = null;      // 面板侧的暂停状态（服务端为准）
let serverOk = false;         // 服务器面板是否可用；不可用就走独立版（本地保存）
let localN = 0;               // 本地清单条数

const $ = s => document.querySelector(s);

/* 白名单命中判定（与 content.js / 面板保持一致） */
function skipHit(u) {
  const s = String(u || "").toLowerCase();
  if (!s) return false;
  let h = "";
  try { h = new URL(s).hostname.toLowerCase(); } catch (e) {}
  return skip.some(x => {
    x = String(x || "").trim().toLowerCase();
    if (!x) return false;
    if (x.startsWith("*.")) return h.endsWith(x.slice(1));
    if (x.includes("://")) return s.startsWith(x);
    return h === x || h.endsWith("." + x) || s.startsWith(x);
  });
}

/* ---------- 配置 ---------- */
async function loadCfg() {
  const st = await chrome.storage.local.get(["api", "user", "pass", "token", "allWin"]);
  if (st && st.api) return Object.assign({}, DEF, st);
  try {
    const r = await fetch(chrome.runtime.getURL("config.json"));
    if (r.ok) return Object.assign({}, DEF, await r.json());
  } catch (e) { /* 没有就算了 */ }
  return Object.assign({}, cfg);
}
function saveCfg() {
  const skip = ($("#skip").value || "").split(/[,，\s]+/).map(s => s.trim()).filter(Boolean);
  const dir = normDir($("#dir").value);
  if ($("#dir")) $("#dir").value = dir;
  const tip = $("#dirTip");
  if (tip) tip.textContent = dir;
  return chrome.storage.local.set({
    api: cfg.api, user: cfg.user, pass: cfg.pass, token: cfg.token, allWin: $("#allWin").checked,
    kbSkip: skip.length ? skip : DEF_SKIP, dir
  });
}

/* 老用户升级：已经存过账号密码的，自动换一次令牌，之后只带令牌 */
async function ensureToken() {
  if (cfg.token || !(cfg.user && cfg.pass)) return;
  try {
    const h = { "Authorization": "Basic " + btoa(unescape(encodeURIComponent(cfg.user + ":" + cfg.pass))) };
    const r = await fetch(base() + "/api/ext/info", { headers: h });
    if (!r.ok) return;
    const j = await r.json();
    if (j && j.token) {
      cfg.token = j.token;
      if (j.api) cfg.api = j.api;
      await saveCfg();
      if ($("#token")) $("#token").value = cfg.token;
    }
  } catch (e) { /* 面板老版本没有这个接口，忽略 */ }
}

/* ---------- 暂停 / 开启采集 ---------- */
function paintPause() {
  const b = $("#btnPause"), bar = $("#pausedBar");
  if (b) {
    b.textContent = paused ? "▶ 开启" : "⏸ 暂停";
    b.title = paused ? "开启采集：打开网页时自动收进面板" : "暂停采集：浏览器里打开网页时不再自动收进面板";
    b.classList.toggle("on", paused);
  }
  if (bar) bar.classList.toggle("on", paused);
  const add = $("#btnAdd"), dl = $("#btnDl");
  if (add) add.disabled = paused || add.dataset.n === "0";
  if (dl) dl.disabled = paused || dl.dataset.n === "0";
}
async function setPaused(on, pushServer) {
  paused = !!on;
  try { await chrome.storage.local.set({ paused }); } catch (e) {}
  paintPause();
  if (pushServer !== false && hasCred()) {
    try { const r = await api("/api/collect/pause", { method: "POST", body: JSON.stringify({ on: paused }) });
          serverPaused = !!(r && r.paused); } catch (e) {}
  }
  return paused;
}

/* ---------- 版本 / 更新提示 ---------- */
function cmpVer(a, b) {
  const pa = String(a || "").split(".").map(n => parseInt(n, 10) || 0);
  const pb = String(b || "").split(".").map(n => parseInt(n, 10) || 0);
  for (let i = 0; i < Math.max(pa.length, pb.length); i++) {
    const x = pa[i] || 0, y = pb[i] || 0;
    if (x !== y) return x > y ? 1 : -1;
  }
  return 0;
}
function showUpdate(latest, panelVer) {
  const box = $("#upd"), txt = $("#updTxt");
  if (!box || !txt) return;
  if (latest && cmpVer(latest, VER) > 0) {
    box.classList.add("on");
    txt.innerHTML = `发现新版本 <b>v${esc(latest)}</b>（当前 v${esc(VER)}），` +
      `<a href="${DL_URL}" target="_blank" rel="noopener">点这里下载更新</a>，` +
      `然后在 edge://extensions 点「重新加载」。`;
    return;
  }
  if (panelVer && cmpVer(panelVer, VER) > 0) {
    box.classList.add("on");
    txt.innerHTML = `面板已是 <b>v${esc(panelVer)}</b>，扩展还是 v${esc(VER)}：` +
      `<a href="${DL_URL}" target="_blank" rel="noopener">下载新版扩展</a> 后到 edge://extensions 点「重新加载」。`;
    return;
  }
  box.classList.remove("on");
}

/* ---------- 独立版：本地面板 + 本地加入 ---------- */
function openLocal() {
  try { chrome.tabs.create({ url: chrome.runtime.getURL("panel.html") }); }
  catch (e) { msg("打不开本地面板：" + (e.message || e), false); }
}
function bgMsg(m) {
  return new Promise(res => {
    try {
      chrome.runtime.sendMessage(m, r => {
        const err = chrome.runtime.lastError;
        res(err ? { ok: false, error: err.message } : (r || { ok: false }));
      });
    } catch (e) { res({ ok: false, error: String(e && e.message || e) }); }
  });
}
function paintMode(text, kind) {
  const d = $("#modeDot"), t = $("#modeTxt");
  if (d) d.className = "mdot " + (kind || "");
  if (t) t.textContent = text;
}
async function localAddLinks(urls, withDownload) {
  const r = await bgMsg({ type: "kb:localAdd", urls });
  const added = (r && r.added) || [];
  if (!added.length) { localN = ((await bgMsg({ type: "kb:localList" })).items || []).length; paintMode(`独立版 · 本地已收 ${localN} 条（都在清单里了）`, "loc"); return; }
  if (withDownload) for (const u of added) await bgMsg({ type: "kb:localDownload", url: u, title: u });
  localN = ((await bgMsg({ type: "kb:localList" })).items || []).length;
  const done = localN;
  paintMode(`独立版 · 本地已收 ${done} 条${withDownload ? "，正在转换保存" : ""}`, "loc");
  msg(`已收进本机清单 ${added.length} 条${withDownload ? "，正在后台转 Markdown 保存到下载目录" : ""}（点「本地面板」看进度）`, true);
}

/* ---------- 面板接口 ---------- */
function base() { return String(cfg.api || "").replace(/\/+$/, ""); }
function hasCred() { return !!(cfg.token || (cfg.user && cfg.pass)); }
async function api(path, opt) {
  const h = { "Content-Type": "application/json" };
  if (cfg.token) h["X-KB-Token"] = cfg.token;
  else h["Authorization"] = "Basic " + btoa(unescape(encodeURIComponent(cfg.user + ":" + cfg.pass)));
  const r = await fetch(base() + path, Object.assign({}, opt, { headers: h }));
  const t = await r.text();
  let j;
  try { j = JSON.parse(t); } catch (e) { j = { error: t.slice(0, 160) }; }
  if (!r.ok) throw new Error(r.status === 401 ? "令牌不对或已重置" : (j.error || (r.status + " " + r.statusText)));
  return j;
}

/* ---------- 类型判定 ---------- */
function kindOf(url) {
  if (/yuque\.com/i.test(url)) return "语雀";
  if (/mp\.weixin\.qq\.com/i.test(url)) return "公众号";
  if (/\.md($|[?#])/i.test(url)) return "md";
  return "网页";
}
const cls = k => k === "语雀" ? "y" : k === "公众号" ? "w" : k === "md" ? "m" : "";

/* ---------- 来源一：标签页 ---------- */
async function scanTabs() {
  const qq = $("#allWin").checked ? {} : { currentWindow: true };
  const tabs = await chrome.tabs.query(qq);
  const seen = new Set();
  rows = [];
  for (const t of tabs) {
    const u = (t.url || "").split("#")[0];
    if (!RE.test(u + "/")) continue;
    const k = u.replace(/\/+$/, "");
    if (seen.has(k) || skipHit(u)) continue;
    seen.add(k);
    rows.push({ url: u, title: t.title || u, kind: kindOf(u), folder: "" });
  }
  picked = new Set(rows.map(r => r.url));
  return { total: tabs.length, note: `扫到 ${tabs.length} 个标签` };
}

/* ---------- 来源二：收藏夹 ---------- */
async function loadMarks() {
  const tree = await chrome.bookmarks.getTree();
  const out = [], flds = [];
  (function walk(node, path) {
    for (const n of (node.children || [])) {
      if (n.url) {
        if (/^https?:/i.test(n.url) && !skipHit(n.url)) out.push({ url: n.url, title: n.title || n.url, folder: path });
      } else {
        const p = path ? path + "/" + n.title : n.title;
        flds.push({ path: p });
        walk(n, p);
      }
    }
  })(tree[0], "");

  // 去重（同一网址在多个文件夹会重复）
  const seen = new Set();
  marks = [];
  for (const b of out) {
    const k = b.url.replace(/\/+$/, "");
    if (seen.has(k)) continue;
    seen.add(k);
    b.folder = b.folder || "根";
    b.kind = kindOf(b.url);
    marks.push(b);
  }

  // 文件夹下拉：算出含子目录的条数，空文件夹不列
  const cnt = p => marks.filter(b => b.folder === p || b.folder.startsWith(p + "/")).length;
  const opts = flds.map(f => ({ path: f.path, n: cnt(f.path) })).filter(f => f.n > 0);
  const sel = $("#folder");
  sel.innerHTML = `<option value="">全部收藏夹（${marks.length}）</option>` +
    opts.map(f => `<option value="${esc(f.path)}">${esc(f.path)}（${f.n}）</option>`).join("");
  return { total: marks.length };
}

function marksIn() {
  return folderPath
    ? marks.filter(b => b.folder === folderPath || b.folder.startsWith(folderPath + "/"))
    : marks.slice();
}

/* ---------- 渲染 ---------- */
const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const visible = () => {
  const kw = q.trim().toLowerCase();
  return kw ? rows.filter(r => (r.title + " " + r.url).toLowerCase().includes(kw)) : rows;
};

function paint(statText) {
  const vis = visible();
  const on = rows.filter(r => picked.has(r.url)).length;
  if (statText) $("#stat").textContent = statText;

  $("#btnAdd").textContent = `加入待处理${on ? "（" + on + "）" : ""}`;
  $("#btnDl").textContent = `加入并下载${on ? "（" + on + "）" : ""}`;
  $("#btnAdd").dataset.n = String(on);
  $("#btnDl").dataset.n = String(on);
  $("#btnAdd").disabled = $("#btnDl").disabled = on === 0 || paused;
  paintPause();
  $("#btnDl").style.display = mode === "marks" ? "none" : "";

  $("#list").innerHTML = vis.length ? vis.map(r => `
    <li>
      <label>
        <input type="checkbox" data-u="${esc(r.url)}" ${picked.has(r.url) ? "checked" : ""}>
        <span class="tt"><b title="${esc(r.title)}">${esc(r.title)}</b><i>${esc(r.url)}</i></span>
      </label>
      <span class="tag ${cls(r.kind)}">${esc(r.kind)}</span>
    </li>`).join("")
    : `<li class="hint" style="border:0;color:var(--dim)">${mode === "marks"
      ? "这个文件夹（或当前搜索词）下没有可导入的网址。"
      : "当前没有语雀/公众号标签页。先把要采集的文章在浏览器里打开，再点右上角 ↻。"}</li>`;

  $("#list").querySelectorAll("input[type=checkbox]").forEach(cb => {
    cb.onchange = () => {
      cb.checked ? picked.add(cb.dataset.u) : picked.delete(cb.dataset.u);
      syncAll();
      paint();
    };
  });
  syncAll();
}

function syncAll() {
  const box = $("#allBox");
  const vis = visible().map(r => r.url);
  const onVis = vis.filter(u => picked.has(u));
  box.checked = vis.length > 0 && onVis.length === vis.length;
  box.indeterminate = onVis.length > 0 && onVis.length < vis.length;
  box.disabled = vis.length === 0;
}

function msg(text, ok) {
  const m = $("#msg");
  m.textContent = text;
  m.className = "msg on " + (ok ? "ok" : "err");
  clearTimeout(m._t);
  m._t = setTimeout(() => { m.className = "msg"; }, 6000);
}

/* ---------- 动作 ---------- */
async function addLinks(withDownload) {
  if (paused) return msg("采集已暂停：先点右上角「▶ 开启」", false);
  const urls = rows.filter(r => picked.has(r.url)).map(r => r.url);
  if (!urls.length) return msg("先勾选要采集的条目", false);
  $("#btnAdd").disabled = $("#btnDl").disabled = true;
  if (!serverOk) {          /* 独立版：直接进本机清单 / 本地转换 */
    try { await localAddLinks(urls, withDownload); }
    catch (e) { msg("失败：" + (e.message || e), false); }
    finally { $("#btnAdd").disabled = $("#btnDl").disabled = false; paint(); }
    return;
  }
  try {
    const r = await api("/api/links/add", { method: "POST", body: JSON.stringify({ urls: urls.join("\n") }) });
    if (r && r.paused) { serverPaused = true; paused = true; paintPause(); throw new Error(r.error || "采集已暂停"); }
    const added = r.added || [], skipped = r.skipped || [];
    let text = `已加入 ${added.length} 条` + (skipped.length ? `，跳过 ${skipped.length} 条（重复或无效）` : "");
    if (withDownload && added.length) {
      let okn = 0, err = "";
      for (const u of added) {
        try { await api("/api/links/download", { method: "POST", body: JSON.stringify({ url: u }) }); okn++; }
        catch (e) { err = e.message; }
      }
      text += `；已开始下载 ${okn} 条` + (err ? `，${added.length - okn} 条没能下载：${err}` : "");
    }
    msg(text, true);
    setTimeout(() => window.close(), 1800);
  } catch (e) {
    msg("失败：" + e.message, false);
    $("#btnAdd").disabled = $("#btnDl").disabled = false;
  }
}

async function testConn() {
  $("#dot").className = "dot";
  const host = String(cfg.api || "").replace(/^https?:\/\//, "");
  if (!hasCred()) {
    serverOk = false;
    $("#dot").className = "dot on";
    localN = ((await bgMsg({ type: "kb:localList" })).items || []).length;
    paintMode(`独立版 · 本地保存（未连服务器）· 已收 ${localN} 条`, "loc");
    return "独立版：不连服务器，点「加入」就收进本机清单，「加入并下载」直接转 Markdown 存本地";
  }
  try {
    const r = await api("/api/links/ping");
    serverOk = true;
    $("#dot").className = "dot on";
    /* 版本对齐：面板那边期望的扩展版本比本机新 → 顶部提示更新 */
    showUpdate(r.ext_ver, r.ver);
    /* 暂停状态以面板为准（面板点了暂停，这里跟着变） */
    if (typeof r.paused === "boolean" && r.paused !== paused) {
      serverPaused = r.paused;
      paused = r.paused;
      try { await chrome.storage.local.set({ paused }); } catch (e) {}
      paintPause();
    } else if (typeof r.paused === "boolean") serverPaused = r.paused;
    paintMode(`服务器版 · 已连接 ${host} · 清单 ${r.links} 条${paused ? " · 已暂停" : ""}`, "srv");
    return `已连接 · 清单现有 ${r.links} 条${paused ? " · 采集已暂停" : ""}`;
  } catch (e) {
    serverOk = false;
    $("#dot").className = "dot on";
    localN = ((await bgMsg({ type: "kb:localList" })).items || []).length;
    paintMode(`独立版 · 连不上面板，改用本地保存 · 已收 ${localN} 条`, "off");
    return "连不上面板，已自动切到独立版（本地保存）";
  }
}

/* ---------- 切换来源 ---------- */
async function setMode(m) {
  mode = m;
  $("#mTabs").classList.toggle("on", m === "tabs");
  $("#mMarks").classList.toggle("on", m === "marks");
  $("#markBar").classList.toggle("on", m === "marks");
  $("#allRow").classList.toggle("on", m === "marks");
  $("#allWin").parentElement.style.display = m === "tabs" ? "" : "none";
  picked = new Set();
  if (m === "tabs") {
    const r = await scanTabs();
    paint(`${r.note}，其中 ${rows.length} 条语雀/公众号`);
  } else {
    const r = await loadMarks();
    rows = marksIn();
    paint(`收藏夹共 ${r.total} 条 · 当前文件夹 ${rows.length} 条`);
  }
  const t = await testConn();
  $("#stat").textContent = $("#stat").textContent + " · " + t;
}

/* ---------- 启动 ---------- */
(async function init() {
  const elVer = $("#ver");
  if (elVer) elVer.textContent = "v" + VER;
  cfg = await loadCfg();
  skip = ((await chrome.storage.local.get("kbSkip")).kbSkip || DEF_SKIP).map(String);
  paused = !!(await chrome.storage.local.get("paused")).paused;
  paintPause();
  $("#api").value = cfg.api;
  $("#skip").value = skip.join(", ");
  $("#token").value = cfg.token || "";
  $("#user").value = cfg.user;
  $("#pass").value = cfg.pass;
  $("#allWin").checked = !!(await chrome.storage.local.get("allWin")).allWin;
  const curDir = normDir((await chrome.storage.local.get("dir")).dir);
  if ($("#dir")) $("#dir").value = curDir;
  if ($("#dirTip")) $("#dirTip").textContent = curDir;
  await ensureToken();
  $("#token").value = cfg.token || "";

  $("#btnSet").onclick = () => $("#set").classList.toggle("on");
  $("#btnSave").onclick = async () => {
    cfg.api = $("#api").value.trim() || DEF.api;
    cfg.token = $("#token").value.trim();
    cfg.user = $("#user").value.trim() || DEF.user;
    cfg.pass = $("#pass").value;
    skip = ($("#skip").value || "").split(/[,，\s]+/).map(s => s.trim()).filter(Boolean);
    if (!skip.length) { skip = DEF_SKIP.slice(); $("#skip").value = skip.join(", "); }
    await saveCfg();
    if ((await testConn()).indexOf("已连接") === 0) { $("#set").classList.remove("on"); paint(); }
  };
  $("#btnRe").onclick = () => setMode(mode);
  $("#btnPause").onclick = () => setPaused(!paused);
  const rb = $("#btnResume");
  if (rb) rb.onclick = () => setPaused(false);
  $("#btnAdd").onclick = () => addLinks(false);
  $("#btnDl").onclick = () => addLinks(true);
  /* 面板入口：连上服务器就开服务器面板，否则开内嵌的本地面板 */
  $("#btnPanel").onclick = () => { if (serverOk) chrome.tabs.create({ url: base() + "/" }); else openLocal(); };
  const lb = $("#btnLocal");
  if (lb) lb.onclick = openLocal;
  const lp = $("#btnLocalPanel");
  if (lp) lp.onclick = openLocal;
  $("#allWin").onchange = async () => { await saveCfg(); paint(await scanTabs().then(r => `${r.note}，其中 ${rows.length} 条语雀/公众号`)); };

  $("#mTabs").onclick = () => setMode("tabs");
  $("#mMarks").onclick = () => setMode("marks");

  // 下拉/搜索：只影响当前列出与勾选，不重新读书签
  $("#folder").onchange = () => {
    folderPath = $("#folder").value;
    rows = marksIn();
    picked = new Set();
    paint(`文件夹 ${folderPath || "全部"} · ${rows.length} 条`);
  };
  $("#q").oninput = () => { q = $("#q").value; paint(); };
  $("#allBox").onchange = () => {
    const on = $("#allBox").checked;
    visible().forEach(r => on ? picked.add(r.url) : picked.delete(r.url));
    paint();
  };

  await setMode("tabs");
})();