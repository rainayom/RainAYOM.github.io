/* 知识库链接采集器 —— 抓当前窗口所有标签，挑出语雀/公众号，送给面板 /api/links */
const DEF = { api: "http://192.168.7.130:8090", user: "admin", pass: "" };
const RE = /^https?:\/\/(?:[^/]+\.)?(?:yuque\.com|mp\.weixin\.qq\.com)\//i;

let cfg = Object.assign({}, DEF);
let rows = [];          // [{url,title,kind,tabId}]
let picked = new Set();

const $ = s => document.querySelector(s);

/* ---------- 配置 ---------- */
async function loadCfg() {
  const st = await chrome.storage.local.get(["api", "user", "pass", "allWin"]);
  if (st && st.api) return Object.assign({}, DEF, st);
  // 首次运行：读同目录 config.json（安装脚本会写）
  try {
    const r = await fetch(chrome.runtime.getURL("config.json"));
    if (r.ok) return Object.assign({}, DEF, await r.json());
  } catch (e) { /* 没有就算了 */ }
  return Object.assign({}, cfg);
}
function saveCfg() {
  return chrome.storage.local.set({
    api: cfg.api, user: cfg.user, pass: cfg.pass, allWin: $("#allWin").checked
  });
}

/* ---------- 面板接口 ---------- */
function base() { return String(cfg.api || "").replace(/\/+$/, ""); }
async function api(path, opt) {
  const r = await fetch(base() + path, Object.assign({}, opt, {
    headers: {
      "Authorization": "Basic " + btoa(unescape(encodeURIComponent(cfg.user + ":" + cfg.pass))),
      "Content-Type": "application/json"
    }
  }));
  const t = await r.text();
  let j;
  try { j = JSON.parse(t); } catch (e) { j = { error: t.slice(0, 160) }; }
  if (!r.ok) throw new Error(j.error || (r.status + " " + r.statusText));
  return j;
}

/* ---------- 抓标签 ---------- */
function kindOf(url) {
  if (/yuque\.com/i.test(url)) return "语雀";
  if (/mp\.weixin\.qq\.com/i.test(url)) return "公众号";
  return "";
}
async function scan() {
  const q = $("#allWin").checked ? {} : { currentWindow: true };
  const tabs = await chrome.tabs.query(q);
  const seen = new Set();
  rows = [];
  for (const t of tabs) {
    const u = (t.url || "").split("#")[0];
    if (!RE.test(u + "/")) continue;          // 统一按「域名 + /」判定，避免边界误差
    const k = u.replace(/\/+$/, "");
    if (seen.has(k)) continue;
    seen.add(k);
    rows.push({ url: u, title: t.title || u, kind: kindOf(u), tabId: t.id });
  }
  picked = new Set(rows.map(r => r.url));    // 默认全选
  return tabs.length;
}

/* ---------- 渲染 ---------- */
function paint(total) {
  const on = rows.filter(r => picked.has(r.url)).length;
  $("#stat").textContent = total == null
    ? `${rows.length} 条可采集`
    : `扫到 ${total} 个标签，其中 ${rows.length} 条语雀/公众号`;
  $("#btnAdd").textContent = `加入待处理${on ? "（" + on + "）" : ""}`;
  $("#btnDl").textContent = `加入并下载${on ? "（" + on + "）" : ""}`;
  $("#btnAdd").disabled = $("#btnDl").disabled = on === 0;
  $("#list").innerHTML = rows.length ? rows.map(r => `
    <li>
      <label>
        <input type="checkbox" data-u="${esc(r.url)}" ${picked.has(r.url) ? "checked" : ""}>
        <span class="tt"><b title="${esc(r.title)}">${esc(r.title)}</b><i>${esc(r.url)}</i></span>
      </label>
      <span class="tag ${r.kind === "语雀" ? "y" : "w"}">${r.kind}</span>
    </li>`).join("")
    : `<li class="hint" style="border:0;color:var(--dim)">当前没有语雀/公众号标签页。先把要采集的文章在浏览器里打开，再点右上角 ↻。</li>`;
  $("#list").querySelectorAll("input[type=checkbox]").forEach(cb => {
    cb.onchange = () => {
      cb.checked ? picked.add(cb.dataset.u) : picked.delete(cb.dataset.u);
      paint();
    };
  });
}
const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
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
  if (!urls.length) return msg("先勾选要采集的标签", false);
  $("#btnAdd").disabled = $("#btnDl").disabled = true;
  try {
    const r = await api("/api/links/add", { method: "POST", body: JSON.stringify({ urls: urls.join("\n") }) });
    const added = r.added || [], skipped = r.skipped || [];
    let text = `已加入 ${added.length} 条` + (skipped.length ? `，跳过 ${skipped.length} 条（重复或不支持）` : "");
    if (withDownload && added.length) {
      let okn = 0, err = "";
      for (const u of added) {
        try { await api("/api/links/download", { method: "POST", body: JSON.stringify({ url: u }) }); okn++; }
        catch (e) { err = e.message; }
      }
      text += `；已开始下载 ${okn} 条` + (err ? `，${added.length - okn} 条失败：${err}` : "");
    }
    msg(text, true);
    setTimeout(() => window.close(), 1600);
  } catch (e) {
    msg("失败：" + e.message, false);
    $("#btnAdd").disabled = $("#btnDl").disabled = false;
  }
}

async function testConn() {
  $("#dot").className = "dot";
  $("#stat").textContent = "正在连接面板…";
  try {
    const r = await api("/api/links/ping");
    $("#dot").className = "dot on";
    $("#stat").textContent = `已连接 · 清单现有 ${r.links} 条`;
    return true;
  } catch (e) {
    $("#dot").className = "dot err";
    $("#stat").textContent = "连不上面板：" + e.message;
    return false;
  }
}

/* ---------- 启动 ---------- */
(async function init() {
  cfg = await loadCfg();
  $("#api").value = cfg.api;
  $("#user").value = cfg.user;
  $("#pass").value = cfg.pass;
  $("#allWin").checked = !!(await chrome.storage.local.get("allWin")).allWin;

  $("#btnSet").onclick = () => $("#set").classList.toggle("on");
  $("#btnSave").onclick = async () => {
    cfg.api = $("#api").value.trim() || DEF.api;
    cfg.user = $("#user").value.trim() || DEF.user;
    cfg.pass = $("#pass").value;
    await saveCfg();
    if (await testConn()) { $("#set").classList.remove("on"); paint(); }
  };
  $("#btnRe").onclick = async () => { paint(await scan()); await testConn(); };
  $("#btnAdd").onclick = () => addLinks(false);
  $("#btnDl").onclick = () => addLinks(true);
  $("#btnPanel").onclick = () => chrome.tabs.create({ url: base() + "/" });
  $("#allWin").onchange = async () => { await saveCfg(); paint(await scan()); };

  const total = await scan();
  const ok = await testConn();
  if (ok) paint(total);
})();