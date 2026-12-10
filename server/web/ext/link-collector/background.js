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

/* 浏览器替服务器取一段 Markdown 原文，直接推到面板（服务器连不上 GitHub 时的兜底） */
async function pushMd(url, title) {
  const st = await chrome.storage.local.get(["api", "token"]);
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
  if (d.type === "kb:getCfg") {
    chrome.storage.local.get(["api", "user", "pass", "token", "allWin"])
      .then(cfg => sendResponse({ ok: true, cfg }))
      .catch(e => sendResponse({ ok: false, error: String(e && e.message || e) }));
    return true;
  }
  return false;
});