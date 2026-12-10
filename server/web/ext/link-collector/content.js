/* 知识库链接采集器 · 页面嗅探 + 面板桥
 * 1) 在 <html> 打标记 data-kb-link-collector="1"，让面板知道扩展已装。
 * 2) 嗅探当前页：语雀 / 公众号 / .md / GitHub 文档 / 有正文的普通网页，
 *    命中且没发过，就自动 POST 到面板 /api/links/add（进「待处理」），右下角给一条提示。
 * 3) 响应面板页面的 postMessage（setToken / bookmarks / archiveMarks / ping）。
 * 只判断页面类型和正文长度，不上传页面内容、不改页面其它部分。
 */
(function () {
  try {
    document.documentElement.setAttribute("data-kb-link-collector", "1");
  } catch (e) {}

  /* ---------------- 面板桥（面板页 ↔ 内容脚本） ---------------- */
  function reply(payload) {
    try { window.postMessage(Object.assign({ src: "kb-ext" }, payload), "*"); } catch (e) {}
  }
  var VER = (function () {
    try { return (chrome.runtime.getManifest() || {}).version || ""; } catch (e) { return ""; }
  })();

  window.addEventListener("message", function (ev) {
    if (ev.source !== window) return;
    var d = ev.data;
    if (!d || d.src !== "kb-panel") return;
    var id = d.id || "";
    if (d.type === "setToken") {
      chrome.runtime.sendMessage({ type: "kb:setToken", token: d.token, api: d.api, skip: d.skip }, function (r) {
        reply({ id: id, type: "setToken", ok: !!(r && r.ok), cfg: (r && r.cfg) || {} });
      });
    } else if (d.type === "bookmarks") {
      chrome.runtime.sendMessage({ type: "kb:bookmarks" }, function (r) {
        reply({ id: id, type: "bookmarks", ok: !!(r && r.ok), tree: (r && r.tree) || [], error: (r && r.error) || "" });
      });
    } else if (d.type === "archiveMarks") {
      chrome.runtime.sendMessage({ type: "kb:archiveMarks", urls: d.urls || [] }, function (r) {
        reply({ id: id, type: "archiveMarks", ok: !!(r && r.ok), moved: (r && r.moved) || 0,
                missing: (r && r.missing) || 0, folder: (r && r.folder) || "",
                error: (r && r.error) || "" });
      });
    } else if (d.type === "ping") {
      chrome.runtime.sendMessage({ type: "kb:getCfg" }, function (r) {
        reply({ id: id, type: "ping", ok: !!(r && r.ok), cfg: (r && r.cfg) || {}, version: VER });
      });
    }
  });

  /* ---------------- 页面嗅探 ---------------- */
  var CHIP_ID = "kb-sniff-chip";
  var busy = false;

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  function chip(text, api) {
    var el = document.getElementById(CHIP_ID);
    if (!el) {
      el = document.createElement("div");
      el.id = CHIP_ID;
      el.style.cssText = [
        "position:fixed", "right:16px", "bottom:16px", "z-index:2147483647",
        "max-width:330px", "padding:10px 12px", "border-radius:12px",
        "background:#1b1f2a", "color:#e8edf7", "border:1px solid #2c3444",
        "box-shadow:0 10px 30px rgba(0,0,0,.38)",
        "font:13px/1.55 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif"
      ].join(";");
      document.documentElement.appendChild(el);
    }
    el.innerHTML =
      '<div style="display:flex;gap:9px;align-items:flex-start">' +
      '<span style="font-size:15px;line-height:1.2">📥</span>' +
      '<div style="flex:1;min-width:0">' + text + '</div>' +
      '<span id="' + CHIP_ID + '-x" style="cursor:pointer;opacity:.55;padding:0 2px">✕</span>' +
      "</div>";
    var x = document.getElementById(CHIP_ID + "-x");
    if (x) x.onclick = function () { el.remove(); };
    var a = document.getElementById(CHIP_ID + "-go");
    if (a && api) a.onclick = function (e) {
      e.preventDefault();
      window.open(api + "/", "_blank", "noopener");
    };
    setTimeout(function () {
      var cur = document.getElementById(CHIP_ID);
      if (cur) cur.remove();
    }, 9000);
  }

  function sniff() {
    var u = location.href.split("#")[0];
    if (!/^https?:/i.test(u)) return null;

    if (/^https?:\/\/github\.com\/[^/]+\/[^/]+\/blob\/[^/]+\/.+\.(md|markdown)([?#].*)?$/i.test(u))
      return { url: u, kind: "md", why: "GitHub 的 Markdown 文档" };
    if (/^https?:\/\/raw\.githubusercontent\.com\/.+\.(md|markdown)$/i.test(u))
      return { url: u, kind: "md", why: "Markdown 原文" };
    if (/\.md($|[?#])/i.test(u))
      return { url: u, kind: "md", why: ".md 文档" };
    if (/yuque\.com/i.test(u))
      return { url: u, kind: "语雀", why: "语雀文档" };
    if (/mp\.weixin\.qq\.com/i.test(u))
      return { url: u, kind: "公众号", why: "公众号文章" };

    // 普通正文页：有文章容器或足够长的正文 + 有标题，且不是站点首页
    var art = document.querySelector(
      "article, main, .markdown-body, #js_content, .article-content, .post-content, .entry-content, .content-body"
    );
    var box = art || document.body;
    var txt = ((box && (box.innerText || box.textContent)) || "").trim();
    var depth = location.pathname.split("/").filter(Boolean).length;
    var hasHead = !!(art && art.querySelector("h1, h2, h3")) || !!document.querySelector("h1, h2");
    if (txt.length >= 1200 && depth >= 1 && hasHead)
      return { url: u, kind: "网页", why: "正文页，可转成 Markdown" };
    return null;
  }

  var DEF_SKIP = ["192.168.7.130", "localhost", "127.0.0.1"];

  function skipHit(u, list) {
    var s = String(u || "").toLowerCase();
    if (!s) return false;
    var h = "";
    try { h = new URL(s).hostname.toLowerCase(); } catch (e) {}
    return (list && list.length ? list : DEF_SKIP).some(function (x) {
      x = String(x || "").trim().toLowerCase();
      if (!x) return false;
      if (x.indexOf("*.") === 0) return h.slice(-(x.length - 1)) === x.slice(1);
      if (x.indexOf("://") >= 0) return s.indexOf(x) === 0;
      return h === x || h.slice(-(x.length + 1)) === "." + x || s.indexOf(x) === 0;
    });
  }

  function getCfg() {
    return chrome.storage.local.get(["api", "token", "kbSent", "kbSkip"]).then(function (st) {
      return {
        api: String(st.api || "").replace(/\/+$/, ""),
        token: st.token || "",
        sent: Array.isArray(st.kbSent) ? st.kbSent : [],
        skip: Array.isArray(st.kbSkip) && st.kbSkip.length ? st.kbSkip : DEF_SKIP
      };
    });
  }

  function markSent(u, sent) {
    var arr = sent.filter(function (x) { return x !== u; });
    arr.push(u);
    return chrome.storage.local.set({ kbSent: arr.slice(-800) });
  }

  function run() {
    if (busy) return;
    busy = true;
    var hit = null;
    try { hit = sniff(); } catch (e) { hit = null; }
    if (!hit) { busy = false; return; }

    getCfg().then(function (c) {
      // 没连面板、或者在面板自己身上，就不打扰
      if (!c.api || !c.token || location.origin === c.api) return null;
      if (c.sent.indexOf(hit.url) >= 0) return null;
      // 白名单：面板自己、服务器站点这些不采集
      if (skipHit(hit.url, c.skip)) return null;

      // .md / GitHub 文档：让后台直接把原文推上去（服务器常常连不上 GitHub）
      if (hit.kind === "md") {
        return new Promise(function (res) {
          chrome.runtime.sendMessage({ type: "kb:pushMd", url: hit.url, title: document.title },
            function (r) { res(r || {}); });
        }).then(function (r) {
          if (!r || !r.ok) return false;
          return markSent(hit.url, c.sent).then(function () {
            chip("原文已入库：" + esc(hit.why) + "（" + (r.chars || 0) + " 字）" +
              '<br><span style="opacity:.7">' + esc(r.path || "") + '</span>' +
              '<br><a id="' + CHIP_ID + '-go" href="' + esc(c.api) + '" style="color:#8fb4ff">打开采集归档 →</a>', c.api);
          });
        }).catch(function () { return false; }).then(function (done) {
          if (done) return null;
          return addOnly();
        });
      }
      return addOnly();

      function addOnly() {
        return fetch(c.api + "/api/links/add", {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-KB-Token": c.token },
          body: JSON.stringify({ urls: hit.url })
        }).then(function (r) {
          return r.json().catch(function () { return {}; }).then(function (j) {
            if (!r.ok) {
              chip("采集器：面板返回 " + r.status + "，令牌可能失效。" +
                '<a id="' + CHIP_ID + '-go" href="' + esc(c.api) + '" style="color:#8fb4ff">去面板看看 →</a>', c.api);
              return null;
            }
            var added = (j.added || []).length;
            return markSent(hit.url, c.sent).then(function () {
              chip("已收进待处理：" + esc(hit.why) + (added ? "" : "（清单里已经有了）") +
                '<br><a id="' + CHIP_ID + '-go" href="' + esc(c.api) + '" style="color:#8fb4ff">打开采集归档 →</a>', c.api);
            });
          });
        });
      }
    }).catch(function () {
      /* 面板没开、网络不通就安静退场 */
    }).then(function () { busy = false; });
  }

  // 页面可能还在渲染，晚一点再看；同一页只跑一次
  setTimeout(run, 1200);
})();