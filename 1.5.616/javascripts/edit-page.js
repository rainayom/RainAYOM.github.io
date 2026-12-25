/* 编辑本页：右下角胶囊按钮。
   目标随页面来源分流：
     · 局域网（192.168.7.130 / localhost / 127.0.0.1）→ 直接用 md-editor（:8080）
     · 公网（GitHub Pages 等）→ 弹两项：md-editor（内网）/ GitHub 网页编辑
   前提：已用 GitHub 登录（未登录时不显示，登录后自动出现）。 */
(function () {
  "use strict";

  var LAN_HOSTS = ["192.168.7.130", "localhost", "127.0.0.1"];
  var EDIT_PORT = "8080";
  var EDIT_HOST = "192.168.7.130"; // 公网页面上回内网编辑器用的固定地址
  var REPO = "rainayom/RainAYOM.github.io";
  var BRANCH = "main";

  var btn = null;
  var menu = null;

  function isLan() {
    return LAN_HOSTS.indexOf(location.hostname) !== -1;
  }

  /* 源码路径：优先读构建时注入的 meta，兜底按 URL 猜 */
  function sourcePath() {
    var meta = document.querySelector('meta[name="mdg-source"]');
    if (meta && meta.content) return meta.content;
    var segs = location.pathname.split("/").filter(Boolean);
    if (segs.length && /^([0-9]+\.[0-9]+|latest|dev)$/.test(segs[0])) segs.shift();
    if (!segs.length) return "docs/index.md";
    return "docs/" + segs.join("/") + ".md";
  }

  function pagePath() {
    var p = location.pathname || "/";
    try {
      p = decodeURI(decodeURI(p));
    } catch (e) {
      /* 保持原样 */
    }
    return p;
  }

  function editorUrl() {
    var host = isLan() ? location.hostname : EDIT_HOST;
    var u =
      "http://" + host + ":" + EDIT_PORT + "/?url=" + encodeURIComponent(pagePath());
    // from= 记录来源页（含公网 Pages 地址），编辑器「返回」按它跳回原页
    u += "&from=" + encodeURIComponent(location.origin + location.pathname + location.search);
    var token = window.MDGitHub && window.MDGitHub.token;
    if (token) u += "#t=" + encodeURIComponent(token);
    return u;
  }

  function githubUrl() {
    return "https://github.com/" + REPO + "/edit/" + BRANCH + "/" + sourcePath();
  }

  function closeMenu() {
    if (menu) {
      menu.remove();
      menu = null;
    }
    document.removeEventListener("click", onDocClick, true);
  }

  function onDocClick(e) {
    if (menu && !menu.contains(e.target) && e.target !== btn) closeMenu();
  }

  function openMenu() {
    if (menu) {
      closeMenu();
      return;
    }
    menu = document.createElement("div");
    menu.className = "edit-page-menu";
    menu.innerHTML =
      '<a class="edit-page-item" href="' + editorUrl() + '" target="_blank" rel="noopener">' +
      "<strong>md-editor（内网）</strong>" +
      "<span>需能访问 " + EDIT_HOST + ":" + EDIT_PORT + "</span>" +
      "</a>" +
      '<a class="edit-page-item" href="' + githubUrl() + '" target="_blank" rel="noopener">' +
      "<strong>GitHub 网页编辑</strong>" +
      "<span>改完直接提交到 " + BRANCH + " 分支</span>" +
      "</a>";
    document.body.appendChild(menu);
    setTimeout(function () {
      document.addEventListener("click", onDocClick, true);
    }, 0);
  }

  function remove() {
    closeMenu();
    if (btn) {
      btn.remove();
      btn = null;
    }
  }

  function render(authed) {
    if (!authed) {
      remove();
      return;
    }
    if (btn || document.querySelector(".edit-page")) return;

    btn = document.createElement(isLan() ? "a" : "button");
    btn.className = "edit-page";
    btn.title = "编辑本页的 Markdown 源码";
    btn.innerHTML =
      '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">' +
      '<path d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 ' +
      "7.04a1 1 0 0 0 0-1.42l-2.34-2.34a1 1 0 0 0-1.42 0l-1.83 1.83 3.75 " +
      '3.75 2.83-2.83z"/></svg>' +
      "<span>编辑本页</span>";

    if (isLan()) {
      btn.href = editorUrl();
      btn.target = "_blank";
      btn.rel = "noopener";
    } else {
      btn.type = "button";
      btn.addEventListener("click", function (e) {
        e.preventDefault();
        openMenu();
      });
    }
    document.body.appendChild(btn);
  }

  function init() {
    if (window.MDGitHub) {
      window.MDGitHub.onChange(function (s) {
        render(!!s.token);
      });
    } else {
      render(false);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
