/* 知识库链接采集器 —— 两种来源：当前窗口标签页 / 浏览器收藏夹（按文件夹）
 * 都送往面板 /api/links/add，默认只入「待处理」。
 */
const DEF = { api: "http://192.168.7.130:8090", user: "admin", pass: "" };
const DEF_SKIP = ["192.168.7.130", "localhost", "127.0.0.1"];
const RE = /^https?:\/\/(?:[^/]+\.)?(?:yuque\.com|mp\.weixin\.qq\.com)\//i;

let cfg = Object.assign({}, DEF);
let skip = DEF_SKIP.slice();  // 不采集的站点
let mode = "tabs";            // tabs | marks
let rows = [];                // [{url,title,kind,folder}]
let picked = new Set();
let marks = [];               // 全部书签
let folderPath = "";          // "" = 全部
let q = "";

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
  return chrome.storage.local.set({
    api: cfg.api, user: cfg.user, pass: cfg.pass, token: cfg.token, allWin: $("#allWin").checked,
    kbSkip: skip.length ? skip : DEF_SKIP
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
  $("#btnAdd").disabled = $("#btnDl").disabled = on === 0;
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
  const urls = rows.filter(r => picked.has(r.url)).map(r => r.url);
  if (!urls.length) return msg("先勾选要采集的条目", false);
  $("#btnAdd").disabled = $("#btnDl").disabled = true;
  try {
    const r = await api("/api/links/add", { method: "POST", body: JSON.stringify({ urls: urls.join("\n") }) });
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
  if (!hasCred()) {
    $("#dot").className = "dot err";
    $("#set").classList.add("on");
    return "还没填令牌：打开一次知识库面板会自动同步过来；也可以从面板「运行监控 → 扩展连接」复制过来粘上";
  }
  try {
    const r = await api("/api/links/ping");
    $("#dot").className = "dot on";
    return `已连接 · 清单现有 ${r.links} 条`;
  } catch (e) {
    $("#dot").className = "dot err";
    return "连不上面板：" + e.message;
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
  cfg = await loadCfg();
  skip = ((await chrome.storage.local.get("kbSkip")).kbSkip || DEF_SKIP).map(String);
  $("#api").value = cfg.api;
  $("#skip").value = skip.join(", ");
  $("#token").value = cfg.token || "";
  $("#user").value = cfg.user;
  $("#pass").value = cfg.pass;
  $("#allWin").checked = !!(await chrome.storage.local.get("allWin")).allWin;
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
    if ((await testConn()).startsWith("已连接")) { $("#set").classList.remove("on"); paint(); }
  };
  $("#btnRe").onclick = () => setMode(mode);
  $("#btnAdd").onclick = () => addLinks(false);
  $("#btnDl").onclick = () => addLinks(true);
  $("#btnPanel").onclick = () => chrome.tabs.create({ url: base() + "/" });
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