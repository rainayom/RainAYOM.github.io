/* 知识库链接采集器 · 后台
 * 供面板页面通过 content.js 转发过来：
 *   1) 读浏览器收藏夹整棵树（chrome.bookmarks 只有后台能用）
 *   2) 文档下载归档后，把对应书签挪进「已归档文档 / 微信|语雀」
 *   3) 存面板下发的地址 + 令牌，并回报当前配置
 * 不联网、不采集页面内容。
 */

async function ensureFolder(name, parentId) {
  const kids = await chrome.bookmarks.getChildren(parentId);
  const hit = kids.find(k => !k.url && k.title === name);
  if (hit) return hit.id;
  const made = await chrome.bookmarks.create({ parentId, title: name });
  return made.id;
}

const subName = u => /mp\.weixin\.qq\.com/i.test(u) ? "微信"
  : /yuque\.com/i.test(u) ? "语雀" : "其它";

async function archiveMarks(urls) {
  const norm = u => String(u || "").replace(/\/+$/, "");
  const base = u => norm(String(u || "").split("#")[0].split("?")[0]);
  const want = new Set((urls || []).map(norm).filter(Boolean));
  const wantBase = new Set([...want].map(base));
  if (!want.size) return { ok: true, moved: 0, missing: 0, folder: "" };

  const tree = await chrome.bookmarks.getTree();
  const bar = (tree[0] && tree[0].children || [])[0];
  const barId = bar && bar.id ? bar.id : "1";

  const hits = [];
  const walk = nodes => {
    for (const n of nodes || []) {
      if (n.url) {
        // 精确匹配优先；收藏时带了 ?utm 之类参数的，用去掉参数后的地址再对一次
        if (want.has(norm(n.url)) || wantBase.has(base(n.url))) hits.push(n);
      } else walk(n.children);
    }
  };
  walk(tree);
  if (hits.length && hits.every(h => h.parentId)) {
    // 已经在「已归档文档」下的不再搬
    const topId = await ensureFolder("已归档文档", barId);
    const inside = new Set([topId]);
    const subTree = await chrome.bookmarks.getSubTree(topId);
    const collect = ns => { for (const n of ns || []) { if (!n.url) { inside.add(n.id); collect(n.children); } } };
    collect(subTree[0] && subTree[0].children);
    const left = hits.filter(h => !inside.has(h.parentId));
    if (!left.length) return { ok: true, moved: 0, missing: 0, folder: "已归档文档", already: true };

    const subs = {};
    let moved = 0;
    for (const h of left) {
      const name = subName(h.url);
      if (!subs[name]) subs[name] = await ensureFolder(name, topId);
      try { await chrome.bookmarks.move(h.id, { parentId: subs[name] }); moved++; } catch (e) {}
    }
    return { ok: true, moved, missing: Math.max(0, want.size - hits.length), folder: "已归档文档" };
  }

  return { ok: true, moved: 0, missing: want.size, folder: "已归档文档" };
}

const rawFor = u => {
  const m = String(u || "").match(/^https?:\/\/github\.com\/([^/]+)\/([^/]+)\/blob\/([^/]+)\/(.+)$/i);
  if (!m) return u;
  return "https://raw.githubusercontent.com/" + m[1] + "/" + m[2] + "/" + m[3] + "/" + m[4].split(/[?#]/)[0];
};

/* ================= 独立版：本机采集清单 + 本地下载（不依赖服务器） ================= */
const LOCAL_KEY = "localLinks";
const KIND = u => /yuque\.com/i.test(u) ? "语雀"
  : /mp\.weixin\.qq\.com/i.test(u) ? "公众号"
  : /\.md($|[?#])/i.test(u) ? "md" : "网页";
const normU = u => String(u || "").trim().replace(/#.*$/, "").replace(/\/+$/, "");
const slug = s => (String(s || "").replace(/[\\/:*?"<>|\r\n\t]/g, "_").replace(/\s+/g, " ").trim().slice(0, 60) || "untitled");

async function localGet() {
  const o = await chrome.storage.local.get(LOCAL_KEY);
  return Array.isArray(o[LOCAL_KEY]) ? o[LOCAL_KEY] : [];
}
async function localPut(list) {
  await chrome.storage.local.set({ [LOCAL_KEY]: (list || []).slice(0, 3000) });
}
async function localAdd(urls, opt) {
  const list = await localGet();
  const have = new Set(list.map(i => normU(i.url)));
  const added = [], skipped = [];
  for (const raw of (urls || [])) {
    const u = normU(raw);
    if (!/^https?:\/\//i.test(u) || have.has(u)) { skipped.push(u); continue; }
    const kind = (opt && opt.kind) || KIND(u);
    list.unshift({
      url: u, kind, name: (opt && opt.title) || u, added: Date.now(),
      want: false, downloaded: false, path: "", chars: 0, archived: false, tabId: 0
    });
    have.add(u); added.push(u);
  }
  await localPut(list);
  return { ok: true, added, skipped };
}
async function localMark(url, patch) {
  const u = normU(url);
  const list = await localGet();
  let hit = null;
  for (const it of list) if (normU(it.url) === u) { Object.assign(it, patch || {}); hit = it; }
  if (hit) await localPut(list);
  return hit;
}

function b64utf8(s) {
  const bytes = new TextEncoder().encode(String(s || ""));
  let bin = "";
  const CH = 0x8000;
  for (let i = 0; i < bytes.length; i += CH) {
    bin += String.fromCharCode.apply(null, bytes.subarray(i, i + CH));
  }
  return btoa(bin);
}

/* 保存根目录：设置里可改，默认「知识库采集」 */
const DEF_DIR = "知识库采集";
async function saveRoot() {
  const st = await chrome.storage.local.get(["dir"]);
  let d = String(st.dir || DEF_DIR).trim().replace(/^[\\/]+|[\\/]+$/g, "");
  if (!d || d.length > 60) d = DEF_DIR;
  return d;
}

/* 把 Markdown 存成「<保存目录>/<来源>/<标题>/index.md」 */
async function saveMd(url, title, md, kind) {
  const k = kind || KIND(url);
  const t = String(title || "").trim() || normU(url).split("/").pop() || "未命名";
  const root = await saveRoot();
  const rel = root + "/" + k + "/" + slug(t) + "/index.md";
  const head = ["---", "title: " + t.replace(/\s+/g, " "), "source: " + normU(url),
                "kind: " + k, "date: " + new Date().toISOString().slice(0, 10),
                "from: 链接采集器 独立版", "---", ""].join("\n");
  const text = head + String(md || "").trim() + "\n";
  const dataUrl = "data:text/markdown;charset=utf-8;base64," + b64utf8(text);
  const id = await chrome.downloads.download({ url: dataUrl, filename: rel, saveAs: false, conflictAction: "overwrite" });
  await localMark(url, { downloaded: true, want: false, path: rel, name: t, chars: String(md || "").length, done: Date.now() });
  return { ok: true, path: rel, chars: String(md || "").length, id };
}

/* 点「下载」：md 直接抓原文；网页类开一个后台标签页，交给内容脚本转 Markdown */
async function localDownload(url, title) {
  const u = normU(url);
  const kind = KIND(u);
  await localAdd([u], { kind, title });
  if (kind === "md") {
    try {
      const r = await fetch(rawFor(u), { credentials: "omit" });
      if (!r.ok) return { ok: false, error: "取不到原文（HTTP " + r.status + "）" };
      const txt = await r.text();
      if (!txt || txt.trim().length < 20) return { ok: false, error: "原文太短，可能不是 .md" };
      return await saveMd(u, title || u.split("/").pop(), txt, "md");
    } catch (e) {
      return { ok: false, error: "取原文失败：" + String(e && e.message || e) };
    }
  }
  await localMark(u, { want: true });
  const tab = await chrome.tabs.create({ url: u, active: false });
  await localMark(u, { tabId: tab.id });
  return { ok: true, queued: true, tabId: tab.id, note: "已在后台打开页面，转好会自己保存" };
}

/* 浏览器替服务器取一段 Markdown 原文，直接推到面板（服务器连不上 GitHub 时的兜底） */
async function pushMd(url, title) {
  const st = await chrome.storage.local.get(["api", "token", "paused"]);
  if (st.paused) return { ok: false, error: "采集已暂停" };
  const api = String(st.api || "").replace(/\/+$/, "");
  if (!api || !st.token) return { ok: false, error: "还没配面板地址或令牌" };
  const raw = rawFor(url);
  const cands = [raw, raw.replace("raw.githubusercontent.com", "raw.gitmirror.com")];
  let text = "";
  for (const c of cands) {
    try {
      const r = await fetch(c, { credentials: "omit" });
      if (!r.ok) continue;
      const t = await r.text();
      if (t && t.trim().length > 40) { text = t; break; }
    } catch (e) {}
  }
  if (!text) return { ok: false, error: "取不到 Markdown 原文" };
  const r2 = await fetch(api + "/api/web/upload", {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-KB-Token": st.token },
    body: JSON.stringify({ url, title: title || "", md: text })
  });
  const j = await r2.json().catch(() => ({}));
  if (!r2.ok || !j.ok) return { ok: false, error: j.error || ("面板返回 " + r2.status) };
  return { ok: true, path: j.path || "", chars: j.chars || text.length };
}

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  const d = msg || {};
  /* ---- 独立版：本机清单 / 本地保存 ---- */
  if (d.type === "kb:localList") {
    localGet().then(list => sendResponse({ ok: true, items: list })).catch(e => sendResponse({ ok: false, error: String(e && e.message || e) }));
    return true;
  }
  if (d.type === "kb:localAdd") {
    localAdd(d.urls || [], { kind: d.kind, title: d.title })
      .then(r => sendResponse(r)).catch(e => sendResponse({ ok: false, error: String(e && e.message || e) }));
    return true;
  }
  if (d.type === "kb:localDel") {
    (async () => {
      const list = await localGet();
      const gone = new Set((d.urls || []).map(normU));
      await localPut(list.filter(i => !gone.has(normU(i.url))));
      sendResponse({ ok: true });
    })().catch(e => sendResponse({ ok: false, error: String(e && e.message || e) }));
    return true;
  }
  if (d.type === "kb:localDownload") {
    localDownload(d.url, d.title)
      .then(r => sendResponse(r)).catch(e => sendResponse({ ok: false, error: String(e && e.message || e) }));
    return true;
  }
  if (d.type === "kb:localSave") {
    /* 内容脚本把当前页转好的 Markdown 交上来 */
    (async () => {
      const r = await saveMd(d.url, d.title, d.md, d.kind);
      const it = await localMark(d.url, {});
      const tabId = it && it.tabId;
      if (tabId) { try { await chrome.tabs.remove(tabId); } catch (e) {} }
      return r;
    })().then(r => sendResponse(r)).catch(e => sendResponse({ ok: false, error: String(e && e.message || e) }));
    return true;
  }
  if (d.type === "kb:localWant") {
    /* 内容脚本问：这一页是不是等着被下载 */
    (async () => {
      const list = await localGet();
      const u = normU(d.url);
      const it = list.find(x => normU(x.url) === u);
      sendResponse({ ok: true, want: !!(it && it.want), item: it || null });
    })().catch(e => sendResponse({ ok: false, error: String(e && e.message || e) }));
    return true;
  }
  if (d.type === "kb:openLocal") {
    chrome.tabs.create({ url: chrome.runtime.getURL("panel.html") })
      .then(t => sendResponse({ ok: true, tabId: t.id }))
      .catch(e => sendResponse({ ok: false, error: String(e && e.message || e) }));
    return true;
  }
  if (d.type === "kb:pushMd") {
    pushMd(d.url, d.title)
      .then(r => sendResponse(r))
      .catch(e => sendResponse({ ok: false, error: String(e && e.message || e) }));
    return true;
  }
  if (d.type === "kb:archiveMarks") {
    archiveMarks(d.urls)
      .then(r => sendResponse(r))
      .catch(e => sendResponse({ ok: false, error: String(e && e.message || e) }));
    return true;
  }
  if (d.type === "kb:bookmarks") {
    chrome.bookmarks.getTree()
      .then(tree => sendResponse({ ok: true, tree }))
      .catch(e => sendResponse({ ok: false, error: String(e && e.message || e) }));
    return true;
  }
  if (d.type === "kb:setToken") {
    const patch = {};
    if (d.token) patch.token = String(d.token);
    if (d.api) patch.api = String(d.api);
    if (Array.isArray(d.skip) && d.skip.length) patch.kbSkip = d.skip.map(String);
    chrome.storage.local.set(patch)
      .then(() => sendResponse({ ok: true, cfg: patch }))
      .catch(e => sendResponse({ ok: false, error: String(e && e.message || e) }));
    return true;
  }
  if (d.type === "kb:setPause") {
    const on = !!d.on;
    chrome.storage.local.set({ paused: on })
      .then(() => sendResponse({ ok: true, paused: on }))
      .catch(e => sendResponse({ ok: false, error: String(e && e.message || e) }));
    return true;
  }
  if (d.type === "kb:getCfg") {
    chrome.storage.local.get(["api", "user", "pass", "token", "allWin", "paused"])
      .then(cfg => sendResponse({ ok: true, cfg }))
      .catch(e => sendResponse({ ok: false, error: String(e && e.message || e) }));
    return true;
  }
  return false;
});