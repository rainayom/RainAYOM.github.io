/* ============ 面板内核：共用工具、路由、主题、设置、下载轮询 ============
   每个页面是一个独立文件（web/pages/xxx.js），靠 <script> 按需加载，
   页面里只写自己的 UI 逻辑，改一页不影响别的页面。
   新增页面：在 pages/ 下放一个 js，第一行写元信息即可被自动发现：
     // @page key=storage title=存储 icon=📦 order=60 group=
   group 留空 = 顶部一级页；group=content = 归到「内容中心」左侧栏。            */
const CFG=window.CFG||{};
const ME=CFG.me||{user:"admin",role:"admin"};
const IS_ADMIN=ME.role==="admin";
let PAGES=[];            /* 服务器下发的页面清单 [{key,title,icon,group,file,order}] */
let TABS=[];             /* PAGES 里的一级页（group 为空），用于顶栏 */
const __PAGES={};        /* 已注册的实现：{key:{render}} */
const __LOADED={};       /* 已注入的脚本文件，避免重复加载 */
function kbRegister(o){ if(o&&o.key) __PAGES[o.key]=o; }
/* 页签记忆：刷新后停在原来那一页 */
const NAVUI=Object.assign({tab:"overview"},JSON.parse(localStorage.getItem("kb_nav")||"{}"));
let TAB=NAVUI.tab||"overview", CUR=null;
function saveNav(t){NAVUI.tab=t||TAB;localStorage.setItem("kb_nav",JSON.stringify(NAVUI));}
function goTab(k){if(!k)return;TAB=k;saveNav(k);nav();render();}
/* 按需加载某个页面：只注入那一个 js，页面之间互不影响 */
function ensurePage(key){
 return new Promise(res=>{
  if(!key)return res(null);
  if(__PAGES[key])return res(__PAGES[key]);
  const meta=PAGES.find(p=>p.key===key);
  if(!meta||!meta.file){return res(null)}
  if(__LOADED[meta.file])return res(__PAGES[key]||null);
  __LOADED[meta.file]=1;
  const s=document.createElement("script");
  s.src="/static/pages/"+meta.file+"?v="+encodeURIComponent(CFG.ver||"");
  s.onload=()=>res(__PAGES[key]||null);
  s.onerror=()=>{delete __LOADED[meta.file];res(null)};
  document.head.appendChild(s);
 });
}
async function loadPagesMeta(){
 try{ const r=await api("/api/panel/pages"); PAGES=(r&&r.pages)||[]; }catch(e){ PAGES=[]; }
 TABS=PAGES.filter(p=>!p.group).sort((a,b)=>(a.order||0)-(b.order||0))
   .map(p=>({key:p.key,title:p.title,icon:p.icon}));
 if(!TABS.some(t=>t.key===TAB)&&!grpNames().includes(TAB)) TAB=(TABS[0]||{}).key||"overview";
 prefetchPages();
}
/* ---------------- 「内容」分组：文档 / 文件 / 知识库 共用一个入口，左侧栏切换 ---------------- */
const grpList=()=>PAGES.filter(p=>p.group==="content").sort((a,b)=>(a.order||0)-(b.order||0))
  .map(p=>[p.key,p.title,p.icon]);
const GRPUI=Object.assign({tab:"docs",mode:"pin"},JSON.parse(localStorage.getItem("kb_grp")||"{}"));
function saveGrp(){localStorage.setItem("kb_grp",JSON.stringify(GRPUI));}
let CTAB=GRPUI.tab, GRPW=null;   // GRPW：分组内子页面写内容的容器，null 时写 #view
/* 多分组支持：group 同名的一批页面共用一个顶栏入口 + 左侧栏（备份与容灾 = 整库/文件/镜像） */
const GROUPS={content:{title:"内容中心",icon:"📚"},backup:{title:"备份与容灾",icon:"🛡"}};
const grpItems=g=>PAGES.filter(p=>p.group===g).sort((a,b)=>(a.order||0)-(b.order||0))
  .map(p=>[p.key,p.title,p.icon]);
const grpNames=()=>[...new Set(PAGES.filter(p=>p.group).map(p=>p.group))];
const GRP2=()=>Object.assign({},JSON.parse(localStorage.getItem("kb_grp2")||"{}"));
function grpSave2(g,k){const m=GRP2();m[g]=k;localStorage.setItem("kb_grp2",JSON.stringify(m));}
const V=()=>({set innerHTML(h){(GRPW||$("#view")).innerHTML=h},get innerHTML(){return (GRPW||$("#view")).innerHTML}});
const $=s=>document.querySelector(s);
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function toast(m){const t=$("#toast");t.textContent=m;t.classList.add("show");clearTimeout(t._t);t._t=setTimeout(()=>t.classList.remove("show"),2600);}
/* 入口按钮图标：名称里已带 emoji 就用名称的，否则按地址补 */
const EMOJI_RE=/^(?:[\u2600-\u27BF\uFE0F\u{1F000}-\u{1FAFF}]|\uD83C|\uD83D|\uD83E)/u;
function linkIcon(url,label){
  if(EMOJI_RE.test(String(label||"").trim()))return "";
  if(/github\.com/i.test(url))return "🐙 ";
  if(/github\.io/i.test(url))return "🌐 ";
  return "🖥 ";
}
/* 顶部居中结果条：成功绿勾，失败红叉 */
let BT=null;
function banner(kind,msg){
  const b=$("#banner");if(!b)return;
  b.className="banner "+(kind==="ok"?"ok":"bad");
  $("#bIco").textContent=kind==="ok"?"✓":"✕";
  $("#bMsg").textContent=msg;
  void b.offsetWidth;
  requestAnimationFrame(()=>b.classList.add("show"));
  clearTimeout(BT);BT=setTimeout(()=>b.classList.remove("show"),4200);
}

/* ---------------- 外观（默认明亮白底，可切回暗色） ---------------- */
let UI=JSON.parse(localStorage.getItem("kb_ui")||"{}");
/* v1.6.0 起默认白色主题：老用户存过 dark 的，也一起切一次（之后各自的切换仍然生效） */
if(UI.skin!=="light1"){UI.skin="light1";UI.theme="light";localStorage.setItem("kb_ui",JSON.stringify(UI));}
const THEME_NAMES={light:"☀️ 明亮",dark:"🌙 暗色",blue:"🩵 浅蓝"};
function applyUI(){
  const th=UI.theme||"light";
  document.body.dataset.theme=th;
  const sel=$("#themeSel");
  if(sel)sel.value=th;
  if(sel)sel.title="切换主题（明亮 / 暗色 / 浅蓝）· 当前："+(THEME_NAMES[th]||th);
}
function saveUI(){localStorage.setItem("kb_ui",JSON.stringify(UI));applyUI();}
const tsel=$("#themeSel");
if(tsel)tsel.onchange=()=>{UI.theme=tsel.value;saveUI();render();};
applyUI();
/* ---------------- 站点设置（存服务器，换浏览器/新部署都跟着走） ---------------- */
function applyCfg(){
  const t=CFG.title||"知识库管理面板";
  const el=$("#ptitle");if(el)el.textContent=t;
  document.title=t;
  if(UI.range==null)UI.range=CFG.range||3600;
  /* 管理员改了默认时间范围，所有人跟着切一次；之后各自的临时选择仍然保留 */
  if(CFG.range&&UI.defRange!==CFG.range){UI.range=CFG.range;UI.defRange=CFG.range;UI.rf=0;UI.rt=0;}
  if(UI.refresh==null)UI.refresh=CFG.refresh||0;
  const sel=$("#refreshSel");if(sel)sel.value=String(UI.refresh);
}
applyCfg();

/* ---------------- 版本号 + 暂停采集 ---------------- */
const PVER=String(CFG.ver||"");
const XVER=String(CFG.extVer||CFG.ver||"");
let PAUSED=!!CFG.paused;
function cmpVer(a,b){
 const pa=String(a||"").split(".").map(n=>parseInt(n,10)||0);
 const pb=String(b||"").split(".").map(n=>parseInt(n,10)||0);
 for(let i=0;i<Math.max(pa.length,pb.length);i++){
  const x=pa[i]||0,y=pb[i]||0; if(x!==y)return x>y?1:-1;
 }
 return 0;
}
function paintVer(){
 const b=$("#pver"); if(!b)return;
 b.textContent="v"+(PVER||"?");
 b.title="面板 v"+(PVER||"?")+"　期望扩展 v"+(XVER||"?");
}
function paintPause(){
 const b=$("#pauseBtn"); if(!b)return;
 b.textContent=PAUSED?"▶":"⏸";
 b.classList.toggle("on",PAUSED);
 b.title=PAUSED?"采集已暂停 · 点这里开启采集":"采集进行中 · 点这里暂停采集（扩展嗅探也会停）";
 const st=$("#clState");
 if(st){
  st.className="clstate "+(PAUSED?"pz":"run");
  st.innerHTML=PAUSED
   ?`<span class="st" style="color:#a96a00">⏸ 采集已暂停</span><span class="muted">扩展打开网页不再自动收链接，手动「加入待处理」也会被拒绝</span>
     <button class="btn mini" id="clResume" style="margin-left:auto">▶ 开始采集</button>`
   :`<span class="st" style="color:var(--ok)">● 采集进行中</span><span class="muted">浏览到语雀 / 公众号 / .md / 正文页会自动收进待处理</span>
     <button class="btn mini" id="clPause" style="margin-left:auto">⏸ 暂停采集</button>`;
  const r=$("#clResume"), p=$("#clPause");
  if(r)r.onclick=()=>togglePause(false);
  if(p)p.onclick=()=>togglePause(true);
 }
}
async function togglePause(on){
 const want=(on===undefined)?!PAUSED:!!on;
 try{
  const r=await api("/api/collect/pause",{method:"POST",body:JSON.stringify({on:want})});
  PAUSED=!!r.paused; CFG.paused=PAUSED;
  paintPause();
  /* 让扩展也立刻跟上（不用等它下次打开面板同步） */
  if(extInstalled()) extReq({type:"setPause",on:PAUSED},"setPause",2500).catch(()=>{});
  toast(PAUSED?"已暂停采集：扩展嗅探也停了":"已开启采集");
 }catch(e){toast("切换失败："+e.message)}
}
function checkExtVer(v){
 if(!v||!XVER)return;
 const el=$("#pver");
 if(cmpVer(v,XVER)<0){
  if(el){ el.classList.add("old"); el.textContent="v"+(PVER||"?")+" · 扩展 v"+v;
          el.title=`扩展还是 v${v}，期望 v${XVER}：到 edge://extensions 点「重新加载」`; }
  toast(`扩展 v${v} 偏旧（期望 v${XVER}）：到 edge://extensions 点「重新加载」`);
 }else if(el&&el.classList.contains("old")){
  el.classList.remove("old"); paintVer();
 }
}
function initVerPause(){
 paintVer(); paintPause();
 const b=$("#pauseBtn"); if(b) b.onclick=()=>togglePause();
 /* 面板被扩展调用前先对一次版本；扩展比期望旧就提示 */
 extVersion().then(checkExtVer);
}
initVerPause();
/* ---------------- 刷新 + 时间范围（Grafana 风格） ---------------- */
let RT=null;
function refreshLabel(){return UI.refresh>=60?"1 分钟":(UI.refresh||0)+" 秒"}
/* 刷新只服务概览页：其他页签隐藏控件并停掉定时器 */
function syncRefresh(){
  const on=TAB==="overview";
  ["refreshBtn","refreshSel","rangeBtn"].forEach(id=>{const e=$("#"+id);if(e)e.style.display=on?"":"none"});
  if(RT){clearInterval(RT);RT=null}
  if(!on){const m=$("#tmenu");if(m)m.classList.remove("show");return}
  if(UI.refresh>0)RT=setInterval(()=>doRefresh(true),UI.refresh*1000);
}
function setRefresh(sec){
  UI.refresh=Number(sec)||0;localStorage.setItem("kb_ui",JSON.stringify(UI));
  const sel=$("#refreshSel");if(sel)sel.value=String(UI.refresh);
  syncRefresh();
}
/* 时间范围 */
const RANGES=[[3600,"近 1 小时"],[21600,"近 6 小时"],[86400,"近 24 小时"],[604800,"近 7 天"]];
const fmtT=t=>new Date(t*1000).toLocaleString("zh-CN",{month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",hour12:false});
function rangeLabel(){
  if(UI.rf&&UI.rt)return fmtT(UI.rf)+" → "+fmtT(UI.rt);
  const r=RANGES.find(x=>x[0]===(UI.range||3600));
  return r?r[1]:"近 1 小时";
}
function syncRangeUI(){
  const b=$("#rangeBtn");if(b)b.textContent=rangeLabel()+" ▾";
  document.querySelectorAll("#tmenu .it").forEach(el=>{
    el.classList.toggle("on",!UI.rf&&!UI.rt&&Number(el.dataset.r)===(UI.range||3600))});
}
function histUrl(){
  const now=Math.floor(Date.now()/1000);
  let q="/api/history?max=600";
  if(UI.rf&&UI.rt)q+="&from="+UI.rf+"&to="+UI.rt;
  else q+="&from="+(now-(UI.range||3600));
  return q;
}
$("#rangeBtn").onclick=e=>{e.stopPropagation();$("#tmenu").classList.toggle("show")};
document.addEventListener("click",e=>{
  if(!e.target.closest("#tmenu")&&!e.target.closest("#rangeBtn")){const m=$("#tmenu");if(m)m.classList.remove("show")}});
$("#tmenu").onclick=e=>{
  const it=e.target.closest(".it");if(!it)return;
  UI.range=Number(it.dataset.r);UI.rf=0;UI.rt=0;saveUI();syncRangeUI();
  $("#tmenu").classList.remove("show");
  if(TAB==="overview")vOverview();
};
$("#tApply").onclick=()=>{
  const f=$("#tFrom").value,t=$("#tTo").value;
  if(!f||!t)return toast("请先选开始和结束时间");
  const fs=Math.floor(new Date(f).getTime()/1000),ts=Math.floor(new Date(t).getTime()/1000);
  if(!fs||!ts)return toast("时间格式不对");
  if(ts<=fs)return toast("结束时间要晚于开始时间");
  UI.rf=fs;UI.rt=ts;saveUI();syncRangeUI();
  $("#tmenu").classList.remove("show");
  if(TAB==="overview")vOverview();
};
syncRangeUI();
/* ---------------- 设置弹窗 ---------------- */
const RANGE_OPTS=[[3600,"近 1 小时"],[21600,"近 6 小时"],[86400,"近 24 小时"],[604800,"近 7 天"]];
const REFRESH_OPTS=[[0,"手动刷新"],[5,"5 秒"],[30,"30 秒"],[60,"1 分钟"]];
function lrowHtml(l){
  l=l||{};
  return `<div class="lrow"><input class="lbn" value="${esc(l.label||"")}" placeholder="名称" maxlength="24"><input class="lurl" value="${esc(l.url||"")}" placeholder="https://…"><button class="btn danger ldel" title="删除这个入口">✕</button></div>`;
}
/* 自定义指标：数据源 + 单位换算 + 小数位 */
const CUSTOM_SRC=[["b","文档整体占用（字节）"],["i","引用图片占用（字节）"],["x","正文占用（字节）"],
 ["d","文档篇数"],["s","在线服务数"],["u","磁盘使用率 %"],["c","CPU 使用率 %"],["m","内存使用率 %"]];
const CUSTOM_DIV=[[1,"不换算"],[1048576,"÷1 MB"],[1073741824,"÷1 GB"]];
function crowHtml(c){
  c=c||{};const key=c.key||"b";
  return `<div class="crow">
   <input class="clb" value="${esc(c.label||"")}" placeholder="指标名称" maxlength="16">
   <select class="ckey">${CUSTOM_SRC.map(([v,n])=>`<option value="${v}"${v===key?" selected":""}>${n}</option>`).join("")}</select>
   <input class="cunit" value="${esc(c.unit||"")}" placeholder="单位" maxlength="8">
   <select class="cdiv">${CUSTOM_DIV.map(([v,n])=>`<option value="${v}"${v===Number(c.div||1)?" selected":""}>${n}</option>`).join("")}</select>
   <input class="cdec" type="number" min="0" max="3" value="${c.dec==null?1:c.dec}">
   <button class="btn danger cdel" title="删除这个指标">✕</button></div>`;
}
function openSettings(cfg){
  cfg=cfg||CFG;
  const m=$("#modal");
  m.innerHTML=`<div class="mbox">
   <div class="spread"><h3 style="margin:0">设置</h3><button class="btn" id="mX" title="关闭">✕</button></div>
   <div class="form">
    <label>面板标题<input id="sTitle" value="${esc(cfg.title||"")}" maxlength="40"></label>
    <label>线上站点根地址（「线上预览」跳转用，需以 / 结尾）<input id="sBase" value="${esc(cfg.site_base||"")}" placeholder="https://xxx.github.io/"></label>
    <div class="row" style="margin-top:4px"><b style="font-size:12.5px">入口按钮</b><span class="muted">显示在概览页顶部，最多 6 个</span></div>
    <div id="sLinks">${(cfg.links||[]).map(lrowHtml).join("")}</div>
    <div class="row"><button class="btn" id="sAdd">＋ 添加入口</button></div>
    <div class="grid2">
     <label>默认时间范围<select id="sRange">${RANGE_OPTS.map(([v,n])=>`<option value="${v}"${v===cfg.range?" selected":""}>${n}</option>`).join("")}</select></label>
     <label>默认自动刷新<select id="sRefresh">${REFRESH_OPTS.map(([v,n])=>`<option value="${v}"${v===cfg.refresh?" selected":""}>${n}</option>`).join("")}</select></label>
    </div>
    ${(()=>{const g=cfg.github||{};return `
    <div class="row" style="margin-top:10px;padding-top:10px;border-top:1px solid var(--line)">
     <b style="font-size:12.5px">GitHub 发布</b><span class="muted">推送到自己的仓库，换仓库只改这里</span>
     <button class="btn mini" id="sGhWiz" type="button">打开发布向导 →</button>
     <a class="muted" href="${MURL("github","step1")}" target="_blank" rel="noopener" style="font-size:12px">手册</a></div>
    <div class="grid2">
     <label>仓库 owner/repo<input id="sGr" value="${esc(g.owner_repo||"")}" placeholder="用户名/仓库名"></label>
     <label>发布分支<input id="sGb" value="${esc(g.branch||"gh-pages")}" placeholder="gh-pages"></label>
    </div>
    <div class="grid2">
     <label>认证方式<select id="sGa"><option value="ssh"${g.auth!=="token"?" selected":""}>SSH 私钥</option><option value="token"${g.auth==="token"?" selected":""}>Personal Access Token</option></select></label>
     <label>Pages 访问地址<input id="sGp" value="${esc(g.pages_url||"")}" placeholder="https://用户名.github.io/"></label>
    </div>
    <label>SSH 私钥路径<input id="sGk" value="${esc(g.ssh_key||"")}" placeholder="/var/lib/mkdocs/.ssh/github_deploy2"></label>
    <label>GitHub Token（只写不读，留空表示不修改）<input id="sGt" type="password" placeholder="已配置则这里显示为空"></label>`})()}
    <div class="row" style="margin-top:10px;padding-top:10px;border-top:1px solid var(--line)">
     <b style="font-size:12.5px">自定义指标</b><span class="muted">画在概览的「自定义指标」卡里</span></div>
    <div class="fh">「单位」只是显示文字；<b>÷1 MB</b> 把字节换算成 MB 再画；小数位同时作用于纵轴刻度与悬停读数。</div>
    <div id="sCus">${((cfg.custom)||[]).map(crowHtml).join("")}</div>
    <div class="row"><button class="btn" id="sCusAdd" type="button">＋ 添加指标</button><span class="muted">最多 4 条</span></div>
    <div class="hint">保存后写入服务器 settings.json；Token 单独存 <code>backup/admin/gh_token</code>（600 权限），页面上永远不会回显。</div>
   </div>
   <div class="row" style="margin-top:14px;justify-content:flex-end">
    <button class="btn" id="sReset">恢复默认</button><button class="btn pri" id="sSave">保存设置</button></div>
  </div>`;
  m.classList.add("show");
  $("#mX").onclick=closeSettings;
  const wiz=$("#sGhWiz");if(wiz)wiz.onclick=()=>openGh();
  $("#sAdd").onclick=()=>{const box=$("#sLinks");if(box.children.length>=6)return toast("最多 6 个入口");box.insertAdjacentHTML("beforeend",lrowHtml({}));};
  $("#sLinks").onclick=e=>{if(e.target.classList.contains("ldel")){if($("#sLinks").children.length<=1)return toast("至少保留一个入口");e.target.closest(".lrow").remove();}};
  const cusAdd=$("#sCusAdd");
  if(cusAdd)cusAdd.onclick=()=>{const box=$("#sCus");if(box.children.length>=4)return toast("最多 4 条自定义指标");box.insertAdjacentHTML("beforeend",crowHtml({}));};
  const cusBox=$("#sCus");
  if(cusBox)cusBox.onclick=e=>{if(e.target.classList.contains("cdel"))e.target.closest(".crow").remove();};
  $("#sReset").onclick=async()=>{try{const d=await api("/api/settings?default=1");openSettings(d);toast("已填入默认值，确认后点保存")}catch(e){toast(e.message)}};
  $("#sSave").onclick=async()=>{
    const links=[...$("#sLinks").querySelectorAll(".lrow")].map(r=>({
      label:r.querySelector(".lbn").value.trim(),url:r.querySelector(".lurl").value.trim()})).filter(l=>l.url);
    const custom=[...$("#sCus").querySelectorAll(".crow")].map(r=>({
      label:r.querySelector(".clb").value.trim(),
      key:r.querySelector(".ckey").value,
      unit:r.querySelector(".cunit").value.trim(),
      div:Number(r.querySelector(".cdiv").value)||1,
      dec:Math.max(0,Math.min(3,Number(r.querySelector(".cdec").value)||0))})).filter(c=>c.label);
    try{
      const r=await api("/api/settings",{method:"POST",body:JSON.stringify({
        title:$("#sTitle").value,site_base:$("#sBase").value,links,custom,
        range:Number($("#sRange").value),refresh:Number($("#sRefresh").value)})});
      CFG=r.settings;UI.range=CFG.range;UI.refresh=CFG.refresh;
      /* GitHub 段单独走 /api/gh/config（token 要写文件、校验更严） */
      const ghBody={owner_repo:$("#sGr").value,branch:$("#sGb").value,auth:$("#sGa").value,
        pages_url:$("#sGp").value,ssh_key:$("#sGk").value};
      const tk=$("#sGt").value.trim();if(tk)ghBody.token=tk;
      try{const g=await api("/api/gh/config",{method:"POST",body:JSON.stringify(ghBody)});
        CFG.github=g.config;}catch(e){banner("bad","GitHub 参数没保存："+e.message);return}
      saveUI();applyCfg();syncRangeUI();syncRefresh();
      closeSettings();banner("ok","设置已保存并生效");
      if(TAB==="overview")vOverview();else render();
    }catch(e){banner("bad","保存失败："+e.message)}
  };
}
function closeSettings(){const m=$("#modal");m.classList.remove("show");m.innerHTML="";}
$("#setBtn").onclick=()=>openSettings();
$("#modal").addEventListener("click",e=>{if(e.target.id==="modal")closeSettings()});
/* ---------------- 账号：头像 / 改密码 / 用户管理 ---------------- */
document.body.classList.toggle("ro",!IS_ADMIN);
(function initMe(){
  const av=$("#avBtn");
  av.textContent=(ME.user||"?").slice(0,1).toUpperCase();
  av.title=ME.user+"（"+(IS_ADMIN?"管理员":"只读账号")+"）";
  $("#uName").textContent=ME.user;
  $("#uRole").textContent=IS_ADMIN?"管理员 · 可读写":"只读账号 · 仅查看";
  av.onclick=e=>{e.stopPropagation();$("#umenu").classList.toggle("show")};
  document.addEventListener("click",e=>{
    if(!e.target.closest("#umenu")&&!e.target.closest("#avBtn"))$("#umenu").classList.remove("show")});
  $("#uMe").onclick=()=>{$("#umenu").classList.remove("show");
    banner("ok",`当前账号 ${ME.user} · ${IS_ADMIN?"管理员":"只读"} · 认证方式 HTTP Basic`);};
  $("#uOut").onclick=()=>{$("#umenu").classList.remove("show");location.href="/logout"};
  $("#uPwd").onclick=()=>{$("#umenu").classList.remove("show");openPwd()};
  $("#uUsers").onclick=()=>{$("#umenu").classList.remove("show");openUsers()};
})();
function openPwd(){
  const m=$("#modal");
  m.innerHTML=`<div class="mbox" style="width:min(430px,96vw)">
   <div class="spread"><h3 style="margin:0">修改密码 · ${esc(ME.user)}</h3><button class="btn" id="mX" title="关闭">✕</button></div>
   <div class="form">
    <label>原密码<input type="password" id="po" autocomplete="current-password"></label>
    <label>新密码（至少 6 位）<input type="password" id="pn" autocomplete="new-password"></label>
    <label>再输一次<input type="password" id="pn2" autocomplete="new-password"></label>
    <div class="hint">改完立即生效。浏览器缓存的旧密码不会自动更新，重新打开页面并输入新密码即可。<a href="${MURL("users","pwd")}" target="_blank" rel="noopener">看说明 ↗</a></div>
   </div>
   <div class="row" style="margin-top:12px;justify-content:flex-end">
    <button class="btn" id="pc">取消</button><button class="btn pri" id="ps">确认修改</button></div>
  </div>`;
  m.classList.add("show");
  $("#mX").onclick=$("#pc").onclick=closeSettings;
  $("#ps").onclick=async()=>{
    const o=$("#po").value,n=$("#pn").value,n2=$("#pn2").value;
    if(!o||!n)return toast("原密码和新密码都要填");
    if(n!==n2)return toast("两次输入的新密码不一致");
    if(n.length<6)return toast("新密码至少 6 位");
    try{const r=await api("/api/me/password",{method:"POST",body:JSON.stringify({old:o,new:n})});
      closeSettings();banner("ok",r.msg||"密码已更新");
    }catch(e){banner("bad","修改失败："+e.message)}
  };
}
function roleTag(r){return r==="admin"?'<span class="roTag" style="border-color:rgba(79,140,255,.6);color:var(--acc)">管理员</span>':'<span class="roTag">只读</span>'}
function userRows(list){
  return list.map(u=>`<tr>
   <td><b>${esc(u.user)}</b>${u.user===ME.user?' <span class="muted">（我）</span>':""}</td>
   <td>${roleTag(u.role)}</td>
   <td>${u.disabled?'<span style="color:#ff9b9b">已禁止登录</span>':'<span style="color:#37b26e">正常</span>'}</td>
   <td class="muted">${esc(u.created||"-")}</td>
   <td style="text-align:right;white-space:nowrap">
    <button class="btn mini ureset" data-u="${esc(u.user)}">重置密码</button>
    <button class="btn mini utog" data-u="${esc(u.user)}" ${u.user===ME.user?"disabled":""}>${u.disabled?"允许登录":"禁止登录"}</button>
    <button class="btn danger mini udel" data-u="${esc(u.user)}" ${u.user===ME.user?"disabled":""}>删除</button>
   </td></tr>`).join("");
}
async function openUsers(){
  const m=$("#modal");
  m.innerHTML=`<div class="mbox" style="width:min(760px,96vw)">
   <div class="spread"><h3 style="margin:0">用户管理</h3><button class="btn" id="mX" title="关闭">✕</button></div>
   <div class="hint" style="margin-top:10px">只读账号能看概览、文档、标签、知识库和备份列表，但不能改任何东西。删除用户不影响已登录的浏览器会话缓存，必要时让对方刷新。<a href="${MURL("users","users")}" target="_blank" rel="noopener">权限说明 ↗</a></div>
   <div id="uList" style="margin-top:10px" class="muted">加载中…</div>
   <div style="margin-top:14px;padding-top:12px;border-top:1px solid var(--line)">
    <b style="font-size:12.5px">添加用户</b>
    <div class="form" style="margin-top:8px">
     <div class="grid2">
      <label>用户名<input id="nu" placeholder="字母数字_-. 2-24 位"></label>
      <label>初始密码<input id="np" type="password" placeholder="至少 6 位"></label>
     </div>
     <label>角色<select id="nr"><option value="viewer">只读（仅查看）</option><option value="admin">管理员（可读写）</option></select></label>
    </div>
    <div class="row" style="margin-top:10px;justify-content:flex-end"><button class="btn pri" id="nuAdd">添加用户</button></div>
   </div>
  </div>`;
  m.classList.add("show");
  $("#mX").onclick=closeSettings;
  const load=async()=>{
    try{const list=await api("/api/users");
      $("#uList").innerHTML=`<table style="width:100%;border-collapse:collapse;font-size:12.5px">
       <thead><tr class="muted" style="text-align:left"><th style="padding:6px 4px">用户</th><th>角色</th><th>状态</th><th>创建时间</th><th></th></tr></thead>
       <tbody>${userRows(list)}</tbody></table>`;
    }catch(e){$("#uList").innerHTML='<span style="color:#ff9b9b">'+esc(e.message)+'</span>'}
  };
  load();
  $("#nuAdd").onclick=async()=>{
    try{await api("/api/users/add",{method:"POST",body:JSON.stringify({
        user:$("#nu").value.trim(),pwd:$("#np").value,role:$("#nr").value})});
      $("#nu").value="";$("#np").value="";banner("ok","用户已添加");load();
    }catch(e){banner("bad","添加失败："+e.message)}
  };
  $("#uList").onclick=async e=>{
    const b=e.target.closest("button");if(!b)return;
    const u=b.dataset.u;
    try{
      if(b.classList.contains("utog")){const r=await api("/api/users/toggle",{method:"POST",body:JSON.stringify({user:u})});
        banner("ok",u+(r.disabled?" 已禁止登录":" 已恢复登录"));load();}
      else if(b.classList.contains("udel")){
        if(!confirm(`确认删除用户 ${u}？此操作不可恢复。`))return;
        await api("/api/users/delete",{method:"POST",body:JSON.stringify({user:u})});
        banner("ok",u+" 已删除");load();}
      else if(b.classList.contains("ureset")){
        const pw=prompt(`给 ${u} 设置新密码（至少 6 位）`);
        if(!pw)return;
        await api("/api/users/reset",{method:"POST",body:JSON.stringify({user:u,pwd:pw})});
        banner("ok",u+" 密码已重置");}
    }catch(err){banner("bad",err.message)}
  };
}
/* ---------------- 统一日志渲染：分隔线 + 颜色（错红 / 警黄 / 成功绿） ---------------- */
const LG_ERR=/(错误|失败|异常|报错|拒绝|无法|error|fail(ed|ure)?|traceback|exception|panic|denied|refused|✗|❌)/i;
const LG_WARN=/(警告|告警|注意|跳过|忽略|重试|超时|warn(ing)?|⚠)/i;
const LG_OK=/(成功|完成|已推送|已备份|已同步|已恢复|运行正常|一切正常|\bok\b|✔|✅)/i;
function kbLogLines(lines){
  if(lines==null)return [];
  if(Array.isArray(lines))return lines.map(x=>String(x==null?"":x));
  return String(lines).split(/\r?\n/);
}
function kbLogHTML(lines){
  const arr=kbLogLines(lines);
  const sep='<div class="lg-sep">======================</div>';
  const body=arr.map(s=>{
    const raw=s.replace(/\u001b\[[0-9;]*m/g,"");
    let cls="";
    if(LG_ERR.test(raw))cls="lg-err";
    else if(LG_WARN.test(raw))cls="lg-warn";
    else if(LG_OK.test(raw))cls="lg-ok";
    const t=esc(raw);
    return cls?`<div class="${cls}">${t||"&nbsp;"}</div>`:`<div>${t||"&nbsp;"}</div>`;
  }).join("");
  return sep+body+sep;
}
function kbLogPaint(el,lines){if(!el)return;el.innerHTML=kbLogHTML(lines);el.scrollTop=el.scrollHeight;}

/* ---------------- 历史推送日志 ---------------- */
function plRows(rows,filter){
  const list=rows.filter(r=>filter==="all"||(filter==="ok"&&r.ok)||(filter==="bad"&&r.bad));
  if(!list.length)return '<div class="muted" style="padding:14px">这个时间范围内没有符合条件的记录</div>';
  return list.map(r=>`<div class="plrow">
   <div class="spread"><b>${esc(r.time)}</b>
    <span class="roTag" style="${r.ok?"border-color:rgba(31,157,85,.6);color:#37b26e":(r.bad?"border-color:rgba(214,69,69,.6);color:#ff9b9b":"")}">${r.ok?"成功":(r.bad?"失败":"跳过/无改动")}</span></div>
   <pre class="plog">${kbLogHTML(r.text)}</pre></div>`).join("");
}
function openPushLog(){
  const m=$("#modal");
  m.innerHTML=`<div class="mbox" style="width:min(880px,96vw)">
   <div class="spread"><h3 style="margin:0">历史推送日志</h3><button class="btn" id="mX" title="关闭">✕</button></div>
   <div class="hint" style="margin-top:10px">来自 <code>journalctl -u mkdocs-autopush -u mkdocs-autopush-hourly</code>，每次发布聚合成一条：起止时间、是否推送、失败原因。最近的十几条同时显示在概览页底部。</div>
   <div class="row" style="margin-top:10px">
    <select id="plDays"><option value="1">近 1 天</option><option value="7" selected>近 7 天</option><option value="30">近 30 天</option></select>
    <select id="plF"><option value="all">全部</option><option value="ok">只看成功</option><option value="bad">只看失败</option></select>
    <button class="btn" id="plRe">刷新</button><span class="muted" id="plCnt"></span>
   </div>
   <div id="plList" style="margin-top:10px;max-height:56vh;overflow:auto">加载中…</div></div>`;
  m.classList.add("show");
  $("#mX").onclick=closeSettings;
  let rows=[];
  const paint=()=>{$("#plList").innerHTML=plRows(rows,$("#plF").value);
    $("#plCnt").textContent=`共 ${rows.length} 条`};
  const load=async()=>{
    $("#plList").innerHTML='<div class="muted" style="padding:14px">读日志中…</div>';
    try{const d=await api("/api/pushlog?days="+$("#plDays").value);rows=d.entries||[];paint()}
    catch(e){$("#plList").innerHTML='<div style="color:#ff9b9b;padding:14px">'+esc(e.message)+'</div>'}
  };
  $("#plDays").onchange=load;$("#plF").onchange=paint;$("#plRe").onclick=load;
  load();
}
/* ---------------- 推送到 GitHub：分步向导 ---------------- */
let GH=null,GHSTEP=1,GHRES=null;
async function openGh(){
  try{GH=await api("/api/gh")}catch(e){return banner("bad","读取发布配置失败："+e.message)}
  GHSTEP=1;GHRES=null;drawGh();
}
function ghSteps(){
  const names=["1 仓库","2 认证","3 Pages","4 Release"];
  return `<div class="steps">${names.map((n,i)=>`<div class="st ${i+1===GHSTEP?"on":""} ${i+1<GHSTEP?"done":""}" data-s="${i+1}">${n}</div>`).join("")}</div>`;
}
function drawGh(){
  const g=(GH&&GH.config)||{},m=$("#modal");
  let body="";
  if(GHSTEP===1)body=`
   <h4>仓库与分支</h4>
   <p class="tip">换成自己的仓库时只改这里：仓库写成 <code>用户名/仓库名</code>，发布分支默认 <code>gh-pages</code>（mike 把站点推到这个分支）。</p>
   <div class="form">
    <div class="grid2">
     <label>仓库 owner/repo<input id="gR" value="${esc(g.owner_repo||"")}" placeholder="rainayom/RainAYOM.github.io"></label>
     <label>发布分支<input id="gB" value="${esc(g.branch||"gh-pages")}"></label>
    </div>
    <div class="fh">仓库填 <code>用户名/仓库名</code>，不带 <code>https://github.com/</code>；分支是 mike 的部署分支，通常 <code>gh-pages</code>。<a href="${MURL("github","step1")}" target="_blank" rel="noopener">看不懂？看第 1 步图解 ↗</a></div>
    <label>Git 远端地址（SSH 方式用）<input id="gRem" value="${esc(g.remote||"")}" placeholder="git@github.com:用户名/仓库.git"></label>
    <div class="fh">以 <code>.git</code> 结尾；SSH 填 <code>git@github.com:用户名/仓库.git</code>，HTTPS 填完整地址即可。</div>
    <label>Pages 访问地址<input id="gP" value="${esc(g.pages_url||"")}" placeholder="https://用户名.github.io/"></label>
    <div class="fh">仓库名是 <code>用户名.github.io</code> 时就是站点根；普通仓库要带 <code>/仓库名/</code>。<a href="${MURL("github","step3")}" target="_blank" rel="noopener">Pages 怎么配 ↗</a></div>
   </div>`;
  else if(GHSTEP===2)body=`
   <h4>认证：让服务器能推得动</h4>
   <p class="tip">两种方式二选一。SSH 私钥最稳（仓库已配好 deploy key）；Token 适合换机器或不想管密钥，需要 <code>repo</code> 权限，配好后同样能调 API 建 Release。</p>
   <div class="form">
    <label>认证方式<select id="gA"><option value="ssh"${g.auth!=="token"?" selected":""}>SSH 私钥（推荐）</option><option value="token"${g.auth==="token"?" selected":""}>Personal Access Token</option></select></label>
    <div class="fh">SSH：公钥贴到仓库 <code>Settings → Deploy keys</code> 并勾 <b>Allow write access</b>；Token：classic token 勾 <code>repo</code>。<a href="${MURL("github","step2")}" target="_blank" rel="noopener">两种方式的操作步骤 ↗</a></div>
    <label>SSH 私钥路径<input id="gK" value="${esc(g.ssh_key||"")}" placeholder="/var/lib/mkdocs/.ssh/github_deploy2"></label>
    <div class="fh">服务器上的绝对路径，权限必须 <code>600</code>、属主 <code>mkdocs</code>，否则 ssh 直接拒绝。</div>
    <label>GitHub Token（只写不读，留空表示不修改）<input id="gT" type="password" placeholder="${GH&&GH.token_set?"已保存，需要换才填":"未配置"}"></label>
    <div class="fh">只有换 token 时才填；保存后写入 <code>backup/admin/gh_token</code>（600），页面永远不回显。</div>
    <div class="hint">服务器上私钥权限必须 600、属主 mkdocs；deploy key 要勾选允许写入（Allow write access）。</div>
   </div>`;
  else if(GHSTEP===3)body=`
   <h4>GitHub Pages</h4>
   <p class="tip">站点地址：<code>${esc(g.pages_url||"-")}</code>，发布分支 <code>${esc(g.branch||"gh-pages")}</code>。点下面的按钮会调 GitHub API 把 Pages 源指到这个分支；已经开过会提示无需重复。</p>
   <div class="form">
    <div class="hint">如果仓库是 <code>用户名.github.io</code>，Pages 根路径即站点根；普通仓库会挂在 <code>/仓库名/</code> 下，记得把上面的访问地址一起改。</div>
    <div class="fh">按钮走 GitHub API，需要第 2 步的 Token；不想给 token 就点右边链接去网页手动开。<a href="${MURL("github","step3")}" target="_blank" rel="noopener">Pages 配置说明 ↗</a></div>
   </div>
   <div class="row" style="margin-top:10px"><button class="btn" id="gPg">检查并启用 Pages</button>
    <a class="btn" href="https://github.com/${esc(g.owner_repo||"")}/settings/pages" target="_blank" rel="noopener">打开仓库 Pages 设置 ↗</a></div>`;
  else body=`
   <h4>创建 Release</h4>
   <p class="tip">发布前先把版本号写进 <code>mkdocs.yml</code>，再在这里打 tag。可勾选服务器上的打包产物一并上传（离线安装包）。</p>
   <div class="form">
    <div class="grid2">
     <label>版本号<input id="gTag" value="${esc(GH&&GH.last_tag&&GH.last_tag[0]==="v"?GH.last_tag:"v1.4.0")}" placeholder="v1.4.0"></label>
     <label>标题<input id="gName" placeholder="留空则与版本号一致"></label>
    </div>
    <div class="fh">版本号形如 <code>v1.4.0</code>，可带 <code>-rc.1</code> 后缀；当前仓库最新 tag：<code>${esc((GH&&GH.last_tag)||"无")}</code>。<a href="${MURL("github","step4")}" target="_blank" rel="noopener">Release 说明 ↗</a></div>
    <label>更新说明<textarea id="gBody" rows="6" style="background:var(--code);border:1px solid var(--line);border-radius:6px;padding:8px;color:var(--fg);font-size:12.5px;font-family:inherit" placeholder="## 变更&#10;- 管理面板新增发布向导"></textarea></label>
    <label style="flex-direction:row;align-items:center;gap:8px"><input type="checkbox" id="gPre" style="width:auto"> 标记为预发布（prerelease）</label>
    ${(GH&&GH.assets&&GH.assets.length)?`<label>随版本上传的离线包（packaging/out/）
      <div style="display:flex;flex-direction:column;gap:5px;margin-top:2px">
      ${GH.assets.map(a=>`<label style="flex-direction:row;align-items:center;gap:7px;font-size:12px;color:var(--fg)"><input type="checkbox" class="gAsset" value="${esc(a)}" checked style="width:auto">${esc(a)}</label>`).join("")}
      </div></label>`:`<div class="muted">服务器上暂无打包产物（packaging/out/*.tar.gz），只建 Release 不上传附件。</div>`}
    <div class="hint">创建后到 Releases 页面即可看到；附件文件名保持 <code>.tar.gz</code> 结尾。</div>
   </div>
   ${GHRES?`<div class="hint" style="margin-top:10px;${GHRES.ok?"":"border-left-color:#d64545"}">${esc(GHRES.msg||"")}${GHRES.html_url?` · <a href="${esc(GHRES.html_url)}" target="_blank" rel="noopener">查看 Release ↗</a>`:""}${(GHRES.assets||[]).map(a=>`<div>${esc(a)}</div>`).join("")}</div>`:""}`;
  m.innerHTML=`<div class="mbox" style="width:min(700px,96vw)">
   <div class="spread"><h3 style="margin:0">🚀 推送到 GitHub</h3><button class="btn" id="mX" title="关闭">✕</button></div>
   ${ghSteps()}
   <div class="wiz">${body}</div>
   <div class="row" style="margin-top:14px;justify-content:space-between">
    <div class="row">
     <button class="btn" id="gPrev" ${GHSTEP===1?"disabled":""}>← 上一步</button>
     <button class="btn" id="gNext" ${GHSTEP===4?"disabled":""}>下一步 →</button>
    </div>
    <div class="row">
     <button class="btn" id="gTest">测试连接</button>
     <button class="btn pri" id="gSave">${GHSTEP===4?"创建 Release":(GHSTEP===3?"保存":"保存本步")}</button>
    </div>
   </div>
  </div>`;
  m.classList.add("show");
  $("#mX").onclick=closeSettings;
  document.querySelectorAll(".steps .st").forEach(el=>el.onclick=()=>{GHSTEP=Number(el.dataset.s);drawGh()});
  $("#gPrev").onclick=()=>{if(GHSTEP>1){GHSTEP--;drawGh()}};
  $("#gNext").onclick=()=>{if(GHSTEP<4){GHSTEP++;drawGh()}};
  $("#gTest").onclick=async()=>{
    const b=$("#gTest");b.disabled=true;b.innerHTML='<span class="spin"></span>';
    try{const r=await api("/api/gh/test",{method:"POST",body:"{}"});
      banner(r.ok?"ok":"bad",r.msg);
    }catch(e){banner("bad","测试失败："+e.message)}
    b.disabled=false;b.textContent="测试连接";
  };
  const pg=$("#gPg");
  if(pg)pg.onclick=async()=>{
    pg.disabled=true;
    try{const r=await api("/api/gh/pages",{method:"POST",body:"{}"});banner(r.ok?"ok":"bad",r.msg)}
    catch(e){banner("bad",e.message)}
    pg.disabled=false;
  };
  $("#gSave").onclick=async()=>{
    try{
      if(GHSTEP===1){
        const r=await api("/api/gh/config",{method:"POST",body:JSON.stringify({
          owner_repo:$("#gR").value,branch:$("#gB").value,remote:$("#gRem").value,
          pages_url:$("#gP").value,ssh_key:g.ssh_key||"",auth:g.auth||"ssh"})});
        GH.config=r.config;CFG.github=r.config;banner("ok","仓库参数已保存");GHSTEP=2;drawGh();return;
      }
      if(GHSTEP===2){
        const body={owner_repo:g.owner_repo,branch:g.branch,remote:g.remote,pages_url:g.pages_url,
          auth:$("#gA").value,ssh_key:$("#gK").value};
        const t=$("#gT").value.trim();if(t)body.token=t;
        const r=await api("/api/gh/config",{method:"POST",body:JSON.stringify(body)});
        GH.config=r.config;GH.token_set=r.token_set;CFG.github=r.config;banner("ok","认证参数已保存");GHSTEP=3;drawGh();return;
      }
      if(GHSTEP===3){banner("ok","Pages 参数已就绪，可以进入第 4 步创建 Release");GHSTEP=4;drawGh();return;}
      const r=await api("/api/gh/release",{method:"POST",body:JSON.stringify({
        tag:$("#gTag").value.trim(),name:$("#gName").value.trim(),body:$("#gBody").value,
        prerelease:$("#gPre").checked,
        assets:[...document.querySelectorAll(".gAsset:checked")].map(x=>x.value)})});
      GHRES=r;banner(r.ok?"ok":"bad",r.msg||"已提交");drawGh();
      if(r.ok&&TAB==="overview")vOverview();
    }catch(e){banner("bad","操作失败："+e.message)}
  };
}
$("#ghBtn").onclick=()=>openGh();
function editDirty(){const ed=$("#ed");return TAB==="content"&&CTAB==="docs"&&ed&&!ed.disabled&&ed.value!==(window._saved||"")}
async function doRefresh(auto){
  if(TAB!=="overview"||window._pushing)return;
  const b=$("#refreshBtn");if(b)b.classList.add("sp");
  window.SILENT=auto;
  try{ await vOverview(); }
  catch(e){if(!auto)toast(e.message)}
  finally{
    window.SILENT=false;
    setTimeout(()=>{const x=$("#refreshBtn");if(x)x.classList.remove("sp")},420);
    syncRefresh();
  }
}
$("#refreshBtn").onclick=()=>doRefresh(false);
$("#refreshSel").onchange=e=>setRefresh(e.target.value);
$("#refreshSel").value=String(UI.refresh||0);
setRefresh(UI.refresh||0);
/* 二次确认：两次都点确定才执行 */
function confirm2(a,b){return confirm(a)&&confirm(b||a)}

/* ---------------- 文档路径 -> 线上 URL ---------------- */
function siteUrl(p){
  let s=p.replace(/\.md$/,"");
  if(s.endsWith("/index"))s=s.slice(0,-6); else if(s==="index")s="";
  const parts=s.split("/").filter(Boolean).map(encodeURIComponent).join("/");
  const base=CFG.site_base||"https://rainayom.github.io/";
  return base+"latest/"+(parts?parts+"/":"");
}
/* ---------------- 采集白名单 ---------------- */
window._SKIP=[(location.hostname||""),"localhost","127.0.0.1","192.168.7.130"];
function skipHit(u){
 const s=String(u||"").toLowerCase(); if(!s)return false;
 let h=""; try{h=new URL(s).hostname.toLowerCase()}catch(e){}
 return (window._SKIP||[]).some(x=>{x=String(x||"").toLowerCase(); if(!x)return false;
   if(x.startsWith("*."))return h.endsWith(x.slice(1));
   if(x.includes("://"))return s.startsWith(x);
   return h===x||h.endsWith("."+x)||s.startsWith(x);});
}
async function loadSkip(){try{const r=await api("/api/links/skip");if(r&&Array.isArray(r.hosts)&&r.hosts.length)window._SKIP=r.hosts}catch(e){}return window._SKIP;}

/* ---------------- 已入库文档 -> 本机站点页面地址 ---------------- */
function docPageUrl(p){
 let s=String(p||"").replace(/\.md$/,"");
 if(s.endsWith("/index"))s=s.slice(0,-6); else if(s==="index")s="";
 const parts=s.split("/").filter(Boolean).map(encodeURIComponent).join("/");
 return location.protocol+"//"+location.hostname+":8000/"+(parts?parts+"/":"");
}

async function api(p,opt){const r=await fetch(p,{headers:{"Content-Type":"application/json"},...opt});
 if(!r.ok){let e={};try{e=await r.json()}catch{};throw new Error(e.error||r.status+" "+r.statusText)}
 return r.headers.get("content-type").includes("json")?r.json():r.text();}
/* 顶栏项：一级页 + 一个「内容中心」（把 group=content 的那些页收进去） */
function navList(){
 const out=TABS.slice();
 grpNames().reverse().forEach(g=>{
  const G=GROUPS[g]||{title:g,icon:"📁"};
  out.splice(Math.min(1,out.length),0,{key:g,title:G.title,icon:G.icon});
 });
 return out;
}
function nav(){$("#nav").innerHTML=navList().map(({key:k,title:t,icon:ic})=>`<button data-k="${k}" class="${k===TAB?"on":""}" title="${t}"><span class="nic">${ic||""}</span><span>${t}</span></button>`).join("");
 $("#nav").onclick=e=>{const b=e.target.closest("button[data-k]");const k=b&&b.dataset.k;
  if(k&&k!==TAB){goTab(k);}};}
/* 骨架屏：页面脚本还没到位时先把版式画出来，别让用户对着白屏等 */
function sklPage(title,icon){
 return `<div class="sklhead">${icon?`<span class="skic">${icon}</span>`:""}<b>${esc(title||"加载中")}</b><span class="spin" style="margin-left:2px"></span></div>
 <div class="sklgrid">
  ${`<div class="card sklcard"><i class="skl w40"></i><i class="skl w70"></i><i class="skl w55"></i></div>`.repeat(3)}
 </div>
 <div class="card sklcard" style="margin-top:12px"><i class="skl w40"></i><i class="skl w70"></i><i class="skl w55"></i><i class="skl w40"></i></div>`;
}
/* 空闲时预取其它页面的 js：点过去不用等下载（几 KB，一次就够） */
let __PREFETCHED=0;
function prefetchPages(){
 if(__PREFETCHED)return; __PREFETCHED=1;
 const list=(PAGES||[]).map(p=>p.file).filter(Boolean);
 list.forEach((f,i)=>setTimeout(()=>{
  if(__LOADED[f])return;
  const l=document.createElement("link");
  l.rel="prefetch"; l.as="script";
  l.href="/static/pages/"+f+"?v="+encodeURIComponent(CFG.ver||"");
  document.head.appendChild(l);
 },300+i*120));
}
/* 渲染当前页：先画骨架 → 等页面脚本 → 交给它自己画 */
async function render(){nav();syncRefresh();GRPW=null;
 /* 切页时收掉上一页的全屏弹层与异常提示，避免盖在新页面上 */
 const _of=$("#ovFullPage");if(_of)_of.classList.remove("show");
 const _oa=$("#ovAlert");if(_oa)_oa.classList.remove("show");
 window._ovMounted=false;
 if(TAB==="content"){vContent();return}
 if(grpNames().includes(TAB)){vGroup(TAB);return}
 const meta=PAGES.find(p=>p.key===TAB);
 if(!__PAGES[TAB]) V().innerHTML=sklPage(meta&&meta.title,meta&&meta.icon);
 const page=await ensurePage(TAB);
 if(page&&page.render)page.render();
 else V().innerHTML='<div class="card"><b>页面没加载出来</b><div class="muted" style="margin-top:6px">检查 web/pages/ 下有没有 '+esc(TAB)+'.js，或刷新重试。</div></div>';
}

/* 通用分组页：任意 group 一批页面共用左侧栏 */
async function vGroup(name){
 const GRP=grpItems(name);
 if(!GRP.length){$("#view").innerHTML='<div class="muted">还没有分组页面</div>';return}
 const mem=GRP2(); let ct=mem[name];
 if(!GRP.some(x=>x[0]===ct)) ct=GRP[0][0];
 mem[name]=ct; localStorage.setItem("kb_grp2",JSON.stringify(mem));
 const G=GROUPS[name]||{title:name,icon:"📁"};
 const KBHINT={
  backup:"\u{1F4BE} <b>整库快照</b>：误删误改后<b>整站回滚</b> —— 含文档 + 配置 + 数据库的整库打包，保留 15 份。",
  kbfiles:"\u{1F5C4} <b>文件备份</b>：<b>换机重建 / 异地留档</b> —— 4 个 .tar.zst 压缩包（前端·后端·文档·待归档），保留 5 份，自动推 SMB 和另一台机器。",
  mirror:"\u{1F6F0} <b>镜像同步</b>：<b>故障秒切</b> —— 不是压缩包，是 7.130 上的在线副本，每 5 分钟单向同步，7.40 挂了直接切站。"
 };
 GRPW=null;
 $("#view").innerHTML=`<div id="grpwrap" style="display:flex;flex-direction:column;gap:10px">
  <div class="card kbhint" style="padding:8px 10px;font-size:12px;line-height:1.55">${KBHINT[ct]||""}</div>
  <div class="grp m-pin" id="grp2">
   <aside class="grpnav">
    <div class="grpnav-h"><span class="ttl">${esc(G.title)}</span></div>
    ${GRP.map(([k,t,ic])=>`<button class="gbtn${k===ct?" on":""}" data-g2="${k}"><span class="ic">${ic}</span><span>${t}</span></button>`).join("")}
    <div class="grpnav-f">三者互补：整库回滚 · 文件重建 · 镜像切换</div>
   </aside>
   <div class="grpbody" id="grpBody2"></div>
  </div>
 </div>`;
 $("#grp2").querySelectorAll(".gbtn").forEach(b=>b.onclick=()=>{
  if(b.dataset.g2===ct)return; grpSave2(name,b.dataset.g2); vGroup(name);});
 GRPW=$("#grpBody2");
 const cur=GRP.find(x=>x[0]===ct)||GRP[0];
 if(!__PAGES[ct]) GRPW.innerHTML=sklPage(cur[1],cur[2]);
 const page=await ensurePage(ct);
 if(page&&page.render){
  try{ await page.render(); }
  catch(e){ const box=document.querySelector("#grpBody2");
   if(box) box.innerHTML='<div class="card"><b>子页面渲染出错</b><div class="muted" style="margin-top:6px">'+esc(String(e&&e.message||e))+'</div></div>'; }
 } else if(GRPW) GRPW.innerHTML='<div class="muted">这个子页面没加载出来：'+esc(ct)+'</div>';
}

/* 分组页：左侧栏（固定/悬浮/隐藏）+ 右侧子页面 */
async function vContent(){
 const GRP=grpList();
 if(!GRP.length){$("#view").innerHTML='<div class="muted">还没有分组页面</div>';return}
 const g=GRP.find(x=>x[0]===CTAB)||GRP[0]; CTAB=g[0]; GRPUI.tab=CTAB;
 const pin=GRPUI.mode!=="float", hidden=GRPUI.mode==="hide";
 GRPW=null;
 $("#view").innerHTML=`<div class="grp m-${GRPUI.mode}" id="grp">
  <aside class="grpnav" id="grpNav">
   <div class="grpnav-h"><span class="ttl">内容</span>
    <button class="gicon" id="grpPin" title="${pin?"切换为悬浮":"切换为固定"}">${pin?"📌":"🪟"}</button>
    <button class="gicon" id="grpHide" title="隐藏左侧栏">‹</button></div>
   ${GRP.map(([k,t,ic])=>`<button class="gbtn${k===CTAB?" on":""}" data-c="${k}"><span class="ic">${ic}</span><span>${t}</span></button>`).join("")}
   <div class="grpnav-f">${hidden?"已隐藏":(pin?"已固定":"悬浮中")}</div>
  </aside>
  <div class="grpbody" id="grpBody"></div>
  ${hidden?'<button class="grpshow" id="grpShow" title="显示左侧栏">☰</button>':""}
 </div>`;
 $("#grp").querySelectorAll(".gbtn").forEach(b=>b.onclick=()=>{
  if(b.dataset.c===CTAB)return; CTAB=GRPUI.tab=b.dataset.c; saveGrp(); vContent();});
 $("#grpPin").onclick=()=>{GRPUI.mode=pin?"float":"pin";saveGrp();vContent()};
 $("#grpHide").onclick=()=>{GRPUI.mode="hide";saveGrp();vContent()};
 if($("#grpShow"))$("#grpShow").onclick=()=>{GRPUI.mode="pin";saveGrp();vContent()};
 GRPW=$("#grpBody");
 if(!__PAGES[CTAB]) GRPW.innerHTML=sklPage(g[1],g[2]);
 const page=await ensurePage(CTAB);
 if(page&&page.render)page.render();
 else if(GRPW)GRPW.innerHTML='<div class="muted">这个子页面没加载出来：'+esc(CTAB)+'</div>';
}
/* 页面/子页面之间跳转（供其他页面调用，例如概览「查看明细」→ 存储页） */
async function goPage(key,sub){
 if(sub){CTAB=sub;GRPUI.tab=sub;saveGrp();TAB="content";saveNav("content");nav();await vContent();return}
 TAB=key;saveNav(key);nav();await render();
}
setInterval(()=>{$("#clock").textContent=new Date().toLocaleString("zh-CN",{hour12:false})},1000);

function fmtB(b){b=Number(b)||0;return b>=1048576?(b/1048576).toFixed(1)+" MB":b>=1024?(b/1024).toFixed(0)+" KB":b+" B"}
function MURL(page,anchor){
  const base=(CFG.site_base||"https://rainayom.github.io/").replace(/\/?$/,"/");
  return base+"latest/使用指南/管理面板/"+page+(anchor?"#"+anchor:"");
}
let DLT=0;   /* 下载轮询定时器（页面切走也继续跑） */
const dlBusy=s=>!!(s&&s.running);
function dlPill(kind,s){
 if(!s||(!s.running&&(s.ok===null||s.ok===undefined)))return `<span class="dot"></span><span>空闲</span>`;
 if(s.running){
  const p=Number(s.total)?` ${s.done||0}/${s.total} 篇`:"";
  return `<span class="spin"></span><span>下载中${p} · ${s.elapsed||0}s</span>`;
 }
 if(s.ok)return `<span class="dot ok"></span><span>${kind==="wx"?"上次成功 · 目录共 ":"上次成功 · 共 "}${s.count||0} 篇</span>`;
 return `<span class="dot bad"></span><span>上次失败，看日志</span>`;
}
function dlBar(wx){const t=Number(wx.total)||0,d=Number(wx.done)||0;return t?Math.min(100,Math.round(d/t*100)):0}
function dlPoll(){
 clearTimeout(DLT);
 DLT=setTimeout(async()=>{
  // 不在下载页也继续轮询：任务在跑时右上角落/图标随时能看到进度，切回来自动接上
  let yq={},wx={},wxa={};
  try{ [yq,wx,wxa]=await Promise.all([api("/api/yuque/status"),api("/api/wechat/status"),api("/api/wechat/album/status")]); }catch(e){}
  const yl=$("#yqLog"), wl=$("#wxLog"), al=$("#wxAlbLog");
  if(yl){kbLogPaint(yl,(yq.lines&&yq.lines.length)?yq.lines:"（还没有日志）");}
  if(wl){kbLogPaint(wl,(wx.lines&&wx.lines.length)?wx.lines:"（还没有日志）");}
  if(al){kbLogPaint(al,(wxa.lines&&wxa.lines.length)?wxa.lines:"（还没有日志）");}
  const py=$("#pillYq"), pw=$("#pillWx"), pa=$("#pillWxa");
  if(py)py.innerHTML=`<b>语雀</b>${dlPill("yq",yq)}`;
  if(pw)pw.innerHTML=`<b>公众号</b>${dlPill("wx",wx)}`;
  if(pa)pa.innerHTML=`<b>专辑</b>${dlPill("wxa",wxa)}`;
  // 速度/已下体积：任务在跑时显示「阶段 · 已下 X · Y/s」，结束后显示结果
 const spdTxt=s=>{
  if(!s||!s.running){return s&&s.ok===true?`完成 · 共 ${s.count||0} 篇`:s&&s.ok===false?"上次失败":"安静";}
  const ph=s.phase||(Number(s.total)?"下载中":"读取中");
  const by=Number(s.bytes)||0, bp=Number(s.bps)||0;
  return `${ph} · 已下 ${fmtB(by)}${bp?` · ${fmtB(bp)}/s`:""}`;
 };
 [["yqSpd",yq],["wxSpd",wx],["wxAlbSpd",wxa]].forEach(([id,s])=>{
  const el=$("#"+id); if(el)el.textContent=spdTxt(s);
 });
 // 清除按钮：任务在跑时禁用，结束后可点
 [["wxAlbClear",wxa],["wxClear",wx],["yqClear",yq]].forEach(([id,s])=>{
  const el=$("#"+id); if(el){el.disabled=dlBusy(s);el.title=dlBusy(s)?"任务进行中，结束后才能清除":"只清空本块日志与进度显示，已下载文件不动";}
 });
 const bar=$("#wxBar"); if(bar)bar.style.width=dlBar(wx)+"%";
  const wp=$("#wxPct"); if(wp)wp.textContent=(wx.running&&!(Number(wx.total)||0))?"同步中":dlBar(wx)+"%";
  const abar=$("#wxAlbBar"); if(abar)abar.style.width=dlBar(wxa)+"%";
  const ap=$("#wxAlbPct"); if(ap)ap.textContent=(wxa.running&&!(Number(wxa.total)||0))?"读取目录":dlBar(wxa)+"%";
  const ab=$("#wxAlbGo"); if(ab)ab.disabled=dlBusy(wxa);
  const yp=$("#yqPct"); if(yp)yp.textContent=(yq.running&&!(Number(yq.total)||0))?"同步中":dlBar(yq)+"%";
  const ybar=$("#yqBar"); if(ybar)ybar.style.width=dlBar(yq)+"%";
  const ybs=$("#yqBar"); if(ybs){const b=ybs.parentElement;if(b)b.classList.toggle("ind",!!(yq.running&&!(Number(yq.total)||0)));}
  const wbs=$("#wxBar"); if(wbs){const b=wbs.parentElement;if(b)b.classList.toggle("ind",!!(wx.running&&!(Number(wx.total)||0)));}
  const yb=$("#yqGo"), wb=$("#wxGo");
  if(yb)yb.disabled=dlBusy(yq); if(wb)wb.disabled=dlBusy(wx);
  // 标题栏带进度：切到别的页也能看见任务在跑
  const job=[["wx","公众号",wx],["wxa","专辑",wxa],["yq","语雀",yq]].find(x=>dlBusy(x[2]));
  if(job){
   const s=job[2], pct=Number(s.total)?` ${s.done||0}/${s.total}`:"";
   document.title=`⏳ ${job[1]}下载中${pct} · 知识库管理面板`;
  }else if(/^⏳/.test(document.title)){document.title="知识库管理面板";}
  if(dlBusy(yq)||dlBusy(wx)||dlBusy(wxa)){dlPoll();return;}
  ["yqUrl","yqDest","yqSub","wxUrl","wxDest","wxSub","wxAlbUrl"].forEach(id=>{const el=$("#"+id);if(el)el.disabled=false;});
 },2500);
}
async function doRestore(name){
 toast("恢复中，请稍候…");
 const mode = confirm("是否同时恢复 mkdocs.yml / hooks / overrides 等配置？\n\n确定 = 全部恢复\n取消 = 只恢复 docs/（推荐）") ? "all" : "docs";
 try{
  const r=await api("/api/restore",{method:"POST",body:JSON.stringify({name,mode})});
  toast(`已恢复 ${r.restored.join("、")}（快照：${r.snapshot}）`);
  if(confirm("恢复完成。现在立即推送发布？")){
   toast("正在推送…");
   try{const p=await api("/api/autopush",{method:"POST",body:"{}"});
    if(p.ok)banner("ok","推送成功，约 1 分钟后线上生效");
    else banner("bad","推送失败："+String(p.msg||"").split("\n").filter(Boolean).pop());
   }catch(e){banner("bad","推送失败："+e.message)}
  }
  vBackup();
 }catch(e){toast("恢复失败："+e.message)}
}
const kbOpts=(list,val)=>list.map(k=>`<option value="${esc(k.name)}"${k.name===val?" selected":""}>${esc(k.title)}（${k.files} 篇）</option>`).join("");
function extInstalled(){
 try{ return document.documentElement.getAttribute("data-kb-link-collector")==="1"; }catch(e){ return false; }
}
/* 与扩展通信：content.js 做桥，postMessage 进出 */
function extReq(payload,waitType,ms){
 return new Promise((res,rej)=>{
  const id="kb"+Math.random().toString(36).slice(2,9);
  const on=e=>{
   if(e.source!==window)return;
   const d=e.data;
   if(!d||d.src!=="kb-ext"||d.type!==waitType||d.id!==id)return;
   window.removeEventListener("message",on); res(d);
  };
  window.addEventListener("message",on);
  setTimeout(()=>{window.removeEventListener("message",on);rej(new Error("扩展没回应：刷新这个页面，或到扩展管理页点「重新加载」"))},ms||8000);
  window.postMessage(Object.assign({src:"kb-panel",id},payload),"*");
 });
}
/* 面板把地址 + 令牌下发给扩展，之后扩展就不用账号密码了 */
window._EXTK_SENT=window._EXTK_SENT||false;
async function extSyncToken(force){
 if(!extInstalled()) return null;
 if(window._EXTK_SENT&&!force) return null;
 try{
  const info=await api("/api/ext/info");
  if(!info||!info.token) return null;
  const r=await extReq({type:"setToken",token:info.token,api:info.api,skip:window._SKIP||[]},"setToken",3000).catch(()=>null);
  if(r&&r.ok){ window._EXTK_SENT=true; return info; }
 }catch(e){}
 return null;
}
/* 收藏夹树 → 扁平清单 */
function flatMarks(tree){
 const out=[],seen=new Set();
 const walk=(nodes,path)=>{
  for(const n of nodes||[]){
   if(n&&n.url){
    const u=n.url;
    if(seen.has(u))continue;
    seen.add(u);
    out.push({url:u,title:n.title||u,path:path.filter(Boolean).join(" / ")||"其它"});
   }else if(n){
    walk(n.children,path.concat(n.title||""));
   }
  }
 };
 walk(tree,[]);
 return out;
}
/* 下载完成归档后，让扩展把浏览器里对应的书签挪进「已归档文档 / 微信|语雀」 */
async function extVersion(){
 try{ const r=await extReq({type:"ping"},"ping",2500); return (r&&r.version)||""; }catch(e){ return ""; }
}
async function moveMarks(urls){
 if(!extInstalled()){ toast("没检测到扩展：刷新这个页面再试（书签只能由扩展来挪）"); return null; }
 if(!urls||!urls.length) return null;
 try{
  const r=await extReq({type:"archiveMarks",urls},"archiveMarks",12000);
  if(!r||!r.ok){ toast("书签没挪成："+(r&&r.error||"扩展没给结果")); return null; }
  if(r.already) return r;
  if(r.moved) toast(`书签已移入「${r.folder||"已归档文档"}」· ${r.moved} 条${r.missing?`（${r.missing} 条本来没收藏）`:""}`);
  else if(r.missing) toast(`${r.missing} 条在这台浏览器的收藏夹里找不到（可能没收藏过，或地址带参数不一样）`);
  return r;
 }catch(e){
  toast("书签没挪成：扩展没响应，可能还是旧版本——去 edge://extensions 点「重新加载」再刷新本页");
  return null;
 }
}
/* 面板内阅读：把 markdown 渲染好的 HTML 弹出来看（归档文档不发布也能读） */
function kbReader(title,h){
 const m=$("#modal");
 m.innerHTML=`<div class="mbox read"><div class="spread"><b class="rdt">${esc(title)}</b>
  <button class="btn" id="rdX">关闭</button></div><div class="rdbody">${h||'<div class="muted">空文档</div>'}</div></div>`;
 m.classList.add("show");
 $("#rdX").onclick=()=>m.classList.remove("show");
 m.onclick=e=>{if(e.target===m)m.classList.remove("show")};
}
/* 打开一篇文档读：归档目录（不发布）也能在面板里看正文 */
async function openArchived(p){
 const base=p.replace(/\/?\.?assets\/?$/i,"");
 const cands=[...new Set((/\.md$/i.test(p)?[p]:[base+"/index.md",base+".md",p+"/index.md",p]).filter(Boolean))];
 for(const c of cands){
  try{ const r=await api("/api/doc/html?path="+encodeURIComponent(c)); kbReader(c,r.html); return true; }
  catch(e){}
 }
 try{ /* 目录里随便找一篇 md（散文件目录、只有图片的目录） */
  const rows=await api("/api/docs?q="+encodeURIComponent(base+"/"));
  const hit=rows.filter(r=>r.path.startsWith(base+"/")&&/\.md$/i.test(r.path)&&!/\/assets\//.test(r.path))[0];
  if(hit){ const r=await api("/api/doc/html?path="+encodeURIComponent(hit.path)); kbReader(hit.path,r.html); return true; }
 }catch(e){}
 toast("这个目录里没有可读的 Markdown");
 return false;
}
function openInDocs(path){
 goPage("content","docs").then(()=>{});
 let n=0;
 const t=setInterval(()=>{
  const el=[...document.querySelectorAll("#view #list div[data-p]")].find(d=>d.dataset.p===path);
  if(el){clearInterval(t);el.click();return}
  if(++n>40)clearInterval(t);
 },150);
}

/* ---------------- 启动：拉页面清单 → 画当前页 → 有下载任务就跳回任务页 ---------------- */
(async()=>{
 await loadPagesMeta();
 await render();
 try{
  const [wx,wa]=await Promise.all([api("/api/wechat/status"),api("/api/wechat/album/status")]);
  if(dlBusy(wx)||dlBusy(wa)){
   if(TAB==="content"&&CTAB==="wx"){ const p=await ensurePage("wx"); if(p&&p.render)p.render("wx"); }
   else{ CTAB="wx"; GRPUI.tab="wx"; saveGrp(); TAB="content"; saveNav("content"); nav(); await vContent(); }
   toast("检测到后台正在下载，已恢复到任务页");
  }
 }catch(e){}
})();

/* ---------------- 版本与更新（Linux / Windows 分开提示） ---------------- */
let UPD={data:null,at:0,poll:null,loading:false};
function updDiff(cur,latest){return (cur||"?")+" → "+(latest||"?")}
async function loadVersions(force){
 try{
  let xa=""; try{ xa=await extVersion(); }catch(e){}
  const q="/api/versions"+(force?"?force=1&ext=":"?ext=")+encodeURIComponent(xa);
  UPD.data=await api(q); UPD.at=Date.now(); paintUpd();
 }catch(e){ console.warn("版本检查失败",e); }
}
function paintUpd(){
 const d=UPD.data, btn=$("#avBtn"), it=$("#uUpd"), tx=$("#uUpdTxt");
 if(!d||!btn||!it)return;
 const L=d.linux||{}, W=d.windows||{}, X=d.ext||{};
 const any=!!d.any;
 btn.classList.toggle("hasupd",any);
 it.style.display="";
 let line="检查更新";
 if(L.has) line=`检查更新 · 面板 ${cmpVer(L.latest,L.cur)>0?updDiff(L.cur,L.latest):"落后 "+L.behind+" 个提交"}`;
 else if(W.has) line=`检查更新 · Windows ${updDiff(W.cur,W.latest)}`;
 else if(X.has) line=`检查更新 · 扩展 ${updDiff(X.actual,X.expect)}`;
 else line="检查更新 · 已是最新";
 tx.textContent=line;
 it.title=(L.has?`面板 v${L.cur}：远端还有 ${L.behind} 个提交${cmpVer(L.latest,L.cur)>0?`（→ v${L.latest}）`:""}\n`:"")+
          (W.has?`Windows ${W.cur} → ${W.latest}\n`:"")+
          (X.has?`扩展 ${X.actual} → ${X.expect}\n`:"")+ (any?"":"当前都是最新");
}
function updBtn(id,txt,cls){return `<button class="btn ${cls||""}" id="${id}" style="padding:5px 12px">${txt}</button>`}
function renderUpdateModal(){
 const m=$("#modal");
 if(UPD.loading){                                  /* 数据还没回来：先给骨架，避免点了没反应 */
  m.innerHTML=`<div class="mbox" style="width:min(760px,96vw)">
   <div class="spread"><h3 style="margin:0">版本与更新</h3><button class="btn" id="mX">✕</button></div>
   <div class="muted" style="margin:8px 0 14px;font-size:12.5px">正在检查更新…（要问 GitHub，通常 2~5 秒）</div>
   <div class="upcard"><div class="up-skel"></div><div class="up-skel" style="width:62%"></div></div>
   <div class="upcard"><div class="up-skel"></div><div class="up-skel" style="width:48%"></div></div>
  </div>`;
  m.classList.add("show");
  $("#mX").onclick=()=>m.classList.remove("show");
  m.onclick=e=>{if(e.target===m)m.classList.remove("show")};
  return;
 }
 const d=UPD.data||{}, L=d.linux||{}, W=d.windows||{}, X=d.ext||{};
 const notesL=(L.notes||[]).map(n=>`<li>${esc(n)}</li>`).join("")||'<li class="muted">没有新的提交</li>';
 const notesW=(W.notes||[]).map(n=>`<li>${esc(n)}</li>`).join("")||'<li class="muted">没有新的说明</li>';
 const winUrl=W.url||"";
 m.innerHTML=`<div class="mbox" style="width:min(760px,96vw)">
  <div class="spread"><h3 style="margin:0">版本与更新</h3>
   <button class="btn" id="mX">✕</button></div>
  <div class="muted" style="margin:6px 0 12px;font-size:12px">
   检查时间 ${esc(d.checkedAt||"—")} · 版本源 GitHub main / windows/updates/latest.json
   ${d.error?` · <span style="color:#d97706">${esc(d.error)}</span>`:""}</div>

  <div class="upcard">
   <div class="spread"><h4>🖥 本站（Linux 面板 / 站点）</h4>
    <span class="verpill">${L.has?(cmpVer(L.latest,L.cur)>0?updDiff(L.cur,L.latest):"v"+L.cur+" · 落后 "+L.behind+" 个提交"):"v"+(L.cur||"?")+" 已最新"}</span></div>
   <div class="muted" style="font-size:12px">
    ${L.has?`远端 main 还有 <b>${L.behind||0}</b> 个提交未合入；升级会先备份代码，再快进合并、重启面板/站点服务并重建站点，约 40 秒。`
            :"与远端 main 一致，无需升级。"}</div>
   <ul>${notesL}</ul>
   ${L.has?updBtn("upLinux","⬆ 一键升级（Linux）","primary"):""}
  </div>

  <div class="upcard">
   <div class="spread"><h4>🪟 Windows（客户端 / 浏览器扩展）</h4>
    <span class="verpill">${W.has?updDiff(W.cur,W.latest):"v"+(W.cur||"?")+" 已最新"}</span></div>
   <div class="muted" style="font-size:12px">${esc(W.hint||"只替换 app\\ 与 manual\\，docs\\ data\\ backups\\ 不动；失败自动回滚。")}</div>
   <ul>${notesW}</ul>
   <div style="display:flex;gap:8px;flex-wrap:wrap">
    ${W.has&&winUrl?`<button class="btn primary" id="upWin" style="padding:5px 12px">⬇ 下载 ${esc(W.file||"新包")}</button>`:""}
    <button class="btn primary" id="upWinBoot" style="padding:5px 12px">复制一键安装/更新命令</button>
    <button class="btn" id="upWinCmd" style="padding:5px 12px">复制 一键更新.ps1</button>
   </div>
   <div class="muted" style="font-size:12px;margin-top:8px">
    一键命令在 Windows 上会自动：查 GitHub 连通性（不通就拉起 302 加速）→ 看进程和安装目录 → 没装就装、装了直接升级 → 输出地址/账号/密码并写 <code>data\bootstrap-*.json</code>。
    <a href="https://github.com/rainayom/RainAYOM.github.io/blob/main/windows/kb-bootstrap.ps1" target="_blank" rel="noopener">看脚本</a></div>
   <div class="muted" style="font-size:12px;margin-top:8px">
    浏览器扩展：当前 <b>v${esc(X.actual||"未检测到")}</b> · 期望 <b>v${esc(X.expect||"?")}</b>
    ${!X.actual?"（本浏览器没检测到扩展；不影响本站升级）":(X.has?"（到 <code>edge://extensions</code> 点「重新加载」；商店版等商店推送）":"（已对齐）")}</div>
  </div>

  <div class="spread" style="margin:2px 0 6px"><b style="font-size:12.5px">升级日志</b>
   <button class="btn" id="upRefresh" style="padding:3px 9px;font-size:12px">重新检查</button></div>
  <pre class="uplog" id="upLog">点「一键升级」后这里显示进度</pre>
 </div>`;
 m.classList.add("show");
 $("#mX").onclick=()=>{stopPoll();m.classList.remove("show")};
 m.onclick=e=>{if(e.target===m){stopPoll();m.classList.remove("show")}};
 $("#upRefresh").onclick=async()=>{UPD.loading=true;renderUpdateModal();try{await loadVersions(true)}finally{UPD.loading=false}renderUpdateModal();};
 if(L.has&&$("#upLinux")) $("#upLinux").onclick=()=>startLinuxUpgrade();
 if($("#upWin")) $("#upWin").onclick=()=>window.open(winUrl,"_blank");
 const BOOT_URL="https://raw.githubusercontent.com/rainayom/RainAYOM.github.io/main/windows/kb-bootstrap.ps1";
 const BOOT_CMD=`powershell -NoProfile -ExecutionPolicy Bypass -Command "iwr -UseBasicParsing '${BOOT_URL}' -OutFile $env:TEMP\\kb-bootstrap.ps1; & $env:TEMP\\kb-bootstrap.ps1"`;
 if($("#upWinBoot")) $("#upWinBoot").onclick=()=>copyText(BOOT_CMD, "已复制：粘到 Windows 的 PowerShell 或 CMD 里回车就行（自动装或升）");
 $("#upWinCmd").onclick=()=>copyText(".\\一键更新.ps1", "已复制：在 Windows 安装目录（含 app\\kbpanel.py）的 PowerShell 里运行");
 showLog();
}
function copyText(t,msg){try{navigator.clipboard.writeText(t);toast(msg||"已复制")}catch(e){toast(t)}}
function showLog(lines){
 const el=$("#upLog"); if(!el)return;
 if(lines&&lines.length) el.innerHTML=kbLogHTML(lines);
}
let UPD_ARMD=false;
async function startLinuxUpgrade(){
 const d=UPD.data||{}, L=d.linux||{};
 const b=$("#upLinux");
 if(!UPD_ARMD){
  UPD_ARMD=true;
  if(b){b.textContent="⚠ 再点一次开始（会重启面板，约 40 秒）"}
  showLog(["将先备份代码，再合入远端提交、重启面板/站点并重建站点。","确认无误再点一次上面的按钮。"]);
  return;
 }
 UPD_ARMD=false;
 if(b){b.disabled=true;b.textContent="升级中…"}
 showLog(["提交升级任务…"]);
 try{
  const r=await api("/api/upgrade",{method:"POST",body:JSON.stringify({target:"linux"})});
  if(!r||!r.ok) throw new Error((r&&r.error)||"启动失败");
  showLog(["已启动：git 快进 origin/main → 重启服务 → 重建站点"]);
  pollUpgrade();
 }catch(e){
  showLog(["启动失败："+e.message]);
  if(b){b.disabled=false;b.textContent="⬆ 一键升级（Linux）"}
 }
}
function stopPoll(){ if(UPD.poll){clearTimeout(UPD.poll);UPD.poll=null;} }
function pollUpgrade(){
 stopPoll();
 UPD.poll=setTimeout(async()=>{
  let st=null;
  try{ st=await api("/api/upgrade"); }catch(e){ showLog(["面板重启中，稍等…（"+new Date().toLocaleTimeString()+"）"]); return pollUpgrade(); }
  const log=(st.log||[]).slice(-14);
  if(st.state==="running"){ showLog([...log,"升级进行中…"]); return pollUpgrade(); }
  if(st.state==="done"||st.state==="uptodate"){
   showLog([...log,"","✅ "+(st.msg||"升级完成")+"，2 秒后自动刷新…"]);
   setTimeout(()=>{location.href="/?cb="+Date.now()},2000);
   return;
  }
  if(st.state==="failed"){ showLog([...log,"","❌ "+(st.msg||"升级失败")]); const b=$("#upLinux"); if(b){b.disabled=false;b.textContent="重试升级"} return; }
  showLog([...log,"等待任务…"]); return pollUpgrade();
 },1500);
}
(function initUpd(){
 const it=$("#uUpd");
 if(it) it.onclick=async()=>{
   $("#umenu").classList.remove("show");
   if(!UPD.data||Date.now()-UPD.at>60000){
     UPD.loading=true; renderUpdateModal();      /* 先把窗口显示出来，再拉数据 */
     try{ await loadVersions(true); }finally{ UPD.loading=false; }
   }
   renderUpdateModal();
 };
 loadVersions(false);
})();
