/* 文档右上角：目录 / 划词评论 切换 + 划词评论（本地保存）+ 更多工具
   参考语雀：目录上方两个按钮（左评论、右目录），选中正文弹「评论」气泡，
   右侧面板列出本条页面的划词评论。评论只存在浏览器 localStorage，不上传。 */
(function () {
  "use strict";

  var side = document.querySelector(".md-sidebar--secondary");
  var inner = side && side.querySelector(".md-sidebar__inner");
  var toc = side && side.querySelector(".md-nav--secondary");
  var article = document.querySelector(".md-content__inner") || document.querySelector("article");
  if (!side || !inner || !toc || !article) return;

  var ICON = {
    bubble:
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.6c-4.6 0-8.2 3.1-8.2 7 0 2.4 1.4 4.5 3.6 5.7l-.7 3.6 3.8-1.9c.5.1 1 .1 1.5.1 4.6 0 8.2-3.1 8.2-7s-3.6-7.5-8.2-7.5z" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M8.4 9.6h7.2M8.4 12.8h4.6" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    toc:
      '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4.5" width="18" height="15" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M8.6 4.5v15" stroke="currentColor" stroke-width="1.6"/><path d="M12.2 8.6h5.4M12.2 11.6h5.4M12.2 14.6h3.6" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    more:
      '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="5.5" cy="12" r="1.6"/><circle cx="12" cy="12" r="1.6"/><circle cx="18.5" cy="12" r="1.6"/></svg>'
  };

  /* ---------------- 数据 ---------------- */

  var KEY = "kb-inline-comments:" + location.pathname;

  function load() {
    try {
      var raw = window.localStorage.getItem(KEY);
      return raw ? JSON.parse(raw) : [];
    } catch (e) {
      return [];
    }
  }

  function save(list) {
    try {
      window.localStorage.setItem(KEY, JSON.stringify(list));
    } catch (e) {}
  }

  var comments = load();

  /* ---------------- 头部工具条 ---------------- */

  var head = document.createElement("div");
  head.className = "kb-dt";
  head.innerHTML =
    '<div class="kb-dt__tabs">' +
    '<button type="button" class="kb-dt__tab kb-dt__tab--cmt" data-tab="cmt" title="评论与协作">' +
    ICON.bubble +
    "</button>" +
    '<button type="button" class="kb-dt__tab is-active" data-tab="toc" title="目录（再点切换到更多）">' +
    '<span class="kb-dt__ico kb-dt__ico--toc">' + ICON.toc + "</span>" +
    '<span class="kb-dt__ico kb-dt__ico--more">' + ICON.more + "</span>" +
    "</button>" +
    "</div>";

  inner.insertBefore(head, toc);

  /* 更多菜单：不再单独一个按钮，占用目录面板的位置，由目录按钮切换 */
  var menu = document.createElement("div");
  menu.className = "kb-dt__menu";
  menu.hidden = true;
  menu.innerHTML =
    '<button type="button" data-act="present">演示模式</button>' +
    '<button type="button" data-act="graph">知识网络</button>' +
    '<button type="button" data-act="translate">翻译</button>' +
    '<button type="button" data-act="wide"><span>超宽模式</span><i class="kb-switch"></i></button>' +
    '<button type="button" data-act="fullscreen">全屏</button>';
  head.parentNode.insertBefore(menu, head.nextSibling);

  /* ---------------- 评论面板 ---------------- */

  var panel = document.createElement("div");
  panel.className = "kb-cmts";
  panel.hidden = true;
  panel.innerHTML =
    '<div class="kb-cmts__head">' +
    '<span class="kb-cmts__title">划词评论（<b>0</b>）</span>' +
    '<button type="button" class="kb-cmts__close" title="关闭">×</button>' +
    "</div>" +
    '<div class="kb-cmts__list"></div>' +
    '<p class="kb-cmts__tip">在正文里选中文字，即可添加评论。评论只保存在本机浏览器。</p>';
  inner.appendChild(panel);

  var listEl = panel.querySelector(".kb-cmts__list");
  var countEl = panel.querySelector(".kb-cmts__title b");

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  function fmt(ts) {
    var d = new Date(ts);
    function p(n) {
      return n < 10 ? "0" + n : "" + n;
    }
    return d.getFullYear() + "-" + p(d.getMonth() + 1) + "-" + p(d.getDate()) + " " + p(d.getHours()) + ":" + p(d.getMinutes());
  }

  function render() {
    countEl.textContent = comments.length;
    if (!comments.length) {
      listEl.innerHTML = '<p class="kb-cmts__empty">还没有评论。选中正文任意一段话，点浮出的「评论」就能留一条。</p>';
      return;
    }
    listEl.innerHTML = comments
      .map(function (c) {
        return (
          '<div class="kb-cmt" data-cid="' + c.id + '">' +
          '<blockquote class="kb-cmt__quote">' + esc(c.quote) + "</blockquote>" +
          (c.text ? '<p class="kb-cmt__text">' + esc(c.text) + "</p>" : '<p class="kb-cmt__text kb-cmt__text--muted">仅高亮，没写内容</p>') +
          '<div class="kb-cmt__meta"><span>' + fmt(c.ts) + "</span>" +
          '<button type="button" class="kb-cmt__del" data-del="' + c.id + '">删除</button></div>' +
          "</div>"
        );
      })
      .join("");
  }

  listEl.addEventListener("click", function (e) {
    var del = e.target.closest("[data-del]");
    if (del) {
      e.preventDefault();
      removeComment(del.getAttribute("data-del"));
      return;
    }
    var item = e.target.closest(".kb-cmt");
    if (item) flash(item.getAttribute("data-cid"));
  });

  function removeComment(id) {
    comments = comments.filter(function (c) {
      return c.id !== id;
    });
    save(comments);
    var mark = article.querySelector('mark.kb-hl[data-cid="' + id + '"]');
    if (mark) {
      var parent = mark.parentNode;
      while (mark.firstChild) parent.insertBefore(mark.firstChild, mark);
      parent.removeChild(mark);
      parent.normalize();
    }
    render();
  }

  function flash(id) {
    var mark = article.querySelector('mark.kb-hl[data-cid="' + id + '"]');
    if (!mark) return;
    mark.scrollIntoView({ block: "center", behavior: "smooth" });
    mark.classList.remove("kb-hl--flash");
    void mark.offsetWidth;
    mark.classList.add("kb-hl--flash");
  }

  var mode = "toc";

  function switchTab(name) {
    mode = name;
    toc.hidden = name !== "toc";
    panel.hidden = name !== "cmt";
    menu.hidden = name !== "more";
    var tocBtn = head.querySelector('[data-tab="toc"]');
    head.querySelectorAll(".kb-dt__tab").forEach(function (b) {
      var t = b.getAttribute("data-tab");
      b.classList.toggle("is-active", t === name || (name === "more" && t === "toc"));
    });
    tocBtn.classList.toggle("is-more", name === "more");
    tocBtn.title = name === "more" ? "更多（再点一次回到目录）" : "目录（再点切换到更多）";
    if (name === "cmt") render();
  }

  head.querySelector(".kb-dt__tabs").addEventListener("click", function (e) {
    var btn = e.target.closest(".kb-dt__tab");
    if (!btn) return;
    var name = btn.getAttribute("data-tab");
    if (name === "toc") switchTab(mode === "toc" ? "more" : "toc");
    else switchTab(name);
  });

  panel.querySelector(".kb-cmts__close").addEventListener("click", function () {
    switchTab("toc");
  });

  /* ---------------- 更多菜单 ---------------- */

  document.addEventListener("click", function (e) {
    if (!graphModal.hidden && e.target === graphModal) graphModal.hidden = true;
  });

  menu.addEventListener("click", function (e) {
    var item = e.target.closest("[data-act]");
    if (!item) return;
    var act = item.getAttribute("data-act");
    if (act === "present") togglePresent();
    else if (act === "wide") toggleWide();
    else if (act === "fullscreen") toggleFull();
    else if (act === "translate") {
      window.open("https://fanyi.baidu.com/transpage?url=" + encodeURIComponent(location.href) + "&from=zh&to=en", "_blank");
    } else if (act === "graph") openGraph();
    /* 超宽模式是开关，留在菜单里让用户看到状态；其余动作执行完回到目录 */
    if (act !== "wide") switchTab("toc");
  });

  function togglePresent() {
    document.body.classList.toggle("kb-present");
  }

  /* 超宽模式：状态存 localStorage，刷新/换页后保持。
     首屏由 overrides/main.html 的内联脚本先挂 html.kb-wide，避免闪一下。 */
  var WIDE_KEY = "kb-ui:wide";

  function wideSaved() {
    try {
      return window.localStorage.getItem(WIDE_KEY) === "1";
    } catch (e) {
      return false;
    }
  }

  function paintWide(on) {
    document.documentElement.classList.toggle("kb-wide", on);
    document.body.classList.toggle("kb-wide", on);
    var sw = menu.querySelector('[data-act="wide"] .kb-switch');
    if (sw) sw.classList.toggle("is-on", on);
  }

  function toggleWide() {
    var on = !document.documentElement.classList.contains("kb-wide");
    paintWide(on);
    try {
      window.localStorage.setItem(WIDE_KEY, on ? "1" : "0");
    } catch (e) {}
  }

  function toggleFull() {
    if (!document.fullscreenElement) {
      if (document.documentElement.requestFullscreen) document.documentElement.requestFullscreen();
    } else if (document.exitFullscreen) {
      document.exitFullscreen();
    }
  }

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      document.body.classList.remove("kb-present");
      if (mode === "more") switchTab("toc");
    }
  });

  /* 知识网络：把同级文档与上级分类列出来，当作一张简单的关联图 */
  var graphModal = document.createElement("div");
  graphModal.className = "kb-graph";
  graphModal.hidden = true;
  graphModal.innerHTML =
    '<div class="kb-graph__box"><div class="kb-graph__head"><span>知识网络</span>' +
    '<button type="button" class="kb-graph__close" title="关闭">×</button></div>' +
    '<div class="kb-graph__body"></div></div>';
  document.body.appendChild(graphModal);

  graphModal.querySelector(".kb-graph__close").addEventListener("click", function () {
    graphModal.hidden = true;
  });

  function openGraph() {
    var body = graphModal.querySelector(".kb-graph__body");
    var primary = document.querySelector(".md-nav--primary");
    var here = location.href.split("#")[0].replace(/index\.html$/, "");
    var node = null;
    if (primary) {
      [].slice.call(primary.querySelectorAll("a.md-nav__link")).forEach(function (a) {
        if (!node && a.href.split("#")[0].replace(/index\.html$/, "") === here) node = a;
      });
    }
    if (!node) {
      body.innerHTML = '<p class="kb-graph__empty">没有在当前目录里找到这篇文档。</p>';
      graphModal.hidden = false;
      return;
    }
    var li = node.closest("li.md-nav__item");
    var ul = li && li.parentElement;
    var items = [];
    if (ul) {
      [].slice.call(ul.children).forEach(function (sib) {
        var a = sib.querySelector("a.md-nav__link");
        if (a) items.push('<li' + (a === node ? ' class="is-here"' : "") + '><a href="' + a.getAttribute("href") + '">' + esc(a.textContent.trim()) + "</a></li>");
      });
    }
    var groupLi = ul && ul.closest("li.md-nav__item");
    var groupName = groupLi ? (groupLi.querySelector("label.md-nav__link, a.md-nav__link") || {}).textContent : "";
    body.innerHTML =
      "<p class='kb-graph__label'>同目录：" + esc((groupName || "当前分类").trim()) + "</p><ul class='kb-graph__list'>" +
      items.join("") +
      "</ul>";
    graphModal.hidden = false;
  }

  /* ---------------- 划词评论 ---------------- */

  var bar = document.createElement("div");
  bar.className = "kb-selbar";
  bar.hidden = true;
  bar.innerHTML =
    '<button type="button" class="kb-selbar__hl" title="仅高亮">' + ICON.bubble + "</button>" +
    '<button type="button" class="kb-selbar__cmt">评论</button>';
  document.body.appendChild(bar);

  var form = document.createElement("div");
  form.className = "kb-cmform";
  form.hidden = true;
  form.innerHTML =
    '<textarea rows="3" placeholder="写下你的评论…（Ctrl+Enter 保存）"></textarea>' +
    '<div class="kb-cmform__acts"><span class="kb-cmform__quote"></span>' +
    '<button type="button" data-do="cancel">取消</button>' +
    '<button type="button" class="kb-cmform__ok" data-do="save">保存</button></div>';
  document.body.appendChild(form);

  var savedRange = null;

  function currentRange() {
    var sel = window.getSelection();
    if (!sel || sel.rangeCount === 0 || sel.isCollapsed) return null;
    var r = sel.getRangeAt(0);
    if (!article.contains(r.commonAncestorContainer)) return null;
    if (r.commonAncestorContainer.parentElement &&
        r.commonAncestorContainer.parentElement.closest("pre, code, .kb-selbar, .kb-cmform, .kb-cmts")) return null;
    return r;
  }

  function showBar() {
    var r = currentRange();
    if (!r || !r.toString().trim()) {
      bar.hidden = true;
      return;
    }
    savedRange = r.cloneRange();
    var rect = r.getBoundingClientRect();
    bar.hidden = false;
    var top = rect.bottom + 8;
    if (top + 40 > window.innerHeight) top = rect.top - 42;
    bar.style.top = top + "px";
    bar.style.left = Math.min(Math.max(8, rect.right - 96), window.innerWidth - 120) + "px";
  }

  document.addEventListener("mouseup", function (e) {
    if (bar.contains(e.target) || form.contains(e.target)) return;
    window.setTimeout(showBar, 10);
  });

  window.addEventListener("scroll", function () {
    if (!bar.hidden) bar.hidden = true;
  }, { passive: true });

  function offsetOccurrence(r) {
    // 记录这段文字是全文第几次出现，还原时按序号定位
    var quote = r.toString();
    var range = document.createRange();
    range.setStart(article, 0);
    range.setEnd(r.startContainer, r.startOffset);
    return range.toString().split(quote).length - 1;
  }

  function wrapRange(r, id) {
    try {
      var mark = document.createElement("mark");
      mark.className = "kb-hl";
      mark.setAttribute("data-cid", id);
      mark.appendChild(r.extractContents());
      r.insertNode(mark);
      return mark;
    } catch (e) {
      return null;
    }
  }

  function addComment(text, withHighlightOnly) {
    var r = savedRange;
    if (!r) return;
    var quote = r.toString().trim();
    if (!quote) return;
    var c = {
      id: "c" + Date.now().toString(36) + Math.random().toString(36).slice(2, 6),
      quote: quote.length > 120 ? quote.slice(0, 120) + "…" : quote,
      occ: offsetOccurrence(r),
      text: withHighlightOnly ? "" : text,
      ts: Date.now()
    };
    wrapRange(r, c.id);
    comments.push(c);
    save(comments);
    render();
    bar.hidden = true;
    form.hidden = true;
    switchTab("cmt");
  }

  bar.querySelector(".kb-selbar__hl").addEventListener("click", function () {
    addComment("", true);
  });

  bar.querySelector(".kb-selbar__cmt").addEventListener("click", function () {
    bar.hidden = true;
    form.hidden = false;
    var quote = savedRange ? savedRange.toString().trim() : "";
    form.querySelector(".kb-cmform__quote").textContent = quote.length > 30 ? quote.slice(0, 30) + "…" : quote;
    var rect = savedRange ? savedRange.getBoundingClientRect() : { bottom: 120, left: 200 };
    var top = rect.bottom + 8;
    if (top + 150 > window.innerHeight) top = Math.max(8, rect.top - 150);
    form.style.top = top + "px";
    form.style.left = Math.min(Math.max(8, rect.left), window.innerWidth - 320) + "px";
    var ta = form.querySelector("textarea");
    ta.value = "";
    ta.focus();
  });

  form.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-do]");
    if (!btn) return;
    if (btn.getAttribute("data-do") === "cancel") {
      form.hidden = true;
      window.getSelection().removeAllRanges();
      return;
    }
    addComment(form.querySelector("textarea").value.trim(), false);
    window.getSelection().removeAllRanges();
  });

  form.querySelector("textarea").addEventListener("keydown", function (e) {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
      e.preventDefault();
      addComment(this.value.trim(), false);
      window.getSelection().removeAllRanges();
    }
  });

  article.addEventListener("click", function (e) {
    var mark = e.target.closest("mark.kb-hl");
    if (!mark) return;
    switchTab("cmt");
    var item = listEl.querySelector('[data-cid="' + mark.getAttribute("data-cid") + '"]');
    if (item) item.scrollIntoView({ block: "center", behavior: "smooth" });
  });

  /* 还原已保存的评论：按序号在正文里重新标黄 */
  function restore() {
    comments.forEach(function (c) {
      if (article.querySelector('mark.kb-hl[data-cid="' + c.id + '"]')) return;
      var walker = document.createTreeWalker(article, NodeFilter.SHOW_TEXT, null);
      var idx = 0;
      var node;
      while ((node = walker.nextNode())) {
        var from = 0;
        var pos;
        while ((pos = node.nodeValue.indexOf(c.quote.replace(/…$/, ""), from)) !== -1) {
          if (idx === c.occ) {
            var r = document.createRange();
            r.setStart(node, pos);
            r.setEnd(node, pos + c.quote.replace(/…$/, "").length);
            wrapRange(r, c.id);
            return;
          }
          idx++;
          from = pos + 1;
        }
      }
    });
  }

  render();
  restore();
  paintWide(wideSaved());
})();
