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

  /* 后台发消息的安全包装：扩展被重载后，旧标签页里的 content script 会失去 runtime，
   直接 sendMessage 会抛 "Extension context invalidated"；这里统一吞掉并回 ok:false，不往控制台抛错。 */
  function sendBg(msg, cb) {
    var done = false;
    var once = function (r) { if (done) return; done = true; try { cb(r || {}); } catch (e) {} };
    try {
      if (!chrome || !chrome.runtime || !chrome.runtime.id) {
        once({ ok: false, error: "扩展已更新，请刷新本页" });
        return;
      }
      chrome.runtime.sendMessage(msg, function (r) {
        var err = "";
        try { err = chrome.runtime.lastError ? chrome.runtime.lastError.message || "" : ""; } catch (e) {}
        once(err ? { ok: false, error: err } : (r || { ok: false }));
      });
    } catch (e) {
      once({ ok: false, error: String((e && e.message) || e) });
    }
  }

  window.addEventListener("message", function (ev) {
    if (ev.source !== window) return;
    var d = ev.data;
    if (!d || d.src !== "kb-panel") return;
    var id = d.id || "";
    if (d.type === "setToken") {
      sendBg({ type: "kb:setToken", token: d.token, api: d.api, skip: d.skip }, function (r) {
        reply({ id: id, type: "setToken", ok: !!r.ok, cfg: r.cfg || {}, error: r.error || "" });
      });
    } else if (d.type === "bookmarks") {
      sendBg({ type: "kb:bookmarks" }, function (r) {
        reply({ id: id, type: "bookmarks", ok: !!r.ok, tree: r.tree || [], error: r.error || "" });
      });
    } else if (d.type === "archiveMarks") {
      sendBg({ type: "kb:archiveMarks", urls: d.urls || [] }, function (r) {
        reply({ id: id, type: "archiveMarks", ok: !!r.ok, moved: r.moved || 0,
                missing: r.missing || 0, folder: r.folder || "", error: r.error || "" });
      });
    } else if (d.type === "setPause") {
      sendBg({ type: "kb:setPause", on: !!d.on }, function (r) {
        reply({ id: id, type: "setPause", ok: !!r.ok, paused: !!r.paused, error: r.error || "" });
      });
    } else if (d.type === "ping") {
      sendBg({ type: "kb:getCfg" }, function (r) {
        reply({ id: id, type: "ping", ok: !!r.ok, cfg: r.cfg || {}, version: VER, error: r.error || "" });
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

  /* ---------------- 独立版：本页转 Markdown（不经过服务器） ---------------- */
  function mdInline(node) {
    var s = "";
    var kids = node.childNodes || [];
    for (var i = 0; i < kids.length; i++) {
      var n = kids[i];
      if (n.nodeType === 3) { s += n.nodeValue.replace(/\s+/g, " "); continue; }
      if (n.nodeType !== 1) continue;
      var t = n.tagName.toLowerCase();
      if (t === "strong" || t === "b") s += "**" + mdInline(n).trim() + "**";
      else if (t === "em" || t === "i") s += "*" + mdInline(n).trim() + "*";
      else if (t === "code") s += "`" + String(n.textContent || "").trim() + "`";
      else if (t === "br") s += "\n";
      else if (t === "a") {
        var h = n.getAttribute("href") || "";
        var tx = mdInline(n).trim();
        s += (h && !/^javascript:/i.test(h)) ? "[" + tx + "](" + h + ")" : tx;
      } else if (t === "img") {
        var src = n.getAttribute("src") || n.getAttribute("data-src") || "";
        if (src && src.indexOf("data:") !== 0) s += "![" + (n.getAttribute("alt") || "") + "](" + src + ")";
      } else s += mdInline(n);
    }
    return s.replace(/[ \t]+/g, " ").replace(/\u00a0/g, " ");
  }

  function mdBlocks(el, out) {
    var kids = el.childNodes || [];
    for (var i = 0; i < kids.length; i++) {
      var n = kids[i];
      if (n.nodeType === 3) { var tt = n.nodeValue.trim(); if (tt) out.push(tt); continue; }
      if (n.nodeType !== 1) continue;
      var t = n.tagName.toLowerCase();
      if (/^(script|style|noscript|svg|iframe|nav|footer|aside|form|button|input|select|textarea)$/.test(t)) continue;
      if (/^h[16]$/.test(t)) {
        var h = mdInline(n).trim();
        if (h) out.push(new Array(parseInt(t[1], 10) + 1).join("#") + " " + h + "\n");
        continue;
      }
      if (t === "p") { var p = mdInline(n).trim(); if (p) out.push(p + "\n"); continue; }
      if (t === "pre") {
        var code = n.querySelector("code") || n;
        var ct = String(code.textContent || "").replace(/\s+$/, "");
        if (ct) out.push("```\n" + ct + "\n```\n");
        continue;
      }
      if (t === "blockquote") {
        var q = mdInline(n).trim();
        if (q) out.push("> " + q.replace(/\n+/g, "\n> ") + "\n");
        continue;
      }
      if (t === "hr") { out.push("---\n"); continue; }
      if (t === "ul" || t === "ol") {
        var idx = 1, lis = n.children || [];
        for (var j = 0; j < lis.length; j++) {
          if ((lis[j].tagName || "").toLowerCase() !== "li") continue;
          var lx = mdInline(lis[j]).replace(/\s+/g, " ").trim();
          if (lx) out.push((t === "ol" ? (idx++) + "." : "-") + " " + lx);
        }
        out.push("");
        continue;
      }
      if (t === "table") {
        var trs = n.querySelectorAll("tr");
        if (trs.length) {
          var rows = [];
          for (var r = 0; r < trs.length; r++) {
            var cells = trs[r].querySelectorAll("th,td"), line = [];
            for (var c = 0; c < cells.length; c++) line.push(mdInline(cells[c]).replace(/\|/g, "\\|").trim());
            rows.push("| " + line.join(" | ") + " |");
            if (r === 0) rows.push("|" + new Array(cells.length + 1).join(" --- |"));
          }
          out.push(rows.join("\n") + "\n");
        }
        continue;
      }
      mdBlocks(n, out);
    }
  }

  function pageMd() {
    var pick = document.querySelector(
      "#js_content, article, main, .markdown-body, .article-content, .post-content, .entry-content, .content-body"
    ) || document.body;
    var out = [];
    try { mdBlocks(pick, out); } catch (e) {}
    var body = out.join("\n").replace(/\n{3,}/g, "\n\n").trim();
    return { title: String(document.title || "").trim(), md: body };
  }

  /* 这一页是不是被本地面板点名要下载：是就转 Markdown 存本地 */
  /* 本地面板点名要这一页（独立版）：不看嗅探判定，直接把正文转 Markdown 存本地 */
  function pageWant() {
    var u = location.href.split("#")[0];
    return new Promise(function (res) {
      sendBg({ type: "kb:localWant", url: u }, function (r) { res(r || {}); });
    }).then(function (r) {
      if (!r || !r.want) return null;
      var p = pageMd();
      if (!p.md || p.md.length < 40) return { ok: false, error: "正文太短（" + (p.md || "").length + " 字）" };
      return new Promise(function (res) {
        sendBg({ type: "kb:localSave", url: u, title: p.title, md: p.md, kind: "网页" }, function (x) { res(x || {}); });
      });
    });
  }

  function localTick(hit) {
    return new Promise(function (res) {
      sendBg({ type: "kb:localWant", url: hit.url }, function (r) { res(r || {}); });
    }).then(function (r) {
      if (!r || !r.want) return null;
      var p = pageMd();
      if (!p.md || p.md.length < 40) return { ok: false, error: "正文太短（" + (p.md || "").length + " 字）" };
      return new Promise(function (res) {
        sendBg({ type: "kb:localSave", url: hit.url, title: p.title, md: p.md, kind: hit.kind }, function (x) { res(x || {}); });
      });
    });
  }
  function localCollect(hit, c) {
    return new Promise(function (res) {
      sendBg({ type: "kb:localAdd", urls: [hit.url], kind: hit.kind, title: document.title || hit.url },
        function (r) { res(r || {}); });
    }).then(function (r) {
      if (!r || !r.ok || !(r.added || []).length) return null;
      return markSent(hit.url, c.sent).then(function () {
        chip("已收进本地面板：" + esc(hit.why) +
          '<br><span style="opacity:.7">独立版 · 链接只存在这台电脑</span>' +
          '<br><a id="' + CHIP_ID + '-local" style="color:#8fb4ff;cursor:pointer">打开本地面板 →</a>');
        var a = document.getElementById(CHIP_ID + "-local");
        if (a) a.onclick = function () { sendBg({ type: "kb:openLocal" }, function () {}); };
        return { ok: true };
      });
    });
  }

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
    try {
      return chrome.storage.local.get(["api", "token", "kbSent", "kbSkip", "paused", "localAuto"]).then(function (st) {
        return {
          api: String(st.api || "").replace(/\/+$/, ""),
          token: st.token || "",
          sent: Array.isArray(st.kbSent) ? st.kbSent : [],
          skip: Array.isArray(st.kbSkip) && st.kbSkip.length ? st.kbSkip : DEF_SKIP,
          paused: !!st.paused,
          localAuto: st.localAuto !== false
        };
      });
    } catch (e) {
      /* 扩展刚被重载时，旧标签页里的 chrome.* 会失效，安静返回空配置 */
      return Promise.resolve({ api: "", token: "", sent: [], skip: DEF_SKIP, paused: false, localAuto: true });
    }
  }

  function markSent(u, sent) {
    var arr = sent.filter(function (x) { return x !== u; });
    arr.push(u);
    try { return chrome.storage.local.set({ kbSent: arr.slice(-800) }); } catch (e) { return Promise.resolve(); }
  }

  function run() {
    if (busy) return;
    busy = true;
    var hit = null;
    try { hit = sniff(); } catch (e) { hit = null; }

    getCfg().then(function (c) {
      // 白名单：面板自己、服务器站点这些不采集
      if (skipHit(location.href, c.skip)) return null;

      // 面板点名要这一页（独立版）：优先于嗅探判定
      return pageWant().then(function (saved) {
        if (saved && saved.ok) {
          chip("已保存到本地（" + (saved.chars || 0) + " 字）" +
            '<br><span style="opacity:.7">' + esc(saved.path || "") + '</span>');
          return { ok: true };
        }
        if (!hit) return null;
        return afterHit(c, hit);
      });
    }).catch(function () {
      /* 面板没开、网络不通就安静退场 */
    }).then(function () { busy = false; });

    function afterHit(c, hit) {
      return localTick(hit).then(function (saved) {
        if (saved && saved.ok) {
          chip("已保存到本地：" + esc(hit.why) + "（" + (saved.chars || 0) + " 字）" +
            '<br><span style="opacity:.7">' + esc(saved.path || "") + '</span>');
          return { ok: true };
        }

        // 没连面板、或者在面板自己身上：独立版直接收进本机清单
        if (!c.api || !c.token || location.origin === c.api) {
          if (!c.localAuto || c.paused) return null;
          if (c.sent.indexOf(hit.url) >= 0) return null;
          return localCollect(hit, c);
        }
        // 已暂停采集：什么都不收，也不弹提示
        if (c.paused) return null;
        if (c.sent.indexOf(hit.url) >= 0) return null;
        return serverFlow(c);
      });
    }

      function serverFlow(c) {
        // .md / GitHub 文档：让后台直接把原文推上去（服务器常常连不上 GitHub）
        if (hit.kind === "md") {
          return new Promise(function (res) {
            sendBg({ type: "kb:pushMd", url: hit.url, title: document.title }, function (r) { res(r || {}); });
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
      }
  }

  // 页面可能还在渲染，晚一点再看；同一页只跑一次
  setTimeout(run, 1200);
})();