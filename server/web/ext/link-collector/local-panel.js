/* 本地采集面板（独立版）—— 直接读写 chrome.storage.local，不需要服务器
 * 清单：localLinks = [{url,kind,name,added,want,downloaded,path,chars,archived}]
 * 下载：md 由后台直接抓原文；网页/语雀/公众号 开后台标签页，内容脚本转 Markdown 后存到下载目录。
 */
const $ = s => document.querySelector(s);
const VER = (function () { try { return chrome.runtime.getManifest().version; } catch (e) { return ""; } })();
const DEF_SKIP = ["192.168.7.130", "localhost", "127.0.0.1"];
const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

let ITEMS = [];
let SHOW = "pending";      // pending | done
let Q = "";
let PAUSED = false;
let SKIP = DEF_SKIP.slice();
const picked = new Set();
const DEF_DIR = "知识库采集";
const normDir = v => {
  let d = String(v || "").replace(/\\/g, "/").replace(/^[\/\s]+|[\/\s]+$/g, "").replace(/\/{2,}/g, "/");
  return d && d.length <= 60 ? d : DEF_DIR;
};
const paintDir = d => {
  const tip = $("#tip");
  if (tip) tip.textContent = "文件保存在「下载 / " + d + " / <来源> / <标题> / index.md」";
  const dir = $("#dir");
  if (dir && dir.value !== d) dir.value = d;
};

const bg = (msg) => new Promise(res => {
  try {
    chrome.runtime.sendMessage(msg, r => {
      const err = chrome.runtime.lastError;
      res(err ? { ok: false, error: err.message } : (r || { ok: false }));
    });
  } catch (e) { res({ ok: false, error: String(e && e.message || e) }); }
});

function toast(m) {
  const t = $("#toast");
  t.textContent = m;
  t.classList.add("show");
  clearTimeout(t._t);
  t._t = setTimeout(() => t.classList.remove("show"), 2400);
}

const kindOf = u => /yuque\.com/i.test(u) ? "语雀" : /mp\.weixin\.qq\.com/i.test(u) ? "公众号" : /\.md($|[?#])/i.test(u) ? "md" : "网页";
const normU = u => String(u || "").trim().replace(/#.*$/, "").replace(/\/+$/, "");

function skipHit(u) {
  const s = String(u || "").toLowerCase();
  if (!s) return false;
  let h = "";
  try { h = new URL(s).hostname.toLowerCase(); } catch (e) { }
  return SKIP.some(x => {
    x = String(x || "").trim().toLowerCase();
    if (!x) return false;
    if (x.startsWith("*.")) return h.endsWith(x.slice(1));
    if (x.includes("://")) return s.startsWith(x);
    return h === x || h.endsWith("." + x) || s.startsWith(x);
  });
}

/* ---------- 渲染 ---------- */
function view() {
  const kw = Q.trim().toLowerCase();
  return ITEMS.filter(it => (SHOW === "done" ? it.downloaded : !it.downloaded))
    .filter(it => !kw || (it.name + " " + it.url + " " + (it.kind || "")).toLowerCase().includes(kw));
}

function paint() {
  const pend = ITEMS.filter(i => !i.downloaded).length;
  const done = ITEMS.filter(i => i.downloaded).length;
  $("#tabPending").textContent = `待处理 ${pend}`;
  $("#tabDone").textContent = `已归档 ${done}`;
  $("#tabPending").classList.toggle("on", SHOW === "pending");
  $("#tabDone").classList.toggle("on", SHOW === "done");
  $("#cnt").textContent = `清单共 ${ITEMS.length} 条 · 已保存 ${done} 条`;

  const st = $("#clState");
  st.className = "clstate" + (PAUSED ? " pz" : "");
  st.innerHTML = PAUSED
    ? `<span style="color:#a96a00;font-weight:600">⏸ 采集已暂停</span><span class="muted">浏览网页不再自动收链接，加入也会被拦下</span>
       <button class="btn mini" id="stRun" style="margin-left:auto">▶ 开始采集</button>`
    : `<span style="color:#0f8a5c;font-weight:600">● 采集进行中</span><span class="muted">独立版：本地转换 + 本地保存，不经过任何服务器</span>
       <button class="btn mini" id="stPause" style="margin-left:auto">⏸ 暂停采集</button>`;
  const a = $("#stRun"), b = $("#stPause");
  if (a) a.onclick = () => setPause(false);
  if (b) b.onclick = () => setPause(true);

  const list = view();
  $("#body").innerHTML = list.map(it => `
    <tr data-u="${esc(it.url)}">
      <td><input type="checkbox" class="ck" data-u="${esc(it.url)}" ${picked.has(it.url) ? "checked" : ""}></td>
      <td class="t" title="${esc(it.name)}">${esc(it.name || "（未命名）")}</td>
      <td>${esc(it.kind || kindOf(it.url))}</td>
      <td class="u"><a href="${esc(it.url)}" target="_blank" rel="noopener" title="${esc(it.url)}">${esc(it.url)}</a></td>
      <td>${it.downloaded ? `<span class="tag ok">已保存</span>` : (it.want ? `<span class="tag wait">转换中</span>` : `<span class="tag">待处理</span>`)}</td>
      <td class="act">
        ${it.downloaded ? "" : `<button class="btn mini" data-dl="${esc(it.url)}">下载</button>`}
        ${it.downloaded && it.path ? `<button class="btn mini" data-open="${esc(it.path)}">打开目录</button>` : ""}
        <button class="btn mini danger" data-del="${esc(it.url)}">删除</button>
      </td>
    </tr>`).join("") ||
    `<tr><td colspan="6" class="muted" style="padding:16px">${SHOW === "done"
      ? "还没有保存过文档：打开一个网页点「下载」，转好就会出现在这里。"
      : "这边是空的：把链接粘到上面点「加入待处理」，或在「设置」里打开自动收集。"}</td></tr>`;

  $("#body").querySelectorAll(".ck").forEach(c => {
    c.onchange = () => { c.checked ? picked.add(c.dataset.u) : picked.delete(c.dataset.u); syncAll(); };
  });
  $("#body").querySelectorAll("button[data-dl]").forEach(b => {
    b.onclick = async () => {
      b.disabled = true; b.textContent = "转换中…";
      const r = await bg({ type: "kb:localDownload", url: b.dataset.dl, title: (ITEMS.find(i => i.url === b.dataset.dl) || {}).name });
      if (!r.ok) { toast("下载失败：" + (r.error || "未知错误")); b.disabled = false; b.textContent = "下载"; return; }
      if (r.queued) toast(r.note || "已在后台打开页面，转好会自动保存");
      else toast("已保存到：" + (r.path || ""));
      setTimeout(load, 800);
    };
  });
  $("#body").querySelectorAll("button[data-del]").forEach(b => {
    b.onclick = async () => {
      if (!confirm("从清单里删掉这条？\n\n" + b.dataset.del)) return;
      await bg({ type: "kb:localDel", urls: [b.dataset.del] });
      picked.delete(b.dataset.del);
      load();
    };
  });
  $("#body").querySelectorAll("button[data-open]").forEach(b => {
    b.onclick = () => {
      const p = b.dataset.open || "";
      try { chrome.downloads.showDefaultFolder(); } catch (e) { toast("文件在：" + p); }
    };
  });
  syncAll();
}

function syncAll() {
  const vis = view().map(i => i.url);
  const on = vis.filter(u => picked.has(u));
  const all = $("#all");
  all.checked = vis.length > 0 && on.length === vis.length;
  all.indeterminate = on.length > 0 && on.length < vis.length;
  all.disabled = !vis.length;
  const n = picked.size;
  $("#btnDlSel").textContent = n ? `⬇ 下载选中（${n}）` : "⬇ 下载选中";
  $("#btnDelSel").textContent = n ? `删除选中（${n}）` : "删除选中";
}

/* ---------- 数据 ---------- */
async function load() {
  const st = await chrome.storage.local.get(["paused", "kbSkip", "localAuto", "api", "dir"]);
  PAUSED = !!st.paused;
  SKIP = Array.isArray(st.kbSkip) && st.kbSkip.length ? st.kbSkip : DEF_SKIP.slice();
  $("#skip").value = SKIP.join(", ");
  $("#auto").checked = st.localAuto !== false;
  $("#api").value = st.api || "";
  paintDir(normDir(st.dir));
  const r = await bg({ type: "kb:localList" });
  ITEMS = (r && r.items) || [];
  paint();
}

async function setPause(on) {
  PAUSED = !!on;
  await chrome.storage.local.set({ paused: PAUSED });
  paint();
  if ($("#api").value.trim()) {
    /* 顺带把服务器那边的开关也对齐 */
    try {
      const st = await chrome.storage.local.get(["token"]);
      await fetch($("#api").value.trim().replace(/\/+$/, "") + "/api/collect/pause", {
        method: "POST", headers: { "Content-Type": "application/json", "X-KB-Token": st.token || "" },
        body: JSON.stringify({ on: PAUSED })
      });
    } catch (e) { }
  }
  toast(PAUSED ? "已暂停采集" : "已开启采集");
}

/* ---------- 启动 ---------- */
(async function () {
  $("#ver").textContent = "v" + VER;
  $("#ver2").textContent = VER;
  await load();

  $("#btnPause").onclick = async () => { await setPause(!PAUSED); };
  $("#btnRe").onclick = () => load();

  $("#btnSet").onclick = () => $("#set").classList.toggle("on");
  $("#btnSave").onclick = async () => {
    const skip = ($("#skip").value || "").split(/[,，\s]+/).map(s => s.trim()).filter(Boolean);
    SKIP = skip.length ? skip : DEF_SKIP.slice();
    const dir = normDir($("#dir").value);
    await chrome.storage.local.set({
      kbSkip: SKIP, localAuto: $("#auto").checked, api: $("#api").value.trim(), dir
    });
    $("#skip").value = SKIP.join(", ");
    $("#dir").value = dir;
    paintDir(dir);
    toast("已保存");
    paint();
  };
  $("#btnServer").onclick = () => {
    const a = ($("#api").value || "").trim();
    if (!a) return toast("先填服务器面板地址（例如 http://192.168.7.130:8090）");
    chrome.tabs.create({ url: a.replace(/\/+$/, "") + "/" });
  };

  $("#tabPending").onclick = () => { SHOW = "pending"; picked.clear(); paint(); };
  $("#tabDone").onclick = () => { SHOW = "done"; picked.clear(); paint(); };
  $("#q").oninput = () => { Q = $("#q").value; paint(); };
  $("#all").onchange = () => {
    const on = $("#all").checked;
    view().forEach(i => on ? picked.add(i.url) : picked.delete(i.url));
    paint();
  };

  const add = async withDl => {
    const raw = ($("#urls").value || "").trim();
    if (!raw) return toast("先粘贴链接");
    if (PAUSED) return toast("采集已暂停：先点 ▶ 开始采集");
    const urls = raw.split(/[\s,，、]+/).map(s => s.trim()).filter(Boolean)
      .filter(u => /^https?:\/\//i.test(u) && !skipHit(u));
    if (!urls.length) return toast("没有可加入的地址（白名单里的会被跳过）");
    const r = await bg({ type: "kb:localAdd", urls });
    const added = (r && r.added) || [];
    toast(`加入 ${added.length} 条${urls.length - added.length ? `，跳过 ${urls.length - added.length} 条（重复）` : ""}`);
    $("#urls").value = "";
    await load();
    if (withDl && added.length) {
      for (const u of added) await bg({ type: "kb:localDownload", url: u, title: u });
      toast(`已提交 ${added.length} 条下载，稍后刷新看结果`);
      setTimeout(load, 4000);
    }
  };
  $("#btnAdd").onclick = () => add(false);
  $("#btnAddDl").onclick = () => add(true);

  $("#btnDlSel").onclick = async () => {
    const us = [...picked];
    if (!us.length) return toast("先勾选要下载的条目");
    for (const u of us) await bg({ type: "kb:localDownload", url: u, title: (ITEMS.find(i => i.url === u) || {}).name });
    toast(`已提交 ${us.length} 条`);
    picked.clear();
    setTimeout(load, 4000);
  };
  $("#btnDelSel").onclick = async () => {
    const us = [...picked];
    if (!us.length) return toast("先勾选要删除的条目");
    if (!confirm(`从清单里删除 ${us.length} 条？`)) return;
    await bg({ type: "kb:localDel", urls: us });
    picked.clear();
    load();
  };
  $("#btnFolder").onclick = () => { try { chrome.downloads.showDefaultFolder(); } catch (e) { toast("打开下载目录失败"); } };
  $("#btnStandalone").onclick = () => {
    chrome.tabs.create({ url: "https://github.com/rainayom/RainAYOM.github.io/raw/main/server/web/ext/link-collector.zip" });
  };

  /* 后台转换完会自动更新清单，这里定时轻刷新一次（切走页面就停） */
  let tick = 0;
  setInterval(() => {
    if (document.hidden) return;
    tick++;
    if (tick % 3 === 0) load();
  }, 2000);
})();