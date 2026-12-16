// @page key=progress title=进度 icon=⏳ order=15 group=
/* ---------------- 任务进度：当前任务实时进度 + 历史任务 + 详细日志 ---------------- */
/* 数据来自 /api/jobs：构建、发布、镜像同步、待归档同步、备份由对应脚本用 kb-job 上报，
   面板内的动作由后端 run_job 登记，格式统一，这里只负责画。
   刷新策略（重要）：整块 DOM 只在「换了任务 / 百分比变了」时重画，秒数由一个 1 秒的
   小定时器单独改文本，日志只追加新增行 —— 这样界面不会每隔一两秒闪一下。 */
(function () {
  const KIND = {
    build: "🏗️", publish: "🚀", sync: "🔄", delete: "🗑️", restore: "♻️",
    backup: "💾", mirror: "🛰️", arc: "🗄️", kb: "📚", prune: "🧹",
    rotate: "📜", node: "🖥️", kbbackup: "🧰", timer: "⏱️"
  };
  const STY = `<style>
#pgwrap{display:flex;flex-direction:column;gap:12px}
#pgwrap .pgc{background:var(--card,#fff);border:1px solid var(--bd,#e3e6ea);border-radius:12px;padding:14px 16px}
#pgwrap .pgh{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
#pgwrap .pgh .ttl{font-weight:700;font-size:15px}
#pgwrap .pgtag{font-size:12px;padding:2px 8px;border-radius:999px;border:1px solid var(--bd,#e3e6ea);white-space:nowrap}
#pgwrap .pgtag.run{color:#0b6bcb;border-color:#9ec5f0;background:#eef5ff}
#pgwrap .pgtag.ok{color:#0a7a3f;border-color:#9dd3b4;background:#eefaf2}
#pgwrap .pgtag.fail{color:#b3261e;border-color:#f0b0aa;background:#fdeeed}
#pgwrap .pgtag.stale{color:#8a6d00;border-color:#e6d28a;background:#fdf8e6}
#pgwrap .pgbar{position:relative;height:10px;border-radius:999px;background:rgba(127,127,127,.16);overflow:hidden;margin:12px 0 8px}
#pgwrap .pgbar i{position:absolute;left:0;top:0;bottom:0;border-radius:999px;background:linear-gradient(90deg,#4f8cff,#2fb37a);transition:width .45s}
#pgwrap .pgbar.done i{background:linear-gradient(90deg,#2fb37a,#2fb37a)}
#pgwrap .pgbar.bad i{background:linear-gradient(90deg,#e5534b,#b3261e)}
#pgwrap .pgm{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;font-size:12px;color:var(--muted,#6b7280)}
#pgwrap .pgm b{font-size:16px;color:inherit}
#pgwrap .pglog{margin-top:10px;border:1px solid var(--bd,#e3e6ea);border-radius:10px;background:#0f1115;color:#d7dae0;
 font:12px/1.65 ui-monospace,SFMono-Regular,Consolas,Menlo,monospace;padding:10px 12px;max-height:320px;overflow:auto;white-space:pre-wrap}
#pgwrap .pglog .hi{color:#7fd1a0}
#pgwrap .pglog .warn{color:#e8c26a}
#pgwrap .pglog .err{color:#f08a84}
#pgwrap .pgbtns{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
#pgwrap .pgbtns a,#pgwrap .pgbtns button{display:inline-flex;align-items:center;gap:6px;padding:6px 14px;border-radius:9px;
 text-decoration:none;font-size:13px;border:1px solid var(--bd,#e3e6ea);background:transparent;color:inherit;cursor:pointer}
#pgwrap .pgbtns a.pri{background:linear-gradient(90deg,#4f8cff,#2fb37a);color:#fff;border-color:transparent}
#pgwrap .pgi{display:grid;grid-template-columns:26px 1fr auto auto;gap:10px;align-items:center;
 padding:8px 10px;border:1px solid var(--bd,#e3e6ea);border-radius:10px;margin-top:8px}
#pgwrap .pgi .k{font-size:16px;text-align:center}
#pgwrap .pgi .n{font-weight:600;font-size:13px}
#pgwrap .pgi .s{font-size:12px;color:var(--muted,#6b7280);margin-top:2px}
#pgwrap .pgi button{padding:3px 9px;border-radius:8px;border:1px solid var(--bd,#e3e6ea);background:transparent;color:inherit;cursor:pointer;font-size:12px}
#pgwrap .pge{padding:26px;text-align:center;color:var(--muted,#6b7280);font-size:13px}
</style>`;

  let TIMER = null, DURT = null;
  let CURKEY = "", HISTKEY = "", LASTLOG = 0, DURID = "";

  function dur(a, b) {
    if (!a) return "";
    b = b || Date.now() / 1000;
    const s = Math.max(0, Math.round(b - a));
    if (s < 60) return s + " 秒";
    if (s < 3600) return Math.floor(s / 60) + " 分 " + String(s % 60).padStart(2, "0") + " 秒";
    return Math.floor(s / 3600) + " 时 " + Math.floor((s % 3600) / 60) + " 分";
  }
  function tag(st) {
    const m = { running: ["run", "进行中"], ok: ["ok", "已完成"], fail: ["fail", "失败"], stale: ["stale", "疑似中断"] };
    const v = m[st] || ["", "未知"];
    return `<span class="pgtag ${v[0]}">${v[1]}</span>`;
  }
  function clock(ts) {
    if (!ts) return "-";
    return new Date(ts * 1000).toLocaleString("zh-CN",
      { month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false });
  }
  function siteUrl(j) {
    return j && j.site ? j.site : location.protocol + "//" + location.hostname + ":8000/";
  }
  /* 日志上色：和面板其它日志一致 —— 成功绿、警告黄、错误红 */
  function paintLog(text) {
    if (!text) return '<span class="warn">（这条任务还没有写日志）</span>';
    return esc(text)
      .replace(/(失败|fail|错误|Error|Traceback|not found|需要密码)/g, '<span class="err">$1</span>')
      .replace(/(警告|等待|重试|跳过|warn|skip)/g, '<span class="warn">$1</span>')
      .replace(/(完成|成功| ok|build ok|恢复 \d+|done)/g, '<span class="hi">$1</span>');
  }

  /* 秒数单独跑：每秒只改这几段文本，不动 DOM 结构，所以不会闪 */
  function tickDur() {
    const nodes = document.querySelectorAll("#pgwrap [data-t0]");
    for (let i = 0; i < nodes.length; i++) {
      const el = nodes[i];
      const t0 = parseFloat(el.getAttribute("data-t0"));
      const t1 = el.getAttribute("data-t1");
      if (!t0) continue;
      const now = t1 ? parseFloat(t1) : Date.now() / 1000;
      const txt = (t1 ? "耗时 " : "已用 ") + dur(t0, now);
      if (el.textContent !== txt) el.textContent = txt;
    }
  }

  /* 日志增量刷新：内容没变就一个字符都不动；变长就只 append 新增部分 */
  async function loadLog(id, sel) {
    const box = document.querySelector(sel || "#pglog");
    if (!box || !id) return;
    let r;
    try {
      r = await api("/api/jobs/log?id=" + encodeURIComponent(id));
    } catch (e) {
      if (box.dataset.full !== "__err") {
        box.dataset.full = "__err";
        box.innerHTML = '<span class="err">日志读取失败：' + esc(String(e.message || e)) + "</span>";
      }
      return;
    }
    const txt = r.log || "";
    if (box.dataset.full === txt) return;
    box.dataset.full = txt;
    const atBottom = box.scrollHeight - box.scrollTop - box.clientHeight < 48;
    let added = null;
    if (box.dataset.rendered && txt.indexOf(box.dataset.rendered) === 0) {
      added = txt.slice(box.dataset.rendered.length);
    }
    if (added) {
      box.insertAdjacentHTML("beforeend", paintLog(added));
    } else {
      box.innerHTML = paintLog(txt);
    }
    box.dataset.rendered = txt;
    if (atBottom) box.scrollTop = box.scrollHeight;
  }

  function paintCur(j, others) {
    const box = document.querySelector("#pgcur");
    if (!box) return;
    if (!j) {
      DURID = "";
      box.innerHTML = `<div class="pgh"><span class="ttl">当前没有任务在跑</span></div>
        <div class="pge">构建、发布、镜像同步、待归档同步、备份都已完成。下次动作开跑时，这里会实时显示百分比、阶段和日志。</div>`;
      return;
    }
    DURID = j.id;
    const cls = j.state === "ok" ? "done" : (j.state === "fail" || j.state === "stale") ? "bad" : "";
    const running = j.state === "running";
    const more = (others || []).filter(function (x) { return x.id !== j.id; });
    const t1 = running ? "" : String(j.ended_at || j.updated_at || "");
    box.innerHTML = `<div class="pgh"><span style="font-size:18px">${KIND[j.kind] || "⏳"}</span>
      <span class="ttl">${esc(j.title || j.kind_cn)}</span>${tag(j.state)}
      <span class="pgdur" data-t0="${j.started_at}" data-t1="${t1}"
        style="font-size:12px;color:var(--muted,#6b7280)">${running ? "已用 " : "耗时 "}${dur(j.started_at, running ? undefined : (j.ended_at || j.updated_at))}</span></div>
      <div class="pgbar ${cls}"><i style="width:${j.percent}%"></i></div>
      <div class="pgm"><span>${esc(j.stage || "")}${j.msg ? " · " + esc(j.msg) : ""}</span>
        <span><b>${j.percent}%</b></span></div>
      ${more.length ? `<div class="pgm" style="margin-top:6px">同时还有 ${more.length} 个任务在跑：` +
        more.map(function (x) { return esc(x.kind_cn) + " " + x.percent + "%（" + esc(x.stage || "") + "）"; }).join(" · ") +
        "</div>" : ""}
      <div class="pglog" id="pglog">加载日志…</div>
      <div class="pgbtns">
        <a class="pri" href="${esc(siteUrl(j))}" target="_blank" rel="noopener">看站点效果</a>
        <button type="button" id="pgBack">回面板</button>
        <button type="button" id="pgReLog">刷新日志</button>
      </div>`;
    loadLog(j.id, "#pglog");
    const b = document.querySelector("#pgBack");
    if (b) b.onclick = function () { if (typeof goTab === "function") goTab("overview"); };
    const rb = document.querySelector("#pgReLog");
    if (rb) rb.onclick = function () { loadLog(j.id, "#pglog"); };
  }

  function paintHist(list) {
    const box = document.querySelector("#pghist");
    if (!box) return;
    if (!list || !list.length) {
      box.innerHTML = '<div class="pge">还没有任务记录</div>';
      return;
    }
    box.innerHTML = list.map(function (j) {
      return `<div class="pgi"><span class="k">${KIND[j.kind] || "•"}</span>
        <div><div class="n">${esc(j.title || j.kind_cn)}</div>
          <div class="s">${esc(j.stage || "")} · ${clock(j.started_at)} · ${dur(j.started_at, j.ended_at || j.updated_at)}</div></div>
        <div>${tag(j.state)}</div>
        <button type="button" data-lg="${esc(j.id)}">日志</button></div>`;
    }).join("") + '<div id="pghlog"></div>';
    box.onclick = function (e) {
      const b = e.target.closest("button[data-lg]");
      if (!b) return;
      const holder = document.querySelector("#pghlog");
      holder.innerHTML = '<div class="pglog" id="pghlogbox">加载中…</div>';
      loadLog(b.getAttribute("data-lg"), "#pghlogbox");
    };
  }

  async function tick() {
    if (typeof TAB !== "undefined" && TAB !== "progress") {
      if (TIMER) { clearInterval(TIMER); TIMER = null; }
      if (DURT) { clearInterval(DURT); DURT = null; }
      return;
    }
    if (!document.querySelector("#pgcur")) return;
    let d;
    try { d = await api("/api/jobs?limit=12"); } catch (e) { return; }
    const jobs = d.jobs || [];
    const cur = d.active || jobs[0] || null;
    const ck = cur
      ? [cur.id, cur.percent, cur.state, cur.stage,
         (d.running || []).map(function (x) { return x.id + ":" + x.percent + ":" + x.stage; }).join(",")].join("|")
      : "";
    if (ck !== CURKEY) { CURKEY = ck; paintCur(cur, d.running); LASTLOG = Date.now(); }
    const hk = jobs.map(function (j) { return j.id + ":" + j.state; }).join(",");
    if (hk !== HISTKEY) { HISTKEY = hk; paintHist(jobs); }
    if (cur && cur.state === "running" && Date.now() - LASTLOG > 3000) {
      LASTLOG = Date.now();
      loadLog(cur.id, "#pglog");
    }
  }

  async function vProgress() {
    const host = document.querySelector("#view");
    if (!host) return;
    host.innerHTML = STY + `<div id="pgwrap">
      <div class="pgc" id="pgcur"></div>
      <div class="pgc"><div class="pgh"><span class="ttl">历史任务</span>
        <span style="font-size:12px;color:var(--muted,#6b7280)">构建 / 发布 / 镜像同步 / 归档同步 / 备份 / 删除 / 恢复的完整记录，点「日志」看过程</span></div>
        <div id="pghist"></div></div>
    </div>`;
    CURKEY = ""; HISTKEY = "";
    await tick();
    if (TIMER) clearInterval(TIMER);
    if (DURT) clearInterval(DURT);
    TIMER = setInterval(tick, 1500);
    DURT = setInterval(tickDur, 1000);
    tickDur();
  }

  kbRegister({ key: "progress", render: vProgress });
})();
