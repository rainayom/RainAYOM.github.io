/* 侧边栏「首页 / 目录」头部 + 目录树展开状态记忆 + 定位当前文档
   配合 stylesheets/kb-nav.css 使用：
   - 首页：回到当前知识库首页
   - 目录：下面的文档树；右侧两个按钮是「定位当前文档」和一键 展开/折叠
   - 展开状态按「知识库」分开记，翻页后原样还原；新建的知识库第一次进来默认全开
   状态存法：{"v":3,"open":[key...],"closed":[key...]}；key 取分组指向的页面地址，
   不是 __nav_4_2 这种位置编号，所以新建知识库、调整目录顺序都不会串。 */
(function () {
  "use strict";

  var ICONS = {
    home:
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.2 2.6 11.2h2.5v9.2h5.3v-5.8h3.2v5.8h5.3v-9.2h2.5z"/></svg>',
    list:
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5.2h2v1.9H3zm0 5.9h2v1.9H3zm0 5.9h2v1.9H3zM8 5.2h13v1.9H8zm0 5.9h13v1.9H8zm0 5.9h13v1.9H8z"/></svg>',
    locate:
      '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="12" r="6.4"/><circle cx="12" cy="12" r="1.9" fill="currentColor" stroke="none"/><path d="M12 2.4v3.1M12 18.5v3.1M2.4 12h3.1M18.5 12h3.1"/></svg>',
    /* 一个按钮两种形态：全部收起时显示「展开全部」，否则显示「全部折叠」 */
    expand:
      '<svg class="kb-ic-expand" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M9.5 5.4h11.5M9.5 12h11.5M9.5 18.6h11.5"/><path d="M3.4 8.6 7.4 12l-4 3.4Z" fill="currentColor" stroke-width="1.2" stroke-linejoin="round"/></svg>',
    collapse:
      '<svg class="kb-ic-collapse" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M9.5 4.8h11.5M2.5 12h18.5M9.5 19.2h11.5"/><path d="M2.6 3.2h4.6L4.9 6.4Z" fill="currentColor" stroke-width="1.1" stroke-linejoin="round"/><path d="M2.6 17.6h4.6L4.9 20.8Z" fill="currentColor" stroke-width="1.1" stroke-linejoin="round"/></svg>'
  };

  function nav() {
    return document.querySelector(".md-nav--primary");
  }

  function isToc(el) {
    return !!(el && el.closest(".md-nav--secondary"));
  }

  // 只取左侧目录树的分组开关，页内 TOC 不算
  function toggles() {
    var root = nav();
    if (!root) return [];
    return [].slice
      .call(root.querySelectorAll("input.md-nav__toggle"))
      .filter(function (t) {
        return !isToc(t);
      });
  }

  function anyExpanded() {
    return toggles().some(function (t) {
      return t.checked;
    });
  }

  function isWide() {
    return window.matchMedia("(min-width: 76.25em)").matches;
  }

  function expandAll(force) {
    if (!force && !isWide()) return;
    toggles().forEach(function (t) {
      t.checked = true;
    });
  }

  function collapseAll() {
    toggles().forEach(function (t) {
      t.checked = false;
    });
    var wrap = document.querySelector(".md-sidebar--primary .md-sidebar__scrollwrap");
    if (wrap) wrap.scrollTop = 0;
  }

  /* ---------- 展开状态记忆（按知识库分开存） ---------- */

  var PREFIX = "kb-nav-open:";
  var LEGACY = "kb-nav-open";

  // 当前知识库：优先取当前激活的顶级标签页地址（Linux运维 / 麒麟 Kylin / 项目实战…）
  function kbKey() {
    var tab =
      document.querySelector(".md-tabs__item--active > .md-tabs__link") ||
      document.querySelector(".md-tabs__link--active");
    var href = tab && tab.getAttribute("href");
    if (href && href !== "#") return href.replace(/index\.html$/, "").replace(/^\.[./]*\//, "");
    var parts = location.pathname.split("/").filter(Boolean);
    if (parts.length > 1) return parts[0] + "/" + parts[1];
    return parts[0] || "root";
  }

  function storeKey() {
    return PREFIX + kbKey();
  }

  function readState() {
    try {
      var raw = window.localStorage.getItem(storeKey());
      if (!raw) return null;
      var o = JSON.parse(raw);
      // 只认新格式；老格式（纯数组，跨知识库互相污染）直接当作没记录
      if (!o || o.v !== 3 || !Array.isArray(o.open) || !Array.isArray(o.closed)) return null;
      return o;
    } catch (e) {
      return null;
    }
  }

  function writeState(st) {
    try {
      window.localStorage.setItem(storeKey(), JSON.stringify(st));
      window.localStorage.removeItem(LEGACY);
    } catch (e) {
      /* 无 localStorage 时不记忆 */
    }
  }

  /* 分组的稳定标识：
     不能用 Material 的 __nav_4_2 —— 它是「目录里的第几项」，新加一个知识库（或调整顺序）
     全体编号都会平移，旧记录就会套到别的分组上，表现就是「一展开别的自己关了」。
     这里改用分组指向的页面地址（加新库、重排目录都不变），没有链接的纯分组才退回 id。 */
  function keyOf(input) {
    var li = input.closest("li.md-nav__item");
    var a =
      (li && li.querySelector(".md-nav__container a.md-nav__link")) ||
      (li && li.querySelector(":scope > a.md-nav__link"));
    if (a && a.getAttribute("href")) {
      return "h:" + normalize(a.href).replace(/^https?:\/\/[^/]+/, "");
    }
    return "i:" + (input.id || "");
  }

  function snapshot() {
    var open = [];
    var closed = [];
    toggles().forEach(function (t) {
      var k = keyOf(t);
      if (!k) return;
      (t.checked ? open : closed).push(k);
    });
    return { v: 3, open: open, closed: closed };
  }

  function saveNow() {
    if (!isWide()) return; // 抽屉模式下主题自己管，别把窄屏状态记下来
    writeState(snapshot());
  }

  // 记录里写着关的才关，其余一律展开（保住「默认全开」的手感）
  function applyState(st) {
    if (!st) return;
    var closed = Object.create(null);
    st.closed.forEach(function (k) {
      closed[k] = true;
    });
    toggles().forEach(function (t) {
      if (closed[keyOf(t)]) t.checked = false;
      else t.checked = true;
    });
  }

  function normalize(url) {
    return url.split("#")[0].replace(/index\.html$/, "");
  }

  function openAncestors(link) {
    var li = link.closest("li.md-nav__item");
    while (li) {
      var input = li.querySelector(":scope > input.md-nav__toggle");
      if (input && !isToc(input)) input.checked = true;
      var parent = li.parentElement;
      li = parent ? parent.closest("li.md-nav__item") : null;
    }
  }

  function openCurrentAncestors() {
    var here = normalize(location.href);
    var root = nav();
    if (!root) return;
    [].slice
      .call(root.querySelectorAll("a.md-nav__link"))
      .filter(function (a) {
        return normalize(a.href) === here;
      })
      .forEach(openAncestors);
  }

  // 还原：窄屏交给主题；宽屏第一次访问默认全开并记下，之后按本知识库的记录还原
  function restore() {
    if (!isWide()) return;
    var st = readState();
    if (!st) {
      expandAll(true);
      saveNow();
      return;
    }
    applyState(st);
    openCurrentAncestors();
    saveNow(); // 把这次补齐后的状态写回，保证下次一致
  }

  function locateCurrent() {
    var here = normalize(location.href);
    var root = nav();
    if (!root) return;
    var links = [].slice
      .call(root.querySelectorAll("a.md-nav__link"))
      .filter(function (a) {
        return normalize(a.href) === here;
      });
    if (!links.length) return;
    links.forEach(openAncestors);
    var target =
      links.filter(function (a) {
        return a.offsetWidth > 0;
      })[0] || links[links.length - 1];
    target.scrollIntoView({ block: "center", behavior: "smooth" });
  }

  function syncToggleBtn() {
    var btn = document.querySelector('.kb-side [data-kb="toggle"]');
    if (!btn) return;
    var collapsed = !anyExpanded();
    btn.classList.toggle("is-collapsed", collapsed);
    btn.setAttribute("title", collapsed ? "全部展开" : "全部折叠");
  }

  // 「首页」= 当前知识库（当前顶级标签页）的首页，不是站点根
  function kbHome() {
    var tab =
      document.querySelector(".md-tabs__item--active > .md-tabs__link") ||
      document.querySelector(".md-tabs__link--active");
    var href = tab && tab.getAttribute("href");
    if (href && href !== "#") return href;
    var logo = document.querySelector("a.md-logo");
    return (logo && logo.getAttribute("href")) || "/";
  }

  function buildHeader(root) {
    if (root.querySelector(".kb-side")) return;

    var home = kbHome();

    var box = document.createElement("div");
    box.className = "kb-side";
    box.innerHTML =
      '<a class="kb-side__row kb-side__home" href="' +
      home +
      '">' +
      ICONS.home +
      "<span>首页</span></a>" +
      '<div class="kb-side__row kb-side__dir">' +
      ICONS.list +
      "<span>目录</span>" +
      '<span class="kb-side__acts">' +
      '<button type="button" class="kb-side__btn" data-kb="locate" title="定位当前文档在目录的位置">' +
      ICONS.locate +
      "</button>" +
      '<button type="button" class="kb-side__btn" data-kb="toggle" title="全部折叠">' +
      ICONS.collapse +
      ICONS.expand +
      "</button></span></div>";

    var title = root.querySelector(".md-nav__title");
    if (title) title.insertAdjacentElement("afterend", box);
    else root.insertBefore(box, root.firstChild);

    box.addEventListener("click", function (e) {
      var btn = e.target.closest(".kb-side__btn");
      if (!btn) return;
      e.preventDefault();
      var act = btn.getAttribute("data-kb");
      if (act === "locate") {
        locateCurrent();
      } else if (anyExpanded()) {
        collapseAll();
        saveNow();
      } else {
        expandAll(true);
        saveNow();
      }
      syncToggleBtn();
    });

    // 手动开关某个分组：立刻把整棵树的当前状态存下来
    root.addEventListener("change", function (e) {
      var t = e.target;
      if (t && t.matches && t.matches("input.md-nav__toggle") && !isToc(t)) {
        saveNow();
        syncToggleBtn();
      }
    });
  }

  function hideDupHome(root) {
    // 头部已经有「首页」行，去掉列表里同名的一项，避免重复
    [].slice
      .call(root.querySelectorAll(":scope > ul.md-nav__list > li.md-nav__item"))
      .forEach(function (li) {
        var a = li.querySelector("a.md-nav__link");
        if (a && a.textContent.trim() === "首页") li.classList.add("kb-nav-hidden");
      });
  }

  function init() {
    var root = nav();
    if (!root) return;
    buildHeader(root);
    hideDupHome(root);
    restore();
    syncToggleBtn();
  }

  init();
  // Material 自己的脚本稍后会把非当前分支收起，再按记录还原一次
  window.setTimeout(function () {
    restore();
    syncToggleBtn();
  }, 120);
  window.addEventListener("load", function () {
    restore();
    syncToggleBtn();
  });

  var resizeTimer = null;
  window.addEventListener("resize", function () {
    window.clearTimeout(resizeTimer);
    resizeTimer = window.setTimeout(function () {
      if (isWide()) restore();
      syncToggleBtn();
    }, 200);
  });

  // 调试入口
  window.__kbNav = {
    expandAll: function () {
      expandAll(true);
      saveNow();
      syncToggleBtn();
    },
    collapseAll: function () {
      collapseAll();
      saveNow();
      syncToggleBtn();
    },
    locateCurrent: locateCurrent,
    state: snapshot,
    key: storeKey,
    restore: restore,
    reset: function () {
      try {
        window.localStorage.removeItem(storeKey());
      } catch (e) {}
      location.reload();
    }
  };
})();

