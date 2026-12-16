/* 顶部常驻任务进度条：任何页面都能看到当前任务跑到哪，点一下进「进度」页看详情。
   数据源和进度页一致（/api/jobs），这里只要最轻的那一份。 */
(function () {
  const CSS = `<style>
#jobline{position:fixed;left:0;right:0;top:0;height:3px;z-index:9998;background:transparent;pointer-events:none}
#jobline i{display:block;height:100%;width:0;background:linear-gradient(90deg,#4f8cff,#2fb37a);transition:width .5s}
#jobpill{display:none;align-items:center;gap:6px;margin-left:6px;padding:3px 10px;border-radius:999px;
 font-size:12px;line-height:1.5;cursor:pointer;max-width:230px;
 border:1px solid #9ec5f0;background:#eef5ff;color:#0b6bcb;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
body.dark #jobpill{border-color:#2c4a72;background:#16243a;color:#9cc7f5}
#jobpill .sp{flex:0 0 auto;width:8px;height:8px;border-radius:50%;background:currentColor;animation:jbpulse 1.1s infinite}
#jobpill .tx{overflow:hidden;text-overflow:ellipsis}
#jobpill b{font-variant-numeric:tabular-nums}
@keyframes jbpulse{50%{opacity:.2}}
</style>`;

  let last = "";

  async function tick() {
    if (typeof api !== "function") return;
    let d;
    try { d = await api("/api/jobs?limit=4"); } catch (e) { return; }
    const line = document.querySelector("#jobline i");
    const pill = document.querySelector("#jobpill");
    const a = d.active;
    if (!a) {
      if (line) line.style.width = "0";
      if (pill) pill.style.display = "none";
      last = "";
      return;
    }
    if (line) line.style.width = a.percent + "%";
    if (!pill) return;
    pill.style.display = "inline-flex";
    const n = d.running_count || 1;
    const txt = (a.kind_cn || "任务") + " · " + (a.stage || "") + " " + a.percent + "%"
      + (n > 1 ? "  ＋" + (n - 1) : "");
    if (txt !== last) {
      last = txt;
      pill.innerHTML = '<span class="sp"></span><span class="tx">' + esc((a.kind_cn || "任务") + " · " + (a.stage || ""))
        + "</span><b>" + a.percent + "%</b>"
        + (n > 1 ? '<span class="tx" title="还有 ' + (n - 1) + ' 个任务在跑">＋' + (n - 1) + "</span>" : "");
      pill.title = "点这里看任务进度和日志：" + (a.title || a.kind_cn)
        + (n > 1 ? "（同时还有 " + (n - 1) + " 个任务在跑）" : "");
    }
  }

  function boot() {
    document.body.insertAdjacentHTML("afterbegin", CSS + '<div id="jobline"><i></i></div>');
    const nav = document.querySelector("header #nav");
    if (nav) {
      nav.insertAdjacentElement("afterend",
        Object.assign(document.createElement("div"), { id: "jobpill", title: "任务进度" }));
    }
    const pill = document.querySelector("#jobpill");
    if (pill) pill.onclick = function () { if (typeof goTab === "function") goTab("progress"); };
    tick();
    setInterval(tick, 2000);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
