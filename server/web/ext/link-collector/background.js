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

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  const d = msg || {};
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