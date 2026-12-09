/* 知识库链接采集器 · 后台
 * 只做三件事，供面板页面通过 content.js 转发过来：
 *   1) 读浏览器收藏夹整棵树（chrome.bookmarks 只有后台能用）
 *   2) 存面板下发的地址 + 令牌（令牌存 chrome.storage.local）
 *   3) 回报当前配置
 * 不联网、不采集页面内容。
 */
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  const d = msg || {};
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