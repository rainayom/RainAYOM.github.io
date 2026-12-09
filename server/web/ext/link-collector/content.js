/* 知识库链接采集器 · 面板桥
 * 1) 在页面根节点打标记 data-kb-link-collector="1"，让知识库面板知道扩展已装。
 * 2) 只响应知识库面板页面（同源 postMessage，src = "kb-panel"）的三种请求：
 *      setToken  面板把地址 + 令牌下发过来，存进 chrome.storage
 *      bookmarks 读浏览器收藏夹树，回给页面
 *      ping      回报当前配置（有没有令牌）
 * 不读取页面内容、不注入 UI、不改动 DOM 其它部分。
 */
(function () {
  try {
    document.documentElement.setAttribute("data-kb-link-collector", "1");
  } catch (e) {}

  function reply(payload) {
    try { window.postMessage(Object.assign({ src: "kb-ext" }, payload), "*"); } catch (e) {}
  }

  window.addEventListener("message", function (ev) {
    if (ev.source !== window) return;
    const d = ev.data;
    if (!d || d.src !== "kb-panel") return;
    const id = d.id || "";
    if (d.type === "setToken") {
      chrome.runtime.sendMessage({ type: "kb:setToken", token: d.token, api: d.api }, function (r) {
        reply({ id, type: "setToken", ok: !!(r && r.ok), cfg: (r && r.cfg) || {} });
      });
    } else if (d.type === "bookmarks") {
      chrome.runtime.sendMessage({ type: "kb:bookmarks" }, function (r) {
        reply({ id, type: "bookmarks", ok: !!(r && r.ok), tree: (r && r.tree) || [], error: (r && r.error) || "" });
      });
    } else if (d.type === "archiveMarks") {
      chrome.runtime.sendMessage({ type: "kb:archiveMarks", urls: d.urls || [] }, function (r) {
        reply({ id, type: "archiveMarks", ok: !!(r && r.ok), moved: (r && r.moved) || 0,
                missing: (r && r.missing) || 0, folder: (r && r.folder) || "",
                error: (r && r.error) || "" });
      });
    } else if (d.type === "ping") {
      chrome.runtime.sendMessage({ type: "kb:getCfg" }, function (r) {
        var ver = "";
        try { ver = (chrome.runtime.getManifest() || {}).version || ""; } catch (e) {}
        reply({ id, type: "ping", ok: !!(r && r.ok), cfg: (r && r.cfg) || {}, version: ver });
      });
    }
  });
})();