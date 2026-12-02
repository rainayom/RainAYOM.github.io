/* 侧边栏「首页 / 目录」头部 + 目录树折叠状态记忆 + 定位当前文档
   配合 stylesheets/kb-nav.css 使用，行为对齐语雀知识库侧边栏：
   - 首页：回到当前知识库首页
   - 目录：下面的文档树；右侧两个按钮分别是「定位当前文档」和一键 展开/折叠
   - 折叠状态记在 localStorage：手动收/开过之后，翻页、跳文档都保持原样，
     只有首次访问才默认全展开（之前每次加载都强制全展开，点任意文档都会把
     用户收起的分组重新打开，是这里改掉的 bug） */
(function () {
  "use strict";

  var ICONS = {
    home:
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.2 2.6 11.2h2.5v9.2h5.3v-5.8h3.2v5.8h5.3v-9.2h2.5z"/></svg>',
    list:
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5.2h2v1.9H3zm0 5.9h2v1.9H3zm0 5.9h2v1.9H3zM8 5.2h13v1.9H8zm0 5.9h13v1.9H8zm0 5.9h13v1.9H8z"/></svg>',
    locate:
      '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="12" r="6.4"/><circle cx="12" cy="12" r="1.9" fill="currentColor" stroke="none"/><path d="M12 2.4v3.1M12 18.5v3.1M2.4 12h3.1M18.5 12h3.1"/></svg>',
    /* 一个按钮两种形态：全部收起时显示「▸ + 三横」（展开全部），
       否则显示「▾▾ + 三横」（全部折叠） */
    expand:
      '<svg class="kb-ic-expand" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M9.5 5.4h11.5M9.5 12h11.5M9.5 18.6h11.5"/><path d="M3.4 8.6 7.4 12l-4 3.4Z" fill="currentColor" stroke-width="1.2" stroke-linejoin="round"/></svg>',
    collapse:
      '<svg class="kb-ic-collapse" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M9.5 4.8h11.5M2.5 12h18.5M9.5 19.2h11.5"/><path d="M2.6 3.2h4.6L4.9 6.4Z" fill="currentColor" stroke-width="1.1" stroke-linejoin="round"/><path d="M2.6 17.6h4.6L4.9 20.8Z" fill="currentColor" stroke-width="1.1" stroke-linejoin="round"/></svg>'
  };

  // 目录树是否还有展开着的分组
  function anyExpanded() {
    return toggles().some(function (t) {
      return t.checked;
    });
  }

  // 按钮图标与提示随状态切换
  function syncToggleBtn() {
    var btn = document.querySelector('.kb-side [data-kb="toggle"]');
    if (!btn) return;
    var collapsed = !anyExpanded();
    btn.classList.toggle("is-collapsed", collapsed);
    btn.setAttribute("title", collapsed ? "全部展开" : "全部折叠");
  }

  function nav() {
    return document.querySelector(".md-nav--primary");
  }

  function isToc(el) {
    return !!(el && el.closest(".md-nav--secondary"));
  }

  // 只取左侧目录树的分组开关，页内 TOC（md-nav--secondary）不算
  function toggles() {
    var root = nav();
    if (!root) return [];
    return [].slice
      .call(root.querySelectorAll("input.md-nav__toggle"))
      .filter(function (t) {
        return !isToc(t);
      });
  }

  // 只在桌面宽度默认全展开：手机端 Material 会把展开的分组渲染成独立整页，
  // 全展开反而只能看到最后一组，保持它默认的“只展开当前路径”更好用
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

  /* 折叠状态记忆：expanded（全展开）/ collapsed（全收起）/ manual（用户自己点过某个分组，
     之后不再干预，交给 Material 原生的“只展开当前路径”） */
  var STATE_KEY = "kb-nav-state";

  function getState() {
    try {
      return window.localStorage.getItem(STATE_KEY) || "";
    } catch (e) {
      return "";
    }
  }

  function setState(s) {
    try {
      window.localStorage.setItem(STATE_KEY, s);
    } catch (e) {
      /* 隐私模式禁用 localStorage 时静默降级为不记忆 */
    }
  }

  // 按记忆的状态还原；没有记忆（首次访问）才默认全展开
  function applyState() {
    var s = getState();
    if (s === "collapsed") collapseAll();
    else if (s === "expanded" || s === "") {
      if (s === "") setState("expanded");
      expandAll();
    }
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
    var target = links.filter(function (a) {
      return a.offsetWidth > 0;
    })[0] || links[links.length - 1];
    target.scrollIntoView({ block: "center", behavior: "smooth" });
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
        setState("manual");
      } else if (anyExpanded()) {
        collapseAll();
        setState("collapsed");
      } else {
        expandAll(true);
        setState("expanded");
      }
      syncToggleBtn();
    });

    // 自己点某个分组的箭头 = 自定义展开范围，记成 manual，翻页时不再被覆盖
    root.addEventListener("change", function (e) {
      var t = e.target;
      if (t && t.matches && t.matches("input.md-nav__toggle") && !isToc(t)) {
        setState("manual");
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
    applyState();
    syncToggleBtn();
  }

  init();
  // Material 自己的脚本会在初始化时把非当前分支收起，稍后按记忆的状态再还原一次
  window.setTimeout(function () {
    applyState();
    syncToggleBtn();
  }, 120);
  window.addEventListener("load", function () {
    applyState();
    syncToggleBtn();
  });

  // 从窄屏拉到宽屏时，按记忆的状态补一次（manual 状态不动，避免覆盖用户的选择）
  var resizeTimer = null;
  window.addEventListener("resize", function () {
    window.clearTimeout(resizeTimer);
    resizeTimer = window.setTimeout(function () {
      applyState();
      syncToggleBtn();
    }, 200);
  });

  // 留一个调试入口，方便在控制台里手动触发
  window.__kbNav = {
    expandAll: function () {
      expandAll(true);
      setState("expanded");
      syncToggleBtn();
    },
    collapseAll: function () {
      collapseAll();
      setState("collapsed");
      syncToggleBtn();
    },
    locateCurrent: locateCurrent,
    state: getState,
    reset: function () {
      setState("");
      location.reload();
    }
  };
})();

