const CFG=window.CFG||{};
const ME=CFG.me||{user:"admin",role:"admin"};
const IS_ADMIN=ME.role==="admin";
const TABS=[["overview","运行监控","📊"],["content","内容中心","📚"],["tags","标签","🏷"],["backup","备份","💾"],["share","共享","🔗"]];
/* 页签记忆：刷新后停在原来那一页 */
const NAVUI=Object.assign({tab:"overview"},JSON.parse(localStorage.getItem("kb_nav")||"{}"));
let TAB=TABS.some(t=>t[0]===NAVUI.tab)?NAVUI.tab:"overview", CUR=null;
function saveNav(t){NAVUI.tab=t||TAB;localStorage.setItem("kb_nav",JSON.stringify(NAVUI));}
function goTab(k){if(!k)return;TAB=k;saveNav(k);nav();render();}
/* ---------------- 「内容」分组：文档 / 文件 / 知识库 共用一个入口，左侧栏切换 ---------------- */
const GRP=[["docs","文档","🗂"],["files","文件","📁"],["kb","知识库","📚"],["yq","语雀下载","🐦"],["wx","微信下载","💬"],["collect","采集归档","🗃"]];
const GRPUI=Object.assign({tab:"docs",mode:"pin"},JSON.parse(localStorage.getItem("kb_grp")||"{}"));
function saveGrp(){localStorage.setItem("kb_grp",JSON.stringify(GRPUI));}
let CTAB=GRPUI.tab, GRPW=null;   // GRPW：分组内子页面写内容的容器，null 时写 #view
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
function applyUI(){
  document.body.dataset.theme=UI.theme||"light";
  $("#themeBtn").textContent=(UI.theme==="light")?"🌙":"☀️";
  $("#themeBtn").title=(UI.theme==="light")?"切到暗色":"切到明亮";
}
function saveUI(){localStorage.setItem("kb_ui",JSON.stringify(UI));applyUI();}
$("#themeBtn").onclick=()=>{UI.theme=(UI.theme==="light")?"dark":"light";saveUI();render();};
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
/* ---------------- 历史推送日志 ---------------- */
function plRows(rows,filter){
  const list=rows.filter(r=>filter==="all"||(filter==="ok"&&r.ok)||(filter==="bad"&&r.bad));
  if(!list.length)return '<div class="muted" style="padding:14px">这个时间范围内没有符合条件的记录</div>';
  return list.map(r=>`<div class="plrow">
   <div class="spread"><b>${esc(r.time)}</b>
    <span class="roTag" style="${r.ok?"border-color:rgba(31,157,85,.6);color:#37b26e":(r.bad?"border-color:rgba(214,69,69,.6);color:#ff9b9b":"")}">${r.ok?"成功":(r.bad?"失败":"跳过/无改动")}</span></div>
   <pre class="plog">${esc(r.text)}</pre></div>`).join("");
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
window._SKIP=["192.168.7.130","localhost","127.0.0.1"];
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
function nav(){$("#nav").innerHTML=TABS.map(([k,t,ic])=>`<button data-k="${k}" class="${k===TAB?"on":""}" title="${t}"><span class="nic">${ic||""}</span><span>${t}</span></button>`).join("");
 $("#nav").onclick=e=>{const b=e.target.closest("button[data-k]");const k=b&&b.dataset.k;
  if(k&&k!==TAB){goTab(k);}};}
function render(){nav();syncRefresh();GRPW=null;
 if(TAB==="content"){vContent();return}
 ({overview:vOverview,tags:vTags,import:()=>vImport(),backup:vBackup,share:vShare})[TAB]();}

/* 分组页：左侧栏（固定/悬浮/隐藏）+ 右侧子页面 */
function vContent(){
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
 ({docs:vDocs,files:vFiles,kb:vKb,yq:()=>vImport("yq"),wx:()=>vImport("wx"),collect:vCollect})[CTAB]();
}
setInterval(()=>{$("#clock").textContent=new Date().toLocaleString("zh-CN",{hour12:false})},1000);

/* ---------------- 概览（唯一带刷新/自动刷新的页面） ---------------- */
function fmtB(b){b=Number(b)||0;return b>=1048576?(b/1048576).toFixed(1)+" MB":b>=1024?(b/1024).toFixed(0)+" KB":b+" B"}
/* 服务单元 → 中文标识（面板里不再直接暴露 unit 名） */
const SVC_CN={
 "mkdocs-serve.service":"文档站点",
 "mkdocs-versions.service":"版本服务",
 "mkdocs-editor.service":"网页编辑器",
 "mkdocs-admin.service":"管理面板",
 "mkdocs-autopush.timer":"自动发布（5 分钟）",
 "mkdocs-autopush-hourly.timer":"全量发布（每小时）",
 "mkdocs-autopush.service":"自动发布任务",
 "mkdocs-autopush-hourly.service":"全量发布任务",
 "smb.service":"文件共享 SMB",
 "nginx.service":"Nginx 网关"};
/* 未登记的单元也能显示：去掉 mkdocs- 前缀与后缀，定时器补个「定时器」 */
const svcName=n=>SVC_CN[n]||(n.replace(/^mkdocs-/,"").replace(/\.(service|timer)$/,"")
 +(n.endsWith(".timer")?" 定时器":""));
/* 手册链接：面板里凡是需要解释的地方都指到线上指南对应小节 */
function MURL(page,anchor){
  const base=(CFG.site_base||"https://rainayom.github.io/").replace(/\/?$/,"/");
  return base+"latest/admin-guide/"+page+(anchor?"#"+anchor:"");
}
function drawChart(host,series,opt){
 if(!host)return;opt=opt||{};
 const acc=getComputedStyle(document.body).getPropertyValue("--acc").trim()||"#4f8cff";
 series=(series||[]).filter(s=>s&&s.pts&&s.pts.length);
 const pts=series.flatMap(s=>s.pts||[]);
 if(pts.length<2){host.innerHTML='<div class="muted" style="padding:34px 0;text-align:center">采样中：每 1 分钟 1 点，满 2 点后出曲线</div>';return}
 const W=Math.max(240,host.clientWidth||520),H=opt.h||150,P={l:46,r:14,t:14,b:20};
 const iw=Math.max(40,W-P.l-P.r),ih=H-P.t-P.b;
 const vals=pts.map(p=>p.v);let min=Math.min(...vals),max=Math.max(...vals);
 if(opt.zero)min=0;
 if(max<=min)max=min+Math.max(1,Math.abs(min)*0.1);
 if(opt.snap)max=Math.ceil(max/opt.snap)*opt.snap;   /* 服务数这类整数指标：轴顶取整，刻度不出现 7.5 */
 const ts=pts.map(p=>p.t),t0=Math.min(...ts),t1=Math.max(...ts);
 const X=t=>P.l+(t-t0)/((t1-t0)||1)*iw,Y=v=>P.t+ih-(v-min)/(max-min)*ih;
 const hhmm=t=>new Date(t*1000).toLocaleTimeString("zh-CN",{hour:"2-digit",minute:"2-digit",hour12:false});
 const spanH=(t1-t0)/3600;
 const tickTxt=t=>spanH>6
   ?`${String(new Date(t*1000).getMonth()+1).padStart(2,"0")}-${String(new Date(t*1000).getDate()).padStart(2,"0")} ${hhmm(t)}`
   :hhmm(t);
 const fullTime=t=>new Date(t*1000).toLocaleString("zh-CN",{month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",second:"2-digit",hour12:false});
 let s=`<svg viewBox="0 0 ${W} ${H}" width="100%" height="${H}">`;
 for(let i=0;i<=3;i++){const y=P.t+ih*i/3,v=max-(max-min)*i/3;
  s+=`<line x1="${P.l}" y1="${y.toFixed(1)}" x2="${W-P.r}" y2="${y.toFixed(1)}" stroke="currentColor" stroke-opacity=".10"/>`;
  s+=`<text x="${P.l-8}" y="${(y+3.5).toFixed(1)}" text-anchor="end" font-size="10" fill="currentColor" fill-opacity=".5">${opt.fmt?opt.fmt(v):v.toFixed(0)}</text>`}
 [[t0,0,"start"],[(t0+t1)/2,.5,"middle"],[t1,1,"end"]].forEach(([t,f,an])=>{
  s+=`<text x="${(P.l+f*iw).toFixed(1)}" y="${H-4}" text-anchor="${an}" font-size="10" fill="currentColor" fill-opacity=".5">${tickTxt(t)}</text>`});
 series.forEach(se=>{
  const col=se.color||acc;
  const d=se.pts.map((p,i)=>(i?"L":"M")+X(p.t).toFixed(1)+" "+Y(p.v).toFixed(1)).join(" ");
  s+=`<path d="${d} L${X(se.pts[se.pts.length-1].t).toFixed(1)} ${P.t+ih} L${X(se.pts[0].t).toFixed(1)} ${P.t+ih} Z" fill="${col}" fill-opacity=".10"/>`;
  s+=`<path d="${d}" fill="none" stroke="${col}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>`;
  const last=se.pts[se.pts.length-1];
  s+=`<circle cx="${X(last.t).toFixed(1)}" cy="${Y(last.v).toFixed(1)}" r="3" fill="${col}"/>`});
 s+=`<g class="hxg" style="display:none"><line class="hxl" y1="${P.t}" y2="${P.t+ih}" stroke="currentColor" stroke-opacity=".35" stroke-dasharray="3 3"/>`;
 series.forEach(se=>{s+=`<circle class="hxc" r="3.4" fill="${se.color||acc}" stroke="#fff" stroke-width="1" stroke-opacity=".8"/>`});
 s+=`</g><rect class="hxr" x="${P.l}" y="${P.t}" width="${iw}" height="${ih}" fill="transparent" style="cursor:crosshair"/>`;
 s+="</svg>";
 if(series.length>1){
  s+='<div class="legend">'+series.map(se=>`<span><i style="background:${se.color||acc}"></i>${esc(se.name||"")}</span>`).join("")+"</div>";
 }
 host.innerHTML=s;
 host._series=series;host._opt=opt;   /* 放大/缩小时按这份数据重画 */
 if(host._h0==null)host._h0=opt.h||150;
 /* 悬停读数：竖线 + 每条曲线最近点 + 浮层（时间与具体数值） */
 const svg=host.querySelector("svg"),g=host.querySelector(".hxg"),rect=host.querySelector(".hxr");
 if(!svg||!g||!rect)return;
 const tip=document.createElement("div");tip.className="ctip";host.appendChild(tip);
 const fmtOf=se=>se.fmt||opt.fmt||(v=>String(Math.round(v*100)/100));
 const svgNS="http://www.w3.org/2000/svg";
 const line=g.querySelector(".hxl"),dots=[...g.querySelectorAll(".hxc")];
 const scaleX=()=>{const r=svg.getBoundingClientRect();return r.width?W/r.width:1};
 const move=e=>{
  const box=svg.getBoundingClientRect(),k=box.width?W/box.width:1;
  let px=(e.clientX-box.left)*k;
  if(px<P.l||px>P.l+iw){g.style.display="none";tip.style.display="none";return}
  const t=t0+(px-P.l)/iw*((t1-t0)||1);
  let rows=[],anchorT=t,anchorX=px;
  series.forEach((se,i)=>{
   let best=null,bd=Infinity;
   for(const p of se.pts){const d=Math.abs(p.t-t);if(d<bd){bd=d;best=p}}
   if(!best)return;
   if(i===0){anchorT=best.t;anchorX=X(best.t)}
   const dot=dots[i];
   if(dot){dot.setAttribute("cx",X(best.t).toFixed(1));dot.setAttribute("cy",Y(best.v).toFixed(1))}
   rows.push(`<div><i style="background:${se.color||acc}"></i>${esc(se.name||"")} <b style="display:inline;color:var(--fg);font-size:11.5px">${fmtOf(se)(best.v)}</b></div>`);
  });
  line.setAttribute("x1",anchorX.toFixed(1));line.setAttribute("x2",anchorX.toFixed(1));
  g.style.display="";
  tip.innerHTML=`<b>${fullTime(anchorT)}</b>${rows.join("")}`;
  tip.style.display="block";
  const hostW=host.clientWidth||W;
  const left=(anchorX/k)+12;
  tip.style.left=Math.min(left,hostW-tip.offsetWidth-4)+"px";
  tip.style.top="6px";
 };
 rect.addEventListener("mousemove",move);
 rect.addEventListener("mouseleave",()=>{g.style.display="none";tip.style.display="none"});
}
let RZ=null;
/* 折叠 / 放大：统一事件代理，重渲染后依然有效 */
function redrawCharts(root,big){
  (root||document).querySelectorAll(".chart").forEach(h=>{
    if(!h._series)return;
    const opt={...(h._opt||{})};
    opt.h=big?Math.max(280,Math.min(560,Math.round(window.innerHeight*0.55))):(h._h0||150);
    drawChart(h,h._series,opt);
  });
}
function closeZoom(){
  document.querySelectorAll(".card.zoomed").forEach(c=>{
    c.classList.remove("zoomed");
    const b=c.querySelector(".zoomBtn");if(b)b.textContent="⛶";
    redrawCharts(c,false);
  });
  const bg=$("#zoombg");if(bg)bg.classList.remove("show");
}
document.addEventListener("click",e=>{
  const fb=e.target.closest(".foldb");
  if(fb){
    const sec=fb.closest(".sect"),k=sec.dataset.k,col=sec.classList.toggle("collapsed");
    UI.folds=UI.folds||{};UI.folds[k]=col?1:0;saveUI();
    fb.textContent=col?"展开":"收起";
    if(!col)requestAnimationFrame(()=>redrawCharts(sec));
    return;
  }
  const zb=e.target.closest(".zoomBtn");
  if(zb){
    const card=zb.closest(".card"),was=card.classList.contains("zoomed");
    closeZoom();
    if(!was){
      card.classList.add("zoomed");
      const bg=$("#zoombg");if(bg)bg.classList.add("show");
      zb.textContent="✕";
      requestAnimationFrame(()=>redrawCharts(card,true));
    }
    return;
  }
  if(e.target.id==="zoombg")closeZoom();
});
document.addEventListener("keydown",e=>{if(e.key==="Escape")closeZoom()});
window.addEventListener("resize",()=>{clearTimeout(RZ);RZ=setTimeout(()=>{
 if(TAB==="overview"&&window._ovData){const o=window._ovData;
  drawChart($("#cSvc"),o.svc,{zero:true,h:150,fmt:v=>v.toFixed(0)});
  drawChart($("#cRes"),o.res,{zero:true,h:150,fmt:v=>v.toFixed(0)});
  drawChart($("#cDoc"),o.doc,{zero:true,h:150,fmt:v=>v.toFixed(0)});
  if($("#cCus")&&o.cus&&o.cus.length)drawChart($("#cCus"),o.cus,{zero:true,h:150,fmt:v=>v.toFixed(0)})}},200)});

async function vOverview(){
 if(!window.SILENT)V().innerHTML='<div class="muted">加载中…</div>';
 let d,h,ex;
 try{[d,h]=await Promise.all([api("/api/status"),api(histUrl()).catch(()=>null)]);ex=await api("/api/ext/info").catch(()=>null)}
 catch(e){V().innerHTML=`<div class="card">加载失败：${esc(e.message)}</div>`;return}
 if(TAB!=="overview")return;
 const P=(h&&h.points)||[];
 const GAP=(h&&h.gap)||60;
 const H0=d.host||{};
 const push=d.git.ahead==="0"&&d.git.changed===0;
 const okCnt=d.services.filter(s=>s.ok).length;
 const cpu=H0.cpu==null?"-":H0.cpu.toFixed(0)+"%";
 const memp=(H0.mem_pct||0).toFixed(0);
 const chips=d.services.map(s=>`<span class="chip" title="${esc(s.name)}"><span class="dot ${s.ok?"ok":"bad"}"></span>${esc(svcName(s.name))}<span class="muted" style="margin-left:5px">${esc(s.name)}</span><span style="margin-left:5px">${esc(s.active)}</span></span>`).join("");
 const bar=v=>`<i style="width:${Math.max(0,Math.min(100,v))}%"></i>`;
 const linkHtml=(CFG.links||[]).map(l=>`<a class="btn" href="${esc(l.url)}" target="_blank" rel="noopener">${linkIcon(l.url,l.label)}${esc(l.label)}</a>`).join("");
 const folded=k=>!!(UI.folds&&UI.folds[k]);
 const foldS=(k,title,body,extra="")=>`<section class="sect ${folded(k)?"collapsed":""}" data-k="${k}">
   <div class="secthead"><b>${title}</b>${extra}<span class="line"></span>
    <button class="btn mini foldb" data-k="${k}">${folded(k)?"展开":"收起"}</button></div>
   <div class="sectbody">${body}</div></section>`;
 const zoomBtn=`<button class="btn zoomBtn" title="放大查看（Esc 退出）">⛶</button>`;
 V().innerHTML=`
 <div class="row" style="margin-bottom:10px">
  ${linkHtml}
  <span style="flex:1"></span>
  <span class="muted">时间范围：${esc(rangeLabel())} · ${P.length} 个采样点</span>
 </div>
 ${foldS("kpi","关键指标",`<div class="grid">
  <div class="card"><h3>文档总数</h3><div class="kpi">${d.docs.files}</div><div class="muted">约 ${(d.docs.words/10000).toFixed(1)} 万字 · 最近更新 ${esc(d.docs.newest)}</div></div>
  <div class="card"><h3>推送状态</h3><div class="kpi" style="color:${push?"var(--ok)":"var(--warn)"}">${push?"已同步":"待推送"}</div>
    <div class="muted">本地改动 ${d.git.changed} 个 · 领先 ${esc(d.git.ahead)} / 落后 ${esc(d.git.behind)}</div></div>
  <div class="card"><h3>自动发布</h3><div class="kpi">${esc(d.autopush.last_run||"-")}</div>
    <div class="muted">下次 ${esc(d.autopush.timer_next)}</div></div>
  <div class="card"><h3>当前版本</h3><div class="kpi">${esc(d.git.tag||"-")}</div>
    <div class="muted">mike：${esc((d.mike||[]).join(" · ")||"-")}</div></div>
 </div>`)}
 ${foldS("host","服务器状态",`<div class="card">
  <div class="spread"><h3 style="margin:0">${esc(H0.ip||"-")}${H0.host?" · "+esc(H0.host):""}</h3>
   <span class="muted">已运行 ${esc(H0.uptime||"-")} · 负载 ${esc(H0.load1??"-")} / ${esc(H0.load5??"-")} / ${esc(H0.load15??"-")}</span></div>
  <div class="metrics">
   <div class="m"><b>CPU 使用率</b><span>${cpu}</span><i class="bar">${bar(H0.cpu||0)}</i></div>
   <div class="m"><b>内存</b><span>${memp}%</span><em>${fmtB(H0.mem_used||0)} / ${fmtB(H0.mem_total||0)}</em><i class="bar">${bar(H0.mem_pct||0)}</i></div>
   <div class="m"><b>磁盘 ${esc(d.disk.mount||"")}</b><span>${esc(d.disk.pct||"-")}</span><em>剩 ${esc(d.disk.avail||"-")}</em><i class="bar">${bar(parseFloat(d.disk.pct)||0)}</i></div>
   <div class="m"><b>服务</b><span>${okCnt}/${d.services.length}</span><em>在线单元</em><i class="bar">${bar(okCnt/d.services.length*100)}</i></div>
  </div>
 </div>`)}
 ${foldS("ext","扩展连接",`<div class="card">
  <div class="spread"><h3 style="margin:0">浏览器扩展连这里</h3>
   <span class="muted">扩展只需要「地址 + 令牌」，不用账号密码</span></div>
  <div class="cdl"><span class="os">面板地址</span><code id="extApi">${esc(location.origin)}</code>
   <button class="btn mini" id="extCpApi">复制</button></div>
  <div class="cdl"><span class="os">扩展令牌</span><code id="extTk">••••••••••••••••</code>
   <button class="btn mini" id="extEye">👁 显示</button>
   <button class="btn mini" id="extCp">复制</button>
   <button class="btn mini" id="extNew" title="旧令牌立即作废">重新生成</button></div>
  <div class="muted" style="margin-top:6px">扩展 ⚙ 设置里粘这两项就能用，不再弹浏览器登录框。令牌等同管理员权限，只在你自己机器上用；换机器或泄露了再点「重新生成」。</div>
 </div>`)}
 ${foldS("charts","趋势图",`<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(320px,1fr))">
  <div class="card">${zoomBtn}
   <div class="spread" style="padding-right:34px"><h3 style="margin:0">服务可用趋势</h3>
    <span class="muted">${okCnt}/${d.services.length} 在线</span></div>
   <div class="chart" id="cSvc"></div>
   <div class="chips">${chips}</div>
   ${d.failed_units.length?`<div class="muted" style="margin-top:8px;color:#d14343">失败单元：${esc(d.failed_units.join(", "))}</div>`:""}
  </div>
  <div class="card">${zoomBtn}
   <div class="spread" style="padding-right:34px"><h3 style="margin:0">资源占用趋势</h3>
    <span class="muted">${esc(H0.ip||"-")} · CPU ${cpu} · 内存 ${memp}%</span></div>
   <div class="chart" id="cRes"></div>
  </div>
  <div class="card">${zoomBtn}
   <div class="spread" style="padding-right:34px"><h3 style="margin:0">文档占用趋势</h3>
    <span class="muted">${d.docs.files} 篇 · 图 ${d.docs.images||0} 张 · 共 ${fmtB(d.docs.bytes||0)}</span></div>
   <div class="chart" id="cDoc"></div>
   <div class="muted" style="margin-top:6px">整体 ${fmtB(d.docs.bytes||0)} = 正文 ${fmtB(d.docs.md_bytes||0)} + 引用图片 ${fmtB(d.docs.img_bytes||0)}；${GAP} 秒一点，滚动保留 7 天</div>
  </div>
  ${(CFG.custom&&CFG.custom.length)?`<div class="card">${zoomBtn}
   <div class="spread" style="padding-right:34px"><h3 style="margin:0">自定义指标</h3>
    <span class="muted">${CFG.custom.length} 条 · 在设置里改</span></div>
   <div class="chart" id="cCus"></div>
   <div class="muted" style="margin-top:6px">数据源与单位换算在「⚙ 设置 → 自定义指标」里配</div>
  </div>`:""}
 </div>`)}
 ${foldS("log","推送与日志",`<div class="card">${zoomBtn}
  <div class="spread" style="padding-right:34px"><h3 style="margin:0">最近提交与自动发布日志</h3>
   <span class="row" style="gap:8px"><span class="muted">HEAD ${esc(d.git.head)}</span>
    <button class="btn mini" id="btnPLog">历史推送日志</button></span></div>
  ${d.git.changed_files.length?`<div class="muted" style="margin-top:6px">改动：${esc(d.git.changed_files.slice(0,8).join("、"))}${d.git.changed>8?" …":""}</div>`:""}
  <pre class="log" style="margin-top:8px">${esc((d.autopush.log||[]).join("\n"))}</pre>
  <div class="row" style="margin-top:10px"><button class="btn pri" id="btnPush">立即推送发布</button>
   <span class="spin" id="pushSpin" style="display:none"></span>
   <span class="hint inline" id="pushTip">全量提交（含 server/）并构建发布，约 30 秒</span></div>
 </div>`)}`;
 const svcS=[{name:"在线服务",pts:P.map(p=>({t:p.t,v:p.s})),fmt:v=>v.toFixed(0)+" 个"}];
 const cpuPts=P.filter(p=>p.c!=null).map(p=>({t:p.t,v:p.c}));
 const memPts=P.filter(p=>p.m!=null).map(p=>({t:p.t,v:p.m}));
 const diskPts=P.filter(p=>p.u!=null).map(p=>({t:p.t,v:p.u}));
 const resS=[{name:"CPU %",color:"#4f8cff",pts:cpuPts,fmt:v=>v.toFixed(1)+" %"},
             {name:"内存 %",color:"#f0a33a",pts:memPts,fmt:v=>v.toFixed(1)+" %"},
             {name:"磁盘 %",color:"#9b6cf0",pts:diskPts,fmt:v=>v.toFixed(1)+" %"}].filter(s=>s.pts.length);
 const mb=v=>(v||0)/1048576;
 const docS=[
   {name:"整体占用",color:"#4f8cff",pts:P.filter(p=>p.b!=null).map(p=>({t:p.t,v:mb(p.b)})),fmt:v=>v.toFixed(2)+" MB"},
   {name:"引用图片",color:"#f0a33a",pts:P.filter(p=>p.i!=null).map(p=>({t:p.t,v:mb(p.i)})),fmt:v=>v.toFixed(2)+" MB"},
   {name:"正文文档",color:"#37b26e",pts:P.filter(p=>p.x!=null).map(p=>({t:p.t,v:mb(p.x)})),fmt:v=>v.toFixed(2)+" MB"}
 ].filter(s=>s.pts.length);
 const CUS_COLORS=["#4f8cff","#f0a33a","#37b26e","#9b6cf0"];
 const cusS=(CFG.custom||[]).map((c,i)=>{
   const pts=P.filter(p=>p[c.key]!=null).map(p=>({t:p.t,v:p[c.key]/(c.div||1)}));
   return {name:c.label+(c.unit?" ("+c.unit+")":""),color:CUS_COLORS[i%4],pts,
           fmt:v=>v.toFixed(c.dec||0)+(c.unit?" "+c.unit:"")};
 }).filter(s=>s.pts.length);
 drawChart($("#cSvc"),svcS,{zero:true,h:150,snap:4,fmt:v=>v.toFixed(0)});
 drawChart($("#cRes"),resS,{zero:true,h:150,fmt:v=>v.toFixed(0)});
 drawChart($("#cDoc"),docS,{zero:true,h:150,fmt:v=>v.toFixed(0)});
 if($("#cCus")&&cusS.length)drawChart($("#cCus"),cusS,{zero:true,h:150,fmt:v=>v.toFixed(0)});
 window._ovData={svc:svcS,res:resS,doc:docS,cus:cusS};
 const plb=$("#btnPLog");if(plb)plb.onclick=openPushLog;
 /* 扩展连接：令牌默认打码，点 👁 才显示 */
 window._EXTK=(ex&&ex.token)||"";
 const tkEl=$("#extTk"), eyeBtn=$("#extEye");
 const showTk=on=>{if(!tkEl)return; tkEl.textContent=on?(window._EXTK||"（还没生成，点「重新生成」）"):"••••••••••••••••"; if(eyeBtn)eyeBtn.textContent=on?"🙈 隐藏":"👁 显示"};
 if(eyeBtn) eyeBtn.onclick=()=>{const on=tkEl.dataset.on!=="1"; tkEl.dataset.on=on?"1":"0"; showTk(on)};
 const cpT=async(txt,msgOk)=>{try{await navigator.clipboard.writeText(txt);banner("ok",msgOk)}catch(e){toast("复制失败，请手动选中")}};
 const cpA=$("#extCpApi"); if(cpA) cpA.onclick=()=>cpT(location.origin,"面板地址已复制");
 const cpK=$("#extCp"); if(cpK) cpK.onclick=()=>cpT(window._EXTK||"","扩展令牌已复制，粘到扩展 ⚙ 里即可");
 const nw=$("#extNew"); if(nw) nw.onclick=async()=>{
  if(!confirm("重新生成后，已装好的扩展要重新填一次令牌。继续？"))return;
  try{const r=await api("/api/ext/token",{method:"POST",body:"{}"});window._EXTK=r.token||"";if(tkEl){tkEl.dataset.on="1";showTk(true)}banner("ok","新令牌已生成，扩展里的旧令牌已失效")}
  catch(e){banner("bad","生成失败："+e.message)}
 };
 $("#btnPush").onclick=async()=>{
  const b=$("#btnPush"),sp=$("#pushSpin"),tip=$("#pushTip");
  if(b.disabled)return;
  window._pushing=true;
  b.disabled=true;b.textContent="推送中…";
  if(sp)sp.style.display="inline-block";
  if(tip)tip.textContent="正在构建并推送，完成前按钮不可用…";
  try{
   const r=await api("/api/autopush",{method:"POST",body:"{}"});
   if(r.ok)banner("ok","推送成功，gh-pages 已更新，约 1 分钟后线上生效");
   else banner("bad","推送失败："+String(r.msg||"未知错误").split("\n").filter(Boolean).pop());
  }catch(e){
   banner("bad","推送失败："+e.message);
  }finally{
   window._pushing=false;
   b.disabled=false;b.textContent="立即推送发布";
   if(sp)sp.style.display="none";
   if(tip)tip.textContent="全量提交（含 server/）并构建发布，约 30 秒";
   setTimeout(()=>{if(TAB==="overview")vOverview()},1200);
  }
 };
}

/* ---------------- 文档 ---------------- */
async function vDocs(){
 V().innerHTML=`<div class="card"><div class="row"><input type="search" id="q" placeholder="搜索路径，如 kylin 或 05-mall">
 <button class="btn" id="bn">新建</button><span class="muted" id="cnt"></span></div></div>
 <div class="split" style="margin-top:12px"><div class="card list" id="list"></div>
 <div class="card"><div class="spread"><div class="muted" id="dp">未选择文件</div>
 <div class="row"><button class="btn" id="open">线上预览</button><button class="btn" id="save">保存</button><button class="btn danger" id="del">删除</button></div></div>
 <textarea id="ed" placeholder="从左侧选择文件…" style="margin-top:8px"></textarea>
 <div class="muted" id="meta" style="margin-top:6px"></div></div></div>`;
 const load=async()=>{if(!$("#list"))return;const q=$("#q").value.trim();const rows=await api("/api/docs?q="+encodeURIComponent(q));
  $("#cnt").textContent=`${rows.length} 篇`;
  $("#list").innerHTML=rows.map(r=>`<div data-p="${esc(r.path)}" title="${esc(r.path)}">${esc(r.path)}<span class="muted"> · ${r.words}字</span></div>`).join("")||'<div class="muted">无匹配</div>';
  $("#list").querySelectorAll("div[data-p]").forEach(el=>el.onclick=()=>open(el.dataset.p));
  $("#list").querySelectorAll("div[data-p]").forEach(el=>el.classList.toggle("on",el.dataset.p===CUR));};
 window._reloadDocs=load;
 const open=async p=>{CUR=p;const d=await api("/api/doc?path="+encodeURIComponent(p));
  $("#dp").textContent=p;$("#ed").value=d.content;$("#ed").disabled=false;window._saved=d.content;
  $("#meta").textContent=`${d.words} 字 · 标签：${(d.tags||[]).join(" / ")||"无"}`;
  $("#list").querySelectorAll("div").forEach(x=>x.classList.toggle("on",x.dataset.p===p));};
 $("#q").oninput=()=>{clearTimeout(window._t);window._t=setTimeout(load,220)};
 $("#bn").onclick=async()=>{const p=prompt("新文件路径（相对 docs，需 .md）","新目录/新文档.md");if(!p)return;
  try{await api("/api/doc/new",{method:"POST",body:JSON.stringify({path:p})});toast("已创建");await load();open(p)}catch(e){toast(e.message)}};
 $("#save").onclick=async()=>{if(!CUR)return;try{const r=await api("/api/doc",{method:"POST",
  body:JSON.stringify({path:CUR,content:$("#ed").value})});toast(`已保存（${r.words} 字）`);window._saved=$("#ed").value;load()}catch(e){toast(e.message)}};
 $("#del").onclick=async()=>{if(!CUR)return;
  if(!confirm2("删除文档？\n\n"+CUR, "再次确认：文件将移入回收站 backup/admin/_deleted/。"))return;
  try{await api("/api/doc/delete",{method:"POST",body:JSON.stringify({path:CUR})});toast("已移入回收站");CUR=null;$("#ed").value="";window._saved="";$("#dp").textContent="未选择文件";load()}catch(e){toast(e.message)}};
 $("#open").onclick=()=>{if(!CUR)return toast("先选一个文件");window.open(siteUrl(CUR),"_blank")};
 load();
}

/* ---------------- 标签 ---------------- */
async function vTags(){
 if(!window.SILENT)V().innerHTML='<div class="muted">加载中…</div>';
 const rows=await api("/api/tags");
 const docs=await api("/api/tag-docs");
 if(TAB!=="tags")return;
 localStorage.setItem("kb_tags",JSON.stringify(rows));
 V().innerHTML=`<div class="card"><div class="spread"><h3>标签统计（${rows.length} 个 · ${docs.length} 篇）</h3>
  <span class="hint inline">点标签名可全局重命名；下面按篇改单篇标签</span></div>
  <table><thead><tr><th style="width:34%">标签</th><th style="width:10%">篇数</th><th>文件</th></tr></thead><tbody>
  ${rows.map(r=>`<tr><td><a href="#" data-tag="${esc(r.tag)}" style="color:#a9c4ff">${esc(r.tag)}</a></td>
   <td>${r.count}</td><td class="muted">${esc(r.files.slice(0,4).join("、"))}${r.count>4?" …":""}</td></tr>`).join("")||'<tr><td colspan="3" class="muted">还没有标签</td></tr>'}
  </tbody></table></div>
 <div class="card" style="margin-top:12px"><div class="spread"><h3>文档标签（${docs.length} 篇）</h3>
  <div class="row"><input type="search" id="tdQ" placeholder="按路径或标签过滤" style="width:230px">
  <button class="btn" id="tdRef">刷新</button></div></div>
  <table id="tdTab"><thead><tr><th style="width:46%">文档</th><th>标签</th><th style="width:86px"></th></tr></thead><tbody>
  ${docs.map(d=>`<tr data-k="${esc(d.rel+" "+d.tags.join(" "))}"><td>${esc(d.rel)}</td>
   <td>${d.tags.map(t=>`<span class="tag">${esc(t)}</span>`).join("")||'<span class="muted">无</span>'}</td>
   <td><button class="btn mini" data-ed="${esc(d.rel)}">改标签</button></td></tr>`).join("")}
  </tbody></table>
  <div class="muted" style="margin-top:8px">标签写在每篇 md 的 front-matter，保存只动 <code>tags</code> 这一段；改完点「立即推送发布」站点才更新。</div></div>`;

 $("#view").querySelectorAll("a[data-tag]").forEach(a=>a.onclick=async e=>{e.preventDefault();
  const old=a.dataset.tag;const nv=prompt(`把标签「${old}」重命名为：`,old);if(!nv||nv===old)return;
  try{const r=await api("/api/tags/rename",{method:"POST",body:JSON.stringify({old,new:nv})});
   toast(`已更新 ${r.changed} 篇`);vTags()}catch(err){toast(err.message)}});

 $("#tdRef").onclick=vTags;
 $("#tdQ").oninput=e=>{const q=e.target.value.trim().toLowerCase();
  $("#tdTab").querySelectorAll("tbody tr").forEach(tr=>{
   tr.style.display=(!q||(tr.dataset.k||"").toLowerCase().includes(q))?"":"none";});};

 $("#view").querySelectorAll("button[data-ed]").forEach(b=>b.onclick=async()=>{
  const rel=b.dataset.ed;
  const cur=((docs.find(d=>d.rel===rel)||{}).tags||[]).join(", ");
  const v=prompt(`给「${rel}」设置标签，多个用逗号分隔（清空 = 删除标签）：`,cur);
  if(v===null)return;
  const tags=v.split(/[,，]/).map(s=>s.trim()).filter(Boolean);
  try{await api("/api/tags/set",{method:"POST",body:JSON.stringify({path:rel,tags})});
   toast(`已保存：${tags.join("、")||"（无标签）"}`);vTags()}catch(err){toast(err.message)}});
}
/* ---------------- 文档下载：语雀 + 公众号 合成一个页面 ---------------- */
let DLT=0;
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

async function vImport(only){
 let yq={},wx={},wxa={},kbs=[];
 try{ [yq,wx,wxa]=await Promise.all([api("/api/yuque/status"),api("/api/wechat/status"),api("/api/wechat/album/status")]); }catch(e){}
 try{ kbs=await api("/api/kbs"); }catch(e){}
 /* 异步返回时页面可能已经切走：不在下载页就丢弃这次渲染，避免把内容画到别的容器里 */
 if(!(TAB==="content"&&(CTAB==="wx"||CTAB==="yq")))return;
 const anyBusy=dlBusy(yq)||dlBusy(wx)||dlBusy(wxa);
 // 目标目录改成「知识库下拉 + 可选子目录」，没合适的就点 ＋ 新建
 const split2=d=>{const a=String(d||"").split("/");return {kb:a[0]||"",sub:a.slice(1).join("/")}};
 const yqS=split2(yq.dest||"语雀下载"), wxS=split2(wx.dest||"微信文章");
 const optHtml=(val)=>kbs.map(k=>`<option value="${esc(k.name)}"${k.name===val?" selected":""}>${esc(k.title)}（${k.files} 篇）</option>`).join("")
   ||`<option value="${esc(val)}">${esc(val)}（新建）</option>`;

 const yqCard=`<section class="card">
   <div class="spread"><h3>🐦 语雀</h3><span class="muted">单链接 · 整库或单篇</span></div>
   <div class="row dlrow">
    <input type="text" id="yqUrl" placeholder="https://www.yuque.com/用户名/知识库[/文档]" value="${esc(yq.url||"")}" ${anyBusy?"disabled":""}>
   </div>
   <div class="row dlrow">
    <label class="dllab">目标知识库</label>
    <select id="yqDest" style="width:180px" title="下载到哪个知识库；没有合适的就点＋新建" ${anyBusy?"disabled":""}>${optHtml(yqS.kb)}</select>
    <input type="text" id="yqSub" value="${esc(yqS.sub)}" placeholder="子目录(可选)" title="在该知识库下再开一层目录" style="width:110px" ${anyBusy?"disabled":""}>
    <button class="btn" id="yqNewKb" title="新建知识库" ${anyBusy?"disabled":""}>＋</button>
    <button class="btn pri" id="yqGo" ${dlBusy(yq)?"disabled":""}>开始下载</button>
    <button class="btn" id="yqRef">刷新</button>
    <span class="bar dlbar" title="进度"><i id="yqBar" style="width:${dlBar(yq)}%"></i></span><span class="dlpct" id="yqPct">${dlBar(yq)}%</span>
   </div>
   <pre class="log" id="yqLog">${esc((yq.lines||[]).join("\n")||"（还没有日志）")}</pre>
   <div class="dlfoot muted">整库会逐篇下载；单篇文档自动整理成 <code>文档名/index.md + assets/</code>，避免图片路径少一层。<br>
    下完去「内容中心 → 文件」可以把整篇拖到别的知识库。</div>
  </section>`;

 const wxCard=`<section class="card">
   <div class="spread"><h3>💬 微信公众号</h3><span class="muted">批量 · 一行一个，最多 20 篇</span></div>
   <div class="row dlrow">
    <textarea id="wxUrl" rows="4" placeholder="https://mp.weixin.qq.com/s/xxxxxxxx&#10;https://mp.weixin.qq.com/s/yyyyyyyy" ${anyBusy?"disabled":""}>${esc(dlBusy(wx)?(wx.url||""):"")}</textarea>
   </div>
   <div class="row dlrow">
    <label class="dllab">目标知识库</label>
    <select id="wxDest" style="width:180px" title="导入到哪个知识库；没有合适的就点＋新建" ${anyBusy?"disabled":""}>${optHtml(wxS.kb)}</select>
    <input type="text" id="wxSub" value="${esc(wxS.sub)}" placeholder="子目录(可选)" title="在该知识库下再开一层目录" style="width:110px" ${anyBusy?"disabled":""}>
    <button class="btn" id="wxNewKb" title="新建知识库" ${anyBusy?"disabled":""}>＋</button>
    <button class="btn pri" id="wxGo" ${dlBusy(wx)?"disabled":""}>开始导入</button>
    <button class="btn" id="wxRef">刷新</button>
    <span class="bar dlbar" title="进度"><i id="wxBar" style="width:${dlBar(wx)}%"></i></span><span class="dlpct" id="wxPct">${dlBar(wx)}%</span>
   </div>
   <pre class="log" id="wxLog">${esc((wx.lines||[]).join("\n")||"（还没有日志）")}</pre>
   <div class="dlfoot muted">每篇存成 <code>标题/index.md</code> + 同级 <code>assets/</code>，还原标题层级、代码块、表格与列表，并写入 <code>title/author/date/source</code>。</div>
   <div class="spread" style="margin-top:16px;border-top:1px solid var(--line);padding-top:14px">
    <h3>📚 整本专辑</h3><span class="muted">一次下载全篇 + 生成目录主页</span>
   </div>
   <div class="row dlrow">
    <input type="text" id="wxAlbUrl" placeholder="https://mp.weixin.qq.com/mp/appmsgalbum?...&album_id=..." value="${esc(wxa.url||"")}" ${anyBusy?"disabled":""}>
   </div>
   <div class="row dlrow">
    <label class="dllab">目标知识库</label>
    <span class="muted" id="wxAlbDestHint">跟随上方「目标知识库」</span>
    <button class="btn pri" id="wxAlbGo" ${dlBusy(wxa)?"disabled":""}>下载整本专辑</button>
    <button class="btn" id="wxAlbRef">刷新</button>
    <span class="bar dlbar" title="进度"><i id="wxAlbBar" style="width:${dlBar(wxa)}%"></i></span><span class="dlpct" id="wxAlbPct">${dlBar(wxa)}%</span>
   </div>
   <pre class="log" id="wxAlbLog">${esc((wxa.lines||[]).join("\n")||"（还没有日志）")}</pre>
   <div class="dlfoot muted">专辑里每篇文章单独成篇：<code>专辑名/001-标题/index.md</code>，并生成 <code>专辑名/index.md</code> 目录主页（表格链接到每一篇）。<br>
    已下载的会跳过，再点一次只补新增/失败的那些。</div>
  </section>`;

 const cleanCard=`<section class="card" id="cleanCard">
   <div class="spread"><h3>🧹 正文净化</h3><span class="muted">删头尾引流/关注/推荐阅读/广告图，去重复段落</span></div>
   <div class="row dlrow">
    <label class="dllab">目标目录</label>
    <input type="text" id="clRoot" value="微信专辑" placeholder="docs 下的目录，如 微信专辑" style="width:220px" title="要清理哪个知识库目录（docs 下的相对路径）">
    <button class="btn" id="clScan">扫描</button>
    <button class="btn pri" id="clApply">一键清理</button>
   </div>
   <div class="row dlrow">
    <label class="dllab">重复段落</label>
    <input type="text" id="clPat" value="大家好，我是民工哥" placeholder="要删的句子，多个用 | 分隔" style="flex:1;min-width:180px">
    <button class="btn" id="clScanDup">扫描重复</button>
    <button class="btn danger" id="clDelDup">全部删除</button>
   </div>
   <pre class="log" id="clLog">（还没扫描）</pre>
   <div class="dlfoot muted">「扫描」只统计不动文件；「一键清理」会先备份再写文件，删掉的头尾图片连同 assets 一起清掉。清理完点右上角「🚀 推送到 GitHub」才会更新线上。</div>
  </section>`;

 const title=only==="yq"?"语雀下载":only==="wx"?"微信文章下载":"文档下载";
 V().innerHTML=`
 <div class="card dlhead">
  <div class="dlhead-txt">
   <h2>${title}</h2>
   <p class="muted">把来源页面抓成本地 Markdown，落到 <code>docs/</code> 下的知识库子目录，图片自动下载并本地化。下载完点右上角「🚀 推送到 GitHub」发布。</p>
  </div>
  <div class="dlpills">
   <span class="dlpill" id="pillYq"><b>语雀</b>${dlPill("yq",yq)}</span>
   <span class="dlpill" id="pillWx"><b>公众号</b>${dlPill("wx",wx)}</span>
   <span class="dlpill" id="pillWxa"><b>专辑</b>${dlPill("wxa",wxa)}</span>
  </div>
 </div>
 <div class="${only?"dlone":"dlcols"}">${only==="yq"?yqCard:only==="wx"?wxCard:yqCard+wxCard}</div>
 ${only==="yq"?"":`<div style="margin-top:12px">${cleanCard}</div>`}`;

 const lock=on=>["yqUrl","yqDest","yqSub","wxUrl","wxDest","wxSub","wxAlbUrl"].forEach(id=>{const el=$("#"+id);if(el)el.disabled=on});
 // 下拉里选的知识库 + 子目录 → docs 相对路径
 const destOf=(sel,sub)=>{const kb=$("#"+sel).value||"";const s=$("#"+sub).value.trim().replace(/^\/+|\/+$/g,"");
  return s?`${kb}/${s}`:kb};
 // ＋ 新建知识库：建完直接把两边下拉刷新并选中新库
 const newKb=async sel=>{
  const n=prompt("新知识库名称（目录名，如 中间件运维）"); if(!n)return;
  const t=prompt("导航显示标题（留空同目录名）",n)||n;
  try{
   await api("/api/kb/new",{method:"POST",body:JSON.stringify({name:n.trim(),title:t.trim()})});
   const list=await api("/api/kbs");
   document.querySelectorAll("#yqDest,#wxDest").forEach(s=>{s.innerHTML=kbOpts(list,s.value)});
   if(sel)sel.value=n.trim();
   toast("已创建知识库："+n.trim());
  }catch(e){toast(e.message)}
 };

 const ref=()=>vImport(only);
 if($("#yqRef"))$("#yqRef").onclick=ref;
 if($("#wxRef"))$("#wxRef").onclick=ref;
 if($("#yqNewKb"))$("#yqNewKb").onclick=()=>newKb($("#yqDest"));
 if($("#wxNewKb"))$("#wxNewKb").onclick=()=>newKb($("#wxDest"));
 if($("#yqGo"))$("#yqGo").onclick=async()=>{
  const url=$("#yqUrl").value.trim(), dest=destOf("yqDest","yqSub");
  if(!/yuque\.com/.test(url))return toast("请填语雀链接");
  $("#yqGo").disabled=true; lock(true);
  try{ await api("/api/yuque",{method:"POST",body:JSON.stringify({url,dest})});
   toast("已开始下载，完成后在「内容中心 → 文件」里整理"); dlPoll(); }catch(e){ toast(e.message); $("#yqGo").disabled=false; lock(false); }
 };
 if($("#wxGo"))$("#wxGo").onclick=async()=>{
  const urls=$("#wxUrl").value.trim(), dest=destOf("wxDest","wxSub");
  if(!urls)return toast("请先粘贴公众号链接");
  if(!/mp\.weixin\.qq\.com/.test(urls))return toast("链接要含 mp.weixin.qq.com");
  $("#wxGo").disabled=true; lock(true);
  try{ await api("/api/wechat",{method:"POST",body:JSON.stringify({urls,dest})});
   toast("已开始导入，完成后在「内容中心 → 文件」里整理"); dlPoll(); }catch(e){ toast(e.message); $("#wxGo").disabled=false; lock(false); }
 };
 if($("#wxAlbRef"))$("#wxAlbRef").onclick=ref;
 const clGo=async(action,apply)=>{
  const root=$("#clRoot").value.trim()||"微信专辑";
  const pattern=$("#clPat").value.trim();
  const log=$("#clLog");
  const btns=["clScan","clApply","clScanDup","clDelDup"].map(i=>$("#"+i)).filter(Boolean);
  btns.forEach(b=>b.disabled=true);
  log.textContent=(apply?"正在清理，稍等…":"正在扫描…");
  try{
   const r=await api("/api/docs/clean",{method:"POST",body:JSON.stringify({action,root,pattern,apply})});
   const head=action==="dedupe"
     ? `${apply?"已删除重复段落":"重复段落命中"}：${r.changed||0}/${r.files||0} 篇，共 ${r.lines_removed||0} 行`
     : `${apply?"已清理":"扫描结果"}：共 ${r.files||0} 篇，${apply?"改动":"需要清理"} ${r.changed||0} 篇，删 ${r.lines_removed||0} 行、${r.images_removed||0} 张图${r.bytes_freed?`，释放 ${fmtB(r.bytes_freed)}`:""}`;
   const tail=(r.samples||[]).map(s=>s.head_count!==undefined
     ? `· ${s.path}（头 ${s.head_count} 行 / 尾 ${s.tail_count} 行）`
     : `· ${s.path}（${s.removed} 行）`).join("\n");
   log.textContent=head+(tail?"\n\n"+tail:"")+(apply?"\n\n改完点右上角「🚀 推送到 GitHub」发布。":"");
  }catch(e){log.textContent="失败："+e.message}
  finally{btns.forEach(b=>b.disabled=false)}
 };
 if($("#clScan"))$("#clScan").onclick=()=>clGo("clean",false);
 if($("#clApply"))$("#clApply").onclick=()=>{ if(confirm("先备份再清理 docs/"+($("#clRoot").value.trim()||"微信专辑")+"，继续？")) clGo("clean",true); };
 if($("#clScanDup"))$("#clScanDup").onclick=()=>clGo("dedupe",false);
 if($("#clDelDup"))$("#clDelDup").onclick=()=>{ if(confirm("把命中的重复段落全部删掉？")) clGo("dedupe",true); };
 if($("#wxAlbGo"))$("#wxAlbGo").onclick=async()=>{
  const url=$("#wxAlbUrl").value.trim(), dest=destOf("wxDest","wxSub");
  if(!url)return toast("请先粘贴专辑链接");
  if(!/album_id=/.test(url))return toast("专辑链接里要有 album_id；单篇链接请用上面的批量导入");
  $("#wxAlbGo").disabled=true; lock(true);
  try{ await api("/api/wechat/album",{method:"POST",body:JSON.stringify({url,dest})});
   toast("已开始下载整本专辑，先抓目录再逐篇下载，稍等"); dlPoll(); }
  catch(e){ toast(e.message); $("#wxAlbGo").disabled=false; lock(false); }
 };

 if(anyBusy)dlPoll();
}

/* 轮询：只就地更新日志/状态/进度，不重建页面，避免清掉已输入内容 */
function dlPoll(){
 clearTimeout(DLT);
 DLT=setTimeout(async()=>{
  // 不在下载页也继续轮询：任务在跑时右上角落/图标随时能看到进度，切回来自动接上
  let yq={},wx={},wxa={};
  try{ [yq,wx,wxa]=await Promise.all([api("/api/yuque/status"),api("/api/wechat/status"),api("/api/wechat/album/status")]); }catch(e){}
  const yl=$("#yqLog"), wl=$("#wxLog"), al=$("#wxAlbLog");
  if(yl){yl.textContent=(yq.lines||[]).join("\n")||"（还没有日志）";yl.scrollTop=yl.scrollHeight;}
  if(wl){wl.textContent=(wx.lines||[]).join("\n")||"（还没有日志）";wl.scrollTop=wl.scrollHeight;}
  if(al){al.textContent=(wxa.lines||[]).join("\n")||"（还没有日志）";al.scrollTop=al.scrollHeight;}
  const py=$("#pillYq"), pw=$("#pillWx"), pa=$("#pillWxa");
  if(py)py.innerHTML=`<b>语雀</b>${dlPill("yq",yq)}`;
  if(pw)pw.innerHTML=`<b>公众号</b>${dlPill("wx",wx)}`;
  if(pa)pa.innerHTML=`<b>专辑</b>${dlPill("wxa",wxa)}`;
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

/* ---------------- 知识库管理 ---------------- */
async function vKb(){
 const rows=await api("/api/kb");
 if(!(TAB==="content"&&CTAB==="kb"))return;
 const tot=rows.reduce((a,b)=>({f:a.f+b.files,w:a.w+b.words}),{f:0,w:0});
 V().innerHTML=`<div class="card"><div class="spread"><h3>知识库（${rows.length} 个 · ${tot.f} 篇 · ${tot.w.toLocaleString()} 字）</h3>
  <div class="row"><button class="btn pri" id="kbNew">新建知识库</button>
  <button class="btn" id="kbRef">刷新</button></div></div>
 <table><thead><tr><th>知识库</th><th>篇数</th><th>字数</th><th>导航</th><th>最近更新</th><th style="width:270px">操作</th></tr></thead><tbody>
 ${rows.map(r=>`<tr><td>${esc(r.name)}</td><td>${r.files}</td><td>${r.words.toLocaleString()}</td>
  <td class="muted">${r.index?"索引页":"<span style='color:var(--warn)'>无索引</span>"} · ${r.pages?".pages":"自动"}</td>
  <td class="muted">${esc(r.mtime)}</td>
  <td class="row"><button class="btn" data-add="${esc(r.name)}">加文档</button>
   <button class="btn" data-rn="${esc(r.name)}">重命名</button>
   <button class="btn danger" data-dl="${esc(r.name)}">删除</button></td></tr>`).join("")||'<tr><td colspan="6" class="muted">还没有知识库</td></tr>'}
 </tbody></table>
 <div class="hint" style="margin-top:10px">知识库 = <code>docs/</code> 下的一级目录；导航顺序由目录里的 <code>.pages</code> 决定。<br>
 重命名会自动改父级 <code>.pages</code> 里的引用；删除会移入回收站并从导航中摘掉（否则 <code>build --strict</code> 会报缺失）。</div></div>`;

 $("#kbRef").onclick=vKb;
 $("#kbNew").onclick=async()=>{
  const n=prompt("新知识库名称（目录名，如 中间件运维）");if(!n)return;
  const t=prompt("导航显示标题（留空同目录名）",n)||n;
  try{await api("/api/kb/new",{method:"POST",body:JSON.stringify({name:n.trim(),title:t.trim()})});
   toast("已创建："+n);vKb()}catch(e){toast(e.message)}};

 $("#view").querySelectorAll("button[data-add]").forEach(b=>b.onclick=()=>{
  CTAB="docs";GRPUI.tab="docs";saveGrp();TAB="content";nav();render();
  setTimeout(()=>{const q=$("#q");if(q){q.value=b.dataset.add;q.dispatchEvent(new Event("input"))}},60);});

 $("#view").querySelectorAll("button[data-rn]").forEach(b=>b.onclick=async()=>{
  const old=b.dataset.rn;const nv=prompt(`把知识库「${old}」重命名为：`,old);
  if(!nv||nv.trim()===old)return;
  if(!confirm(`确认重命名？\n\n${old} → ${nv}\n目录会整体移动，父级 .pages 引用同步更新。\n文档里的站内链接不会自动改写。`))return;
  try{const r=await api("/api/kb/rename",{method:"POST",body:JSON.stringify({old,new:nv.trim()})});
   toast(`已重命名，更新导航 ${r.pages_refs} 处`);vKb()}catch(e){toast(e.message)}});

 $("#view").querySelectorAll("button[data-dl]").forEach(b=>b.onclick=async()=>{
  const n=b.dataset.dl;
  if(!confirm2(`删除知识库「${n}」？\n\n将移入回收站 backup/admin/_deleted/，并从导航摘除。`,
               `再次确认：确定删除「${n}」？此操作会影响线上，需重新发布才生效。`))return;
  try{const r=await api("/api/kb/delete",{method:"POST",body:JSON.stringify({name:n})});
   toast(`已移入回收站（${r.pages_refs} 处导航引用已清理）`);vKb()}catch(e){toast(e.message)}});
}

/* ---------------- 备份 / 恢复 ---------------- */
async function vBackup(){
 const rows=await api("/api/backups");
 if(TAB!=="backup")return;
 const tot=rows.reduce((a,b)=>a+b.size,0);
 const kindTxt={kb:"常规",pre:"恢复前快照",up:"上传"};
 V().innerHTML=`<div class="card"><div class="spread"><h3>整库备份（${rows.length} 份，共 ${tot.toFixed(1)} MB）</h3>
  <div class="row"><button class="btn pri" id="mk">立即备份</button>
   <label class="btn" style="cursor:pointer">上传备份包<input type="file" id="up" accept=".gz,.tgz" class="hide"></label>
   <span class="muted">常规保留 15 份 · 快照保留 5 份</span></div></div>
  <table><thead><tr><th>文件</th><th>类型</th><th>大小</th><th>时间</th><th style="width:300px"></th></tr></thead><tbody>
  ${rows.map(r=>`<tr><td>${esc(r.name)}</td><td class="muted">${kindTxt[r.kind]||r.kind}</td><td>${r.size} MB</td><td class="muted">${esc(r.mtime)}</td>
   <td class="row"><button class="btn" data-rs="${esc(r.name)}">恢复</button>
   <a class="btn" href="/api/backup/download?name=${encodeURIComponent(r.name)}">下载</a>
   <button class="btn" data-up="${esc(r.name)}">传到 GitHub</button>
   <button class="btn danger" data-x="${esc(r.name)}">删</button></td></tr>`).join("")||'<tr><td colspan="5" class="muted">还没有备份</td></tr>'}
  </tbody></table>
  <div class="muted" style="margin-top:8px">备份内容：docs/ + mkdocs.yml + hooks/ + overrides/ + requirements*.txt（不含 site、.git）。<br>
  恢复会先把当前状态快照为 <code>pre-restore-*</code>，再整体覆盖；恢复完点「立即推送发布」重建站点。</div></div>`;

 $("#mk").onclick=async()=>{const b=$("#mk");b.disabled=true;b.textContent="打包中…";
  try{const r=await api("/api/backup",{method:"POST",body:"{}"});toast(`已生成 ${r.name}（${r.size} MB）`);vBackup()}catch(e){toast(e.message);b.disabled=false;b.textContent="立即备份"}};

 $("#up").onchange=async e=>{const f=e.target.files[0];if(!f)return;
  if(!confirm(`上传「${f.name}」并准备恢复？\n当前状态会先自动快照。`))return;
  toast("上传中…");
  try{
    const r=await fetch("/api/restore/upload",{method:"POST",headers:{"Content-Type":"application/gzip"},body:f});
    const j=await r.json(); if(!r.ok) throw new Error(j.error||r.status);
    toast(`已上传：${j.name}（${j.md} 篇 md）`);
    if(confirm(`包内 ${j.md} 篇文档、${j.entries} 个条目。\n确认恢复到当前仓库？`)) await doRestore(j.name);
  }catch(err){toast(err.message)}};

 $("#view").querySelectorAll("button[data-x]").forEach(x=>x.onclick=async()=>{const n=x.dataset.x;
  if(!confirm2("删除备份 "+n+" ？","再次确认：备份包将被永久删除，无法恢复。"))return;
  try{await api("/api/backup/delete",{method:"POST",body:JSON.stringify({name:n})});toast("已删除");vBackup()}catch(e){toast(e.message)}});

 $("#view").querySelectorAll("button[data-rs]").forEach(x=>x.onclick=async()=>{const n=x.dataset.rs;
  try{
    const i=await api("/api/restore/inspect?name="+encodeURIComponent(n));
    if(i.bad&&i.bad.length)return toast("包内含非预期路径："+i.bad.join(","));
    if(!confirm(`恢复 ${n} ？\n\n• 含 ${i.md} 篇 md、${i.entries} 个条目\n• 会先快照当前状态（pre-restore-*）\n• docs/ 将被整体覆盖，包里没有的新文件会消失\n\n确认继续？`))return;
    await doRestore(n);
  }catch(e){toast(e.message)}});

 $("#view").querySelectorAll("button[data-up]").forEach(b=>b.onclick=async()=>{const n=b.dataset.up;
  if(!confirm(`把 ${n} 推送到 GitHub 的 backups/ 目录？\n\n走仓库 deploy key 直接提交到 main 分支。`))return;
  b.disabled=true;b.textContent="上传中…";
  try{const r=await api("/api/backup/push",{method:"POST",body:JSON.stringify({name:n})});
   toast(`已上传 ${r.name}（${r.size} MB）`);loadRemote();}
  catch(e){toast("上传失败："+e.message)}
  finally{b.disabled=false;b.textContent="传到 GitHub"}});

 appendRemoteCard();
}

function appendRemoteCard(){
 const card=document.createElement("div");
 card.className="card";
 card.style.marginTop="12px";
 card.innerHTML=`<div class="spread"><h3>远程备份（GitHub · main: backups/）</h3>
   <div class="row"><button class="btn pri" id="rbPush">立即备份并上传</button>
   <button class="btn" id="rbRef">刷新远程列表</button></div></div>
  <div id="rbBox" class="muted" style="margin-top:10px">正在读取远程…</div>
  <div class="hint" style="margin-top:10px">用仓库的 deploy key 提交到 <code>main</code> 分支 <code>backups/</code> 目录，不用另配 token；
   换机器或重装后点「拉取并恢复」就能把整库拉回来（会先快照当前 docs）。</div>`;
 $("#view").appendChild(card);
 $("#rbPush").onclick=async()=>{
  const b=$("#rbPush");b.disabled=true;b.textContent="打包并上传…";
  try{const r=await api("/api/backup/push",{method:"POST",body:"{}"});
   toast(`已上传 ${r.name}（${r.size} MB）`);loadRemote();
  }catch(e){toast("上传失败："+e.message)}
  finally{b.disabled=false;b.textContent="立即备份并上传"}};
 $("#rbRef").onclick=loadRemote;
 loadRemote();
}

async function loadRemote(){
 const box=$("#rbBox");
 if(!box)return;
 box.innerHTML='<span class="muted">正在读取远程…</span>';
 try{
  const d=await api("/api/backup/remote");
  const items=d.items||[];
  if(!items.length){box.innerHTML='<div class="muted">仓库 backups/ 里还没有备份。点「立即备份并上传」生成第一份。</div>';return;}
  box.innerHTML=`<table><thead><tr><th style="width:46%">远程文件</th><th style="width:14%">大小</th><th></th></tr></thead><tbody>
   ${items.map(r=>`<tr><td>${esc(r.name)}</td><td class="muted">${r.size} MB</td>
    <td class="row"><button class="btn" data-pl="${esc(r.name)}">拉取并恢复</button></td></tr>`).join("")}
   </tbody></table>`;
  box.querySelectorAll("button[data-pl]").forEach(b=>b.onclick=async()=>{const n=b.dataset.pl;
   if(!confirm(`从 GitHub 拉取 ${n} 并覆盖当前 docs/ ？\n\n会先快照当前状态，恢复完需要再推送发布。`))return;
   b.disabled=true;b.textContent="拉取中…";
   try{const r=await api("/api/backup/pull",{method:"POST",body:JSON.stringify({name:n})});
    toast(`已恢复 ${r.md} 篇（快照 ${r.snapshot}）`);
    if(confirm("恢复完成。现在立即推送发布？")){
     try{const p=await api("/api/autopush",{method:"POST",body:"{}"});
      banner(p.ok?"ok":"bad",p.ok?"推送成功，约 1 分钟后线上生效":"推送失败："+String(p.msg||"").split("\n").filter(Boolean).pop());
     }catch(e){banner("bad","推送失败："+e.message)}
    }
    vBackup();
   }catch(e){toast("拉取失败："+e.message);b.disabled=false;b.textContent="拉取并恢复"}});
 }catch(e){
  box.innerHTML=`<div class="muted">读取远程失败：${esc(e.message)}</div>`;
 }
}

/* ---------------- 共享（SMB） ---------------- */
async function vShare(){
 let d={shares:[],host:"",error:""};
 try{ d=await api("/api/smb"); }catch(e){ d.error=e.message; }
 if(TAB!=="share")return;
 const rows=d.shares||[];
 V().innerHTML=`<div class="card"><div class="spread"><h3>共享新建向导（SMB）</h3>
  <span class="muted">服务器 ${esc(d.host||"?")}</span></div>
  <div class="hint" style="margin-top:8px">共享由 <code>kb-smb</code> 写入 <code>/etc/samba/kb-shares.conf</code> 并热重载 samba，
   不改 <code>smb.conf</code> 其它内容。账号沿用系统里的 Samba 用户（默认 <code>mdftp</code>）。</div>
  <div class="row" style="margin-top:10px">
   <input type="text" id="smName" placeholder="共享名，如 kb2" style="width:180px">
   <input type="text" id="smPath" value="" placeholder="目录（相对 /srv/mkdocs/repo，留空=docs/共享名）" style="flex:1;min-width:260px">
   <input type="text" id="smUser" value="mdftp" placeholder="账号" style="width:130px">
   <label class="muted"><input type="checkbox" id="smRo"> 只读</label>
   <button class="btn pri" id="smGo">创建共享</button>
  </div>
  <table style="margin-top:12px"><thead><tr><th>共享名</th><th>路径</th><th>权限</th><th>账号</th><th style="width:120px"></th></tr></thead><tbody>
  ${rows.map(s=>`<tr><td>${esc(s.name)}</td><td class="muted">${esc(s.path)}</td>
    <td>${s.readonly?"只读":"读写"}</td><td class="muted">${esc(s.users||"")}</td>
    <td class="row"><button class="btn mini" data-cp="\\\\${esc(d.host)}\\${esc(s.name)}">复制地址</button>
    <button class="btn danger mini" data-ds="${esc(s.name)}">删除</button></td></tr>`).join("")||'<tr><td colspan="5" class="muted">还没有共享</td></tr>'}
  </tbody></table>
  <div class="hint" style="margin-top:12px">Windows 端连法：资源管理器地址栏输入 <code>\\\\${esc(d.host||"服务器IP")}\\共享名</code>，
   账号 <code>${esc(d.default_user||"mdftp")}</code>，密码见服务器 <code>/srv/mkdocs/CREDENTIALS.local.md</code>。<br>
   新建后如果共享里没有文档，说明目录是新建的空目录，换个路径或把文档放进去即可。</div></div>`;

 if(d.error)$("#view").insertAdjacentHTML("beforeend",`<div class="hint" style="margin-top:10px;border-left-color:#d64545">读取共享失败：${esc(d.error)}</div>`);

 $("#smGo").onclick=async()=>{
  const name=$("#smName").value.trim(), path=$("#smPath").value.trim();
  const user=$("#smUser").value.trim()||"mdftp", readonly=$("#smRo").checked;
  if(!name)return toast("先填共享名");
  const b=$("#smGo");b.disabled=true;b.textContent="创建中…";
  try{const r=await api("/api/smb/new",{method:"POST",body:JSON.stringify({name,path,user,readonly})});
   toast(`已创建 \\\\${r.host}\\${r.name}`);vShare();
  }catch(e){toast("创建失败："+e.message);b.disabled=false;b.textContent="创建共享"}};

 $("#view").querySelectorAll("button[data-cp]").forEach(b=>b.onclick=async()=>{
  try{await navigator.clipboard.writeText(b.dataset.cp);toast("已复制："+b.dataset.cp)}catch(e){prompt("复制这个地址：",b.dataset.cp)}});

 $("#view").querySelectorAll("button[data-ds]").forEach(b=>b.onclick=async()=>{const n=b.dataset.ds;
  if(!confirm2(`删除共享 ${n} ？`,`再次确认：共享会从配置里摘掉，目录和文件不动。`))return;
  try{await api("/api/smb/del",{method:"POST",body:JSON.stringify({name:n})});toast("已删除");vShare()}catch(e){toast(e.message)}});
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

/* ---------------- 文件管理器：双栏跨知识库移动/复制/删除 ----------------
   左栏 = 当前 md 所在的知识库，右栏 = 目标知识库；勾选后点「发送」，或者直接把行拖到对面。
   路径统一用 docs 相对路径，和「文档」页签里的 rel 是同一套。 */
let FM={L:{kb:"",sub:""},R:{kb:"",sub:""},sel:{L:new Set(),R:new Set()}};

const kbOpts=(list,val)=>list.map(k=>`<option value="${esc(k.name)}"${k.name===val?" selected":""}>${esc(k.title)}（${k.files} 篇）</option>`).join("");

async function vFiles(){
 V().innerHTML=`
 <div class="card fmcard"><div class="spread"><h3>文件管理器</h3>
  <div class="row"><span class="muted">勾选左边要搬的文章/目录 → 「发送 →」或直接拖到右栏；右键有重命名、删除、新建文件夹</span>
  <button class="btn" id="fmRef">刷新</button></div></div></div>
 <div class="fm">
  <section class="card fmpane"><div class="fmbar">
    <select class="fmkb" data-side="L" title="当前知识库"></select>
    <button class="btn mini" data-up="L" title="上一级">↑</button>
    <button class="btn mini" data-mkdir="L" title="新建文件夹">＋</button></div>
   <div class="fmcrumb" id="crumbL"></div>
   <div class="fmlist" id="listL" data-side="L"></div></section>
  <div class="fmmid">
   <button class="btn pri" id="fmSend">发送 →</button>
   <button class="btn" id="fmCopy">复制 →</button>
   <button class="btn" id="fmBack">← 移回</button></div>
  <section class="card fmpane"><div class="fmbar">
    <select class="fmkb" data-side="R" title="目标知识库"></select>
    <button class="btn mini" data-up="R" title="上一级">↑</button>
    <button class="btn mini" data-mkdir="R" title="新建文件夹">＋</button></div>
   <div class="fmcrumb" id="crumbR"></div>
   <div class="fmlist" id="listR" data-side="R"></div></section>
 </div>
 <div class="hint" style="margin-top:10px">拖动 = 移动；按住 <code>Shift</code> 拖动或点「复制 →」= 复制一份。<br>
  删除会移入回收站 <code>backup/admin/_deleted/</code>，线上要重新发布才变化；搬完记得点右上角「🚀 推送到 GitHub」。</div>`;

 const fillSel=()=>{
  const list=FM.L.kbs||[];
  document.querySelectorAll("select.fmkb").forEach(s=>{const side=s.dataset.side;
   s.innerHTML=kbOpts(list,FM[side].kb)});
 };

 async function loadSide(side){
  const st=FM[side];
  if(!st.kb){$("#list"+side).innerHTML='<div class="muted" style="padding:10px">还没有知识库，先去「知识库」页签新建一个</div>';return}
  let d;
  try{ d=await api(`/api/fs?kb=${encodeURIComponent(st.kb)}&sub=${encodeURIComponent(st.sub)}`); }
  catch(e){ $("#list"+side).innerHTML=`<div class="muted" style="padding:10px">${esc(e.message)}</div>`;return }
  FM.L.kbs=d.kbs||[]; fillSel();
  FM.sel[side].clear();
  drawCrumb(side);
  drawList(side,d.items);
 }

 function drawCrumb(side){
  const st=FM[side], parts=st.sub?st.sub.split("/"):[];
  const box=$("#crumb"+side); if(!box)return;
  const title=(FM.L.kbs.find(k=>k.name===st.kb)||{}).title||st.kb;
  box.innerHTML=[`<b>${esc(title)}</b>`].concat(parts.map((p,i)=>`<span data-i="${i+1}">${esc(p)}</span>`)).join(" / ");
  box.querySelectorAll("span[data-i]").forEach(s=>s.onclick=()=>{
   st.sub=parts.slice(0,Number(s.dataset.i)).join("/");loadSide(side)});
 }

 function drawList(side,items){
  const box=$("#list"+side); if(!box)return;
  box.innerHTML=items.map(it=>`<div class="fmit${it.dir?" dir":""}" tabindex="-1" draggable="true" data-p="${esc(it.path)}" data-dir="${it.dir?1:0}" title="${esc(it.path)}">
    <span class="nm">${it.dir?"📁":"📄"} ${esc(it.name)}${it.dir&&it.md?` <span class="dim">(${it.md})</span>`:""}</span>
    <span class="sz">${esc(it.size||"")}</span><span class="tm">${esc(it.mtime||"")}</span><button class="rowmenu" title="更多操作：重命名/发送/删除">⋯</button></div>`).join("")
   ||'<div class="muted" style="padding:10px">这个目录是空的</div>';

  box.querySelectorAll(".fmit").forEach(row=>{
   const p=row.dataset.p, isDir=row.dataset.dir==="1";
   row.onclick=e=>{
    if(!(e.ctrlKey||e.metaKey||e.shiftKey))FM.sel[side].clear();
    if(FM.sel[side].has(p))FM.sel[side].delete(p);else FM.sel[side].add(p);
    box.querySelectorAll(".fmit").forEach(r=>r.classList.toggle("on",FM.sel[side].has(r.dataset.p)));
   };
   row.ondblclick=()=>{
    if(isDir){FM[side].sub=p.slice(FM[side].kb.length+1);loadSide(side)}
    else if(/\.md$/i.test(p))openInDocs(p);
    else toast("只有 .md 能在面板里编辑");
   };
   const mb=row.querySelector(".rowmenu");
   if(mb)mb.onclick=ev=>{ev.stopPropagation();FM.sel[side].clear();FM.sel[side].add(p);
    box.querySelectorAll(".fmit").forEach(r=>r.classList.toggle("on",r.dataset.p===p));
    fmMenu(ev.clientX,ev.clientY,side,p,isDir)};
   row.oncontextmenu=e=>{e.preventDefault();
    if(!FM.sel[side].has(p)){FM.sel[side].clear();FM.sel[side].add(p);
     box.querySelectorAll(".fmit").forEach(r=>r.classList.toggle("on",FM.sel[side].has(r.dataset.p)));}
    fmMenu(e.clientX,e.clientY,side,p,isDir)};
   row.ondragstart=e=>{
    if(!FM.sel[side].has(p)){FM.sel[side].clear();FM.sel[side].add(p)}
    e.dataTransfer.setData("text/plain",JSON.stringify([...FM.sel[side]]));
    e.dataTransfer.effectAllowed="copyMove";
   };
   if(isDir){
    row.ondragover=e=>{e.preventDefault();e.stopPropagation();row.classList.add("over")};
    row.ondragleave=()=>row.classList.remove("over");
    row.ondrop=async e=>{e.preventDefault();e.stopPropagation();row.classList.remove("over");
     await dropInto(e.dataTransfer.getData("text/plain"),p,e.shiftKey?"copy":"move")};
   }
  });
 }

 // 拖到空白处 = 放进当前目录
 ["L","R"].forEach(side=>{
  const box=$("#list"+side);
  box.ondragover=e=>{e.preventDefault();box.classList.add("over")};
  box.ondragleave=()=>box.classList.remove("over");
  box.ondrop=async e=>{e.preventDefault();box.classList.remove("over");
   const st=FM[side], dst=st.sub?`${st.kb}/${st.sub}`:st.kb;
   await dropInto(e.dataTransfer.getData("text/plain"),dst,e.shiftKey?"copy":"move")};
 });

 async function dropInto(raw,dst,mode){
  let srcs=[];try{srcs=JSON.parse(raw||"[]")}catch(e){}
  if(!srcs.length)return;
  try{
   const r=await api("/api/fs/move",{method:"POST",body:JSON.stringify({srcs,dst,mode})});
   toast(`${mode==="copy"?"已复制":"已移动"} ${r.done.length} 项${r.skipped.length?`，跳过 ${r.skipped.length} 项（${r.skipped[0].why}）`:""}`);
   await Promise.all([loadSide("L"),loadSide("R")]);
  }catch(e){toast(e.message)}
 }

 async function sendTo(mode){
  const srcs=[...FM.sel.L];
  if(!srcs.length)return toast("先在左栏勾选要搬的文章或目录");
  const st=FM.R, dst=st.sub?`${st.kb}/${st.sub}`:st.kb;
  try{
   const r=await api("/api/fs/move",{method:"POST",body:JSON.stringify({srcs,dst,mode})});
   toast(`${mode==="copy"?"已复制":"已发送"} ${r.done.length} 项到 ${st.kb}`);
   await Promise.all([loadSide("L"),loadSide("R")]);
  }catch(e){toast(e.message)}
 }

 $("#fmSend").onclick=()=>sendTo("move");
 $("#fmCopy").onclick=()=>sendTo("copy");
 $("#fmBack").onclick=async()=>{
  const srcs=[...FM.sel.R];
  if(!srcs.length)return toast("先在右栏勾选要移回的内容");
  const st=FM.L, dst=st.sub?`${st.kb}/${st.sub}`:st.kb;
  try{const r=await api("/api/fs/move",{method:"POST",body:JSON.stringify({srcs,dst,mode:"move"})});
   toast(`已移回 ${r.done.length} 项`);await Promise.all([loadSide("L"),loadSide("R")]);
  }catch(e){toast(e.message)}
 };
 $("#fmRef").onclick=()=>{loadSide("L");loadSide("R")};

 document.querySelectorAll(".fmkb").forEach(s=>s.onchange=()=>{const side=s.dataset.side;
  FM[side].kb=s.value;FM[side].sub="";loadSide(side)});
 document.querySelectorAll("button[data-up]").forEach(b=>b.onclick=()=>{
  const side=b.dataset.up;const p=FM[side].sub.split("/").filter(Boolean);
  p.pop();FM[side].sub=p.join("/");loadSide(side)});
 document.querySelectorAll("button[data-mkdir]").forEach(b=>b.onclick=async()=>{
  const side=b.dataset.mkdir, st=FM[side];
  const n=prompt("新建文件夹名称");if(!n)return;
  try{await api("/api/fs/mkdir",{method:"POST",body:JSON.stringify({kb:st.kb,sub:st.sub,name:n.trim()})});
   toast("已创建："+n);loadSide(side)}catch(e){toast(e.message)}});

 // 首屏：左栏取第一个知识库，右栏取第二个（没有就同一个）
 const kbs=await api("/api/kbs");
 FM.L.kbs=kbs;
 if(!FM.L.kb)FM.L.kb=(kbs[0]||{}).name||"";
 if(!FM.R.kb)FM.R.kb=(kbs[1]||kbs[0]||{}).name||"";
 fillSel();
 await Promise.all([loadSide("L"),loadSide("R")]);
}

/* 右键菜单：打开 / 重命名 / 发送 / 复制 / 新建文件夹 / 删除 */
function fmMenu(x,y,side,path,isDir){
 try{
 document.querySelectorAll(".fmmenu").forEach(m=>m.remove());
 const other=side==="L"?"R":"L";
 const md=/\.md$/i.test(path);
 const items=[
  md&&[`打开编辑`,()=>openInDocs(path)],
  [`重命名`,async()=>{
    const n=prompt("新名称",path.split("/").pop());if(!n)return;
    try{const r=await api("/api/fs/rename",{method:"POST",body:JSON.stringify({path,name:n.trim()})});
     toast(`已重命名${r.pages_refs?`，更新导航 ${r.pages_refs} 处`:""}`);
     await Promise.all([refreshSide("L"),refreshSide("R")]);
    }catch(e){toast(e.message)}}],
  [`${other==="R"?"发送到右栏":"发送到左栏"}`,()=>moveToSide(side,other,"move")],
  [`${other==="R"?"复制到右栏":"复制到左栏"}`,()=>moveToSide(side,other,"copy")],
  isDir&&[`在此新建文件夹`,async()=>{
    const n=prompt("文件夹名称");if(!n)return;
    const kb=path.split("/")[0], sub=path.split("/").slice(1).join("/");
    try{await api("/api/fs/mkdir",{method:"POST",body:JSON.stringify({kb,sub,name:n.trim()})});
     toast("已创建");refreshSide(side)}catch(e){toast(e.message)}}],
  [`删除`,async()=>{
    const list=[...FM.sel[side]].length?[...FM.sel[side]]:[path];
    if(!confirm2(`删除 ${list.length} 项？\n\n`+list.slice(0,5).join("\n"),"再次确认：将移入回收站 backup/admin/_deleted/。"))return;
    try{const r=await api("/api/fs/delete",{method:"POST",body:JSON.stringify({paths:list})});
     toast(`已移入回收站 ${r.deleted.length} 项`);
     await Promise.all([refreshSide("L"),refreshSide("R")]);
    }catch(e){toast(e.message)}}],
 ].filter(Boolean);

 const m=document.createElement("div");
 m.className="fmmenu";
 m.innerHTML=items.map(([t],i)=>`<div data-i="${i}"${t==="删除"?' class="danger"':""}>${esc(t)}</div>`).join("");
 document.body.appendChild(m);
 const r=m.getBoundingClientRect();
 m.style.left=Math.min(x,innerWidth-r.width-10)+"px";
 m.style.top=Math.min(y,innerHeight-r.height-10)+"px";
 m.querySelectorAll("div[data-i]").forEach(d=>d.onclick=()=>{m.remove();items[Number(d.dataset.i)][1]()});
 const opened=Date.now();
 const closer=e=>{if(Date.now()-opened<400)return;if(m.contains(e.target))return;
  m.remove();document.removeEventListener("mousedown",closer,true)};
 setTimeout(()=>document.addEventListener("mousedown",closer,true),0);
 document.addEventListener("contextmenu",()=>m.remove(),{once:true});

 }catch(err){toast("菜单异常："+((err&&err.message)||err))}
}

async function moveToSide(from,to,mode){
 const srcs=[...FM.sel[from]];
 if(!srcs.length)return toast("先勾选要搬的内容");
 const st=FM[to], dst=st.sub?`${st.kb}/${st.sub}`:st.kb;
 try{const r=await api("/api/fs/move",{method:"POST",body:JSON.stringify({srcs,dst,mode})});
  toast(`${mode==="copy"?"已复制":"已移动"} ${r.done.length} 项到 ${st.kb}`);
  await Promise.all([refreshSide("L"),refreshSide("R")]);
 }catch(e){toast(e.message)}
}

/* 重新读某一栏（不重建页面，保住滚动位置） */
async function refreshSide(side){
 const box=$("#list"+side), st=FM[side];
 if(!box||!st.kb)return;
 try{
  const d=await api(`/api/fs?kb=${encodeURIComponent(st.kb)}&sub=${encodeURIComponent(st.sub)}`);
  FM.L.kbs=d.kbs||[];
  box.innerHTML=d.items.map(it=>`<div class="fmit${it.dir?" dir":""}" tabindex="-1" draggable="true" data-p="${esc(it.path)}" data-dir="${it.dir?1:0}" title="${esc(it.path)}">
    <span class="nm">${it.dir?"📁":"📄"} ${esc(it.name)}</span><span class="sz">${esc(it.size||"")}</span><span class="tm">${esc(it.mtime||"")}</span><button class="rowmenu" title="更多操作：重命名/发送/删除">⋯</button></div>`).join("")
   ||'<div class="muted" style="padding:10px">这个目录是空的</div>';
  box.querySelectorAll(".fmit").forEach(row=>{
   const p=row.dataset.p,isDir=row.dataset.dir==="1";
   row.onclick=e=>{if(!(e.ctrlKey||e.metaKey))FM.sel[side].clear();
    FM.sel[side].add(p);box.querySelectorAll(".fmit").forEach(r=>r.classList.toggle("on",FM.sel[side].has(r.dataset.p)))};
   row.ondblclick=()=>{if(isDir){FM[side].sub=p.slice(FM[side].kb.length+1);refreshSide(side)}
    else if(/\.md$/i.test(p))openInDocs(p)};
   const mb=row.querySelector(".rowmenu");
   if(mb)mb.onclick=ev=>{ev.stopPropagation();FM.sel[side].clear();FM.sel[side].add(p);
    fmMenu(ev.clientX,ev.clientY,side,p,isDir)};
   row.oncontextmenu=e=>{e.preventDefault();FM.sel[side].clear();FM.sel[side].add(p);
    box.querySelectorAll(".fmit").forEach(r=>r.classList.toggle("on",FM.sel[side].has(r.dataset.p)));
    fmMenu(e.clientX,e.clientY,side,p,isDir)};
   row.ondragstart=e=>{if(!FM.sel[side].has(p)){FM.sel[side].clear();FM.sel[side].add(p)}
    e.dataTransfer.setData("text/plain",JSON.stringify([...FM.sel[side]]))};
   if(isDir){
    row.ondragover=e=>{e.preventDefault();e.stopPropagation();row.classList.add("over")};
    row.ondragleave=()=>row.classList.remove("over");
    row.ondrop=async e=>{e.preventDefault();e.stopPropagation();row.classList.remove("over");
     const srcs=JSON.parse(e.dataTransfer.getData("text/plain")||"[]");
     if(!srcs.length)return;
     try{const r=await api("/api/fs/move",{method:"POST",body:JSON.stringify({srcs,dst:p,mode:e.shiftKey?"copy":"move"})});
      toast(`已移动 ${r.done.length} 项`);await Promise.all([refreshSide("L"),refreshSide("R")]);
     }catch(err){toast(err.message)}};
   }
  });
 }catch(e){box.innerHTML=`<div class="muted" style="padding:10px">${esc(e.message)}</div>`}
}

/* ---------------- 采集归档：链接排队 → 下载 → 归档收藏夹 ---------------- */
/* 扩展是否已装：靠 content.js 在 <html> 上打的标记判断 */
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
const mkKind=u=>/yuque\.com/i.test(u)?"语雀":/mp\.weixin\.qq\.com/i.test(u)?"公众号":/\.md($|[?#])/i.test(u)?"md":"网页";
async function vCollect(){
 const R=()=>GRPW||$("#view");
 let d={items:[],pending:0,archived:0};
 try{ d=await api("/api/links"); }catch(e){}
 await loadSkip();
 if(!(TAB==="content"&&CTAB==="collect"))return;
 const EXT=extInstalled();
 /* 扩展的 content.js 可能比本脚本晚一点点执行，稍后再判断一次，免得收藏夹卡不出现 */
 if(!EXT&&!window._EXT_RECHECK){
  window._EXT_RECHECK=true;
  setTimeout(()=>{ if(extInstalled()) vCollect(); },700);
 }
 if(window._CLEX===undefined){
  const keep=localStorage.getItem("clExtOpen");
  window._CLEX = keep===null ? !EXT : keep==="1";
 }
 const show=window._CLSHOW||"pending";
 const items=(d.items||[]).filter(it=>show==="archived"?it.archived:!it.archived);
 const rows=items.map(it=>`<tr>
   <td class="cck"><input type="checkbox" class="clck" data-u="${esc(it.url)}" data-k="${esc(it.kind||"")}"${it.downloaded?" disabled title=\"已下载，无需再下\"":""}></td>
   <td class="cnm" title="${esc(it.name)}">${it.downloaded&&it.path
      ?`<a class="clopen" href="${esc(docPageUrl(it.path))}" target="_blank" rel="noopener" title="打开文档页面：${esc(it.path)}">${esc(it.name||"（未命名）")} ↗</a>`
      :esc(it.name||"（未下载）")}</td>
   <td>${esc(it.kind||"")}</td>
   <td class="curl"><a href="${esc(it.url)}" target="_blank" rel="noopener" title="${esc(it.url)}">${esc(it.url)}</a></td>
   <td>${it.downloaded?`<span class="tag ok">已下载</span>`:`<span class="tag">未下载</span>`}</td>
   <td class="cact">
    ${it.downloaded?"":`<button class="btn mini" data-dl="${esc(it.url)}">下载</button>`}
    ${it.archived?`<button class="btn mini" data-unarch="${esc(it.url)}">移回待处理</button>`
                :`<button class="btn mini" data-arch="${esc(it.url)}">归档</button>`}
    <button class="btn mini danger" data-del="${esc(it.url)}">删除</button>
   </td></tr>`).join("")||`<tr><td colspan="6" class="muted" style="padding:14px">${show==="archived"?"收藏夹还是空的：把下载完成的条目点「归档」就会收到这里。":"这边还没有内容，点工具栏 🗃 图标抓一次，或把语雀/公众号地址粘到上面。"}</td></tr>`;

 const ORG=location.origin, RAW="https://raw.githubusercontent.com/rainayom/RainAYOM.github.io/main/server/web/ext";
 const C_PS="& ([scriptblock]::Create((irm '"+RAW+"/install-link-collector.ps1'))) -Api '"+ORG+"' -User '"+ME.user+"' -Pass '你的密码'";
 const C_SH="curl -fsSL "+RAW+"/install-link-collector.sh | bash -s -- --api "+ORG+" --user "+ME.user+" --pass '你的密码'";
 const folded=EXT&&!window._CLEX;
 V().innerHTML=`
 <div class="card extc${folded?" folded":""}${EXT?" ready":""}">
  <div class="spread exthead">
   <b>⚡ 一键抓当前所有标签</b>
   <span class="muted">${EXT?"扩展已装好：下面可直接读收藏夹，点工具栏 🗃 图标可抓窗口里的标签":"装个浏览器扩展：工具栏点一下，把窗口里所有语雀/公众号标签全抓进来"}</span>
   ${EXT?`<button class="btn mini extgrow" id="clExtToggle" title="展开/收起安装说明">${folded?"展开 ▾":"收起 ▲"}</button>`
        :`<span class="tag">未检测到扩展</span>`}
  </div>
  <div class="extbody">
   <div class="row" style="gap:8px;margin:9px 0 2px">
    <a class="btn pri" href="https://github.com/rainayom/RainAYOM.github.io/raw/main/server/web/ext/link-collector.zip" target="_blank" rel="noopener">⬇ 去 GitHub 下载扩展</a>
    <a class="btn" href="https://github.com/rainayom/RainAYOM.github.io/tree/main/server/web/ext/link-collector" target="_blank" rel="noopener">在 GitHub 看源码</a>
    <a class="btn" href="https://microsoftedge.microsoft.com/addons/Microsoft-Edge-Extensions-Home" target="_blank" rel="noopener">商店搜索安装</a>
    <span class="muted">解压 → 浏览器「加载已解压的扩展程序」选中 <code style="white-space:nowrap">link-collector</code> 文件夹</span>
   </div>
   <div class="cdl"><span class="os">Windows</span><code>${esc(C_PS)}</code><button class="btn mini" data-cp="${esc(C_PS)}">复制</button></div>
   <div class="cdl"><span class="os">mac/Linux</span><code>${esc(C_SH)}</code><button class="btn mini" data-cp="${esc(C_SH)}">复制</button></div>
   <div class="muted" style="margin-top:6px">命令会从 GitHub 拉扩展并写好本面板地址与账号；装完在 <code>chrome://extensions</code> 打开「开发者模式」→「加载解压缩的扩展」，选中脚本提示的目录即可。之后工具栏 🗃 图标里点「加入并下载」。</div>
  </div>
 </div>

 ${EXT?`<div class="card clmk" id="clMk">
  <div class="spread"><h3 style="margin:0">📁 从浏览器收藏夹导入</h3>
   <span class="muted" id="mkTip">按文件夹挑，勾一条选一条；下载归档后，对应书签会自动挪进「已归档文档 / 微信 · 语雀」</span></div>
  <div class="row mkrow">
   <button class="btn" id="mkLoad">读取收藏夹</button>
   <select id="mkDir" class="clq"><option value="">全部书签</option></select>
   <input id="mkQ" class="clq" type="search" placeholder="搜索标题 / 地址">
   <span class="muted" id="mkCnt"></span>
  </div>
  <div class="clwrap" id="mkWrap" style="display:none">
   <table class="cltab2">
    <thead><tr><th class="cck"><input type="checkbox" id="mkAll" title="全选当前列出的条目"></th>
     <th>标题</th><th>来源</th><th>地址</th></tr></thead>
    <tbody id="mkBody"></tbody>
   </table>
  </div>
  <div class="row" style="margin-top:9px">
   <button class="btn pri" id="mkAdd" disabled>加入待处理</button>
   <button class="btn" id="mkAddDl" disabled>加入并下载</button>
   <button class="btn" id="mkTidy" title="把已下载文档对应的书签，挪进 书签栏/已归档文档">🧹 整理书签</button>
   <span class="muted" id="mkSel">未选</span>
  </div>
 </div>`:""}

 <div class="card">
  <div class="spread"><h3>🗃 采集归档</h3>
   <span class="muted">粘贴链接 → 排队 → 点「下载」入库 → 自动/手动归档到收藏夹</span></div>
  <div class="clstate ${PAUSED?"pz":"run"}" id="clState"></div>
  <div class="row dlrow" style="align-items:flex-start">
   <textarea id="clUrls" rows="3" placeholder="把浏览器当前标签页的地址粘进来，一行一个（也支持一次粘一串）&#10;https://www.yuque.com/xxx/yyy&#10;https://mp.weixin.qq.com/s/zzz"></textarea>
  </div>
  <div class="row">
   <button class="btn pri" id="clAdd">加入待处理</button>
   <button class="btn" id="clAddDl">加入并立即下载</button>
   <button class="btn" id="clRef">刷新</button>
   <span class="muted" id="clTip">语雀 / 公众号 / .md / 普通网页都能收：网页会抓正文转成 Markdown，重复的自动跳过</span>
  </div>
  <div class="row" style="margin-top:6px;align-items:center">
   <span class="muted" title="这些站点/地址一律不采集，扩展嗅探也会跳过">🚫 不采集的站点</span>
   <input id="clSkip" class="clq" style="flex:1;min-width:220px" placeholder="192.168.7.130, localhost, 127.0.0.1" value="${esc((window._SKIP||[]).join(", "))}">
   <button class="btn mini" id="clSkipSave">保存白名单</button>
  </div>
 </div>

 <div class="card" style="margin-top:12px">
  <div class="spread">
   <div class="clsw">
    <button class="cltab${show==="pending"?" on":""}" data-s="pending">待处理 ${d.pending||0}</button>
    <button class="cltab${show==="archived"?" on":""}" data-s="archived">已归档 ${d.archived||0}</button>
   </div>
   <span class="muted">「是否已下载」靠扫 docs 里 md 的来源网址判断，不会重复下</span>
  </div>
  <div class="clbar">
   <input id="clQ" class="clq" type="search" placeholder="搜索文档名称 / 地址 / 来源" value="${esc(window._CLQ||"")}">
   <button class="btn mini" id="clDlSel" disabled>⬇ 下载选中</button>
   <span class="muted" id="clSel">未选</span>
   <span class="muted" id="clCnt" style="margin-left:auto"></span>
  </div>
  <div class="clwrap">
   <table class="cltab2">
    <thead><tr>
     <th class="cck"><input type="checkbox" id="clAll" title="全选当前列出的文档"></th>
     <th>文档名称</th><th>来源</th><th>文档地址</th><th>是否下载</th><th>操作</th>
    </tr></thead>
    <tbody>${rows}</tbody>
   </table>
  </div>
 </div>`;

 const reload=()=>vCollect();
 const add=async thenDl=>{
  const urls=$("#clUrls").value.trim();
  if(!urls)return toast("先粘贴链接");
  try{
   const r=await api("/api/links/add",{method:"POST",body:JSON.stringify({urls})});
   if(r&&r.paused){ PAUSED=true; paintPause(); return toast(r.error||"采集已暂停，先点 ▶ 开启采集"); }
   const ok=(r.added||[]).length;
   toast(`加入 ${ok} 条${(r.skipped||[]).length?`，跳过 ${r.skipped.length} 条（重复或不支持）`:""}`);
   if(thenDl&&ok)for(const u of r.added){try{await api("/api/links/download",{method:"POST",body:JSON.stringify({url:u})})}catch(e){}}
   if(thenDl&&ok){toast("已开始下载，进度见「语雀下载 / 微信下载」");dlPoll()}
   window._CLSHOW="pending"; reload();
  }catch(e){toast(e.message)}
 };
 $("#clAdd").onclick=()=>add(false);
 $("#clAddDl").onclick=()=>add(true);
 $("#clRef").onclick=reload;
 paintPause();   /* 采集状态条 + 顶部暂停图标同步 */
 $("#clSkipSave").onclick=async()=>{
  const v=$("#clSkip").value.trim();
  if(!v)return toast("白名单不能为空");
  try{
   const r=await api("/api/links/skip",{method:"POST",body:JSON.stringify({hosts:v})});
   window._SKIP=r.hosts||[];
   $("#clSkip").value=window._SKIP.join(", ");
   toast("白名单已保存："+window._SKIP.join("、"));
   reload();
  }catch(e){toast("保存失败："+e.message)}
 };
 document.querySelectorAll(".cltab").forEach(b=>b.onclick=()=>{window._CLSHOW=b.dataset.s;reload()});

 /* 扩展装了就把安装说明收起来，右上角可展开 */
 const tg=$("#clExtToggle");
 if(tg) tg.onclick=()=>{
  const card=tg.closest(".extc");
  const folded=card.classList.toggle("folded");
  window._CLEX=!folded;
  localStorage.setItem("clExtOpen",folded?"0":"1");
  tg.textContent=folded?"展开 ▾":"收起 ▲";
 };

 /* 收藏夹导入（只在检测到扩展时出现） */
 if(EXT){
  extSyncToken();
  const Q=s=>R().querySelector(s);
  const marks=()=>window._CLMARKS||[];
  const inDir=m=>{const d=(Q("#mkDir")||{}).value||"";return !d||m.path===d||m.path.indexOf(d+" / ")===0};
  const pick=()=>[...R().querySelectorAll(".mkck")].filter(c=>c.checked).map(c=>c.dataset.u);
  const syncMk=()=>{
   const n=pick().length;
   const s=Q("#mkSel"); if(s)s.textContent=n?`已选 ${n} 条`:"未选";
   const b1=Q("#mkAdd"),b2=Q("#mkAddDl");
   if(b1)b1.disabled=!n; if(b2)b2.disabled=!n;
   const all=Q("#mkAll"),vis=[...R().querySelectorAll(".mkck")];
   if(all){ all.checked=vis.length>0&&vis.every(c=>c.checked); all.indeterminate=vis.some(c=>c.checked)&&!all.checked; }
  };
  const renderMk=()=>{
   const body=Q("#mkBody"); if(!body)return;
   const qq=((Q("#mkQ")||{}).value||"").trim().toLowerCase();
   const list=marks().filter(m=>inDir(m)&&(!qq||(m.title+" "+m.url).toLowerCase().indexOf(qq)>=0));
   body.innerHTML=list.map(m=>`<tr>
     <td class="cck"><input type="checkbox" class="mkck" data-u="${esc(m.url)}"></td>
     <td class="cnm" title="${esc(m.title)}">${esc(m.title)}</td>
     <td>${esc(mkKind(m.url))}</td>
     <td class="curl"><a href="${esc(m.url)}" target="_blank" rel="noopener" title="${esc(m.url)}">${esc(m.url)}</a></td>
    </tr>`).join("")||`<tr><td colspan="4" class="muted" style="padding:12px">这个范围里没有书签${qq?"（清空搜索再看）":""}</td></tr>`;
   body.querySelectorAll(".mkck").forEach(c=>c.onchange=syncMk);
   const cnt=Q("#mkCnt"); if(cnt)cnt.textContent=`显示 ${list.length} / ${marks().length}`;
   syncMk();
  };
  const fillDirs=()=>{
   const sel=Q("#mkDir"); if(!sel)return;
   const cnt={};
   marks().forEach(m=>{
    const ps=m.path.split(" / ");
    for(let i=1;i<=ps.length;i++){ const k=ps.slice(0,i).join(" / "); cnt[k]=(cnt[k]||0)+1; }
   });
   const cur=sel.value;
   const keys=Object.keys(cnt).sort((a,b)=>a.localeCompare(b,"zh"));
   sel.innerHTML=`<option value="">全部书签（${marks().length}）</option>`+
    keys.map(k=>`<option value="${esc(k)}">${esc(k)}（${cnt[k]}）</option>`).join("");
   if(cur&&cnt[cur])sel.value=cur;
   sel.onchange=renderMk;
  };
  const ld=Q("#mkLoad");
  if(ld) ld.onclick=async()=>{
   const old=ld.textContent; ld.disabled=true; ld.textContent="读取中…";
   try{
    const r=await extReq({type:"bookmarks"},"bookmarks");
    if(!r.ok) throw new Error(r.error||"扩展没给数据");
    window._CLMARKS=flatMarks(r.tree).filter(m=>!skipHit(m.url));
    const w=Q("#mkWrap"); if(w)w.style.display="";
    fillDirs(); renderMk();
    const t=Q("#mkTip"); if(t)t.textContent=`读到 ${marks().length} 条书签：选文件夹，或直接搜关键字`;
   }catch(e){ toast(e.message) }
   finally{ ld.disabled=false; ld.textContent=old }
  };
  const mq=Q("#mkQ"); if(mq)mq.oninput=renderMk;
  const ma=Q("#mkAll"); if(ma)ma.onchange=()=>{
   R().querySelectorAll(".mkck").forEach(c=>c.checked=ma.checked);
   syncMk();
  };
  const addMarks=async wantDl=>{
   const us=pick(); if(!us.length)return toast("先勾选要加入的条目");
   try{
    const r=await api("/api/links/add",{method:"POST",body:JSON.stringify({urls:us.join("\n")})});
    if(r&&r.paused){ PAUSED=true; paintPause(); return toast(r.error||"采集已暂停，先点 ▶ 开启采集"); }
    const added=r.added||[],skipped=r.skipped||[];
    toast(`加入 ${added.length} 条${skipped.length?`，跳过 ${skipped.length} 条（已在清单里）`:""}`);
    if(wantDl&&added.length){
     const can=added.slice();
     for(const u of can){ try{ await api("/api/links/download",{method:"POST",body:JSON.stringify({url:u})}) }catch(e){} }
     toast(`已提交 ${can.length} 条下载`);
     /* 盯到下载完 → 自动归档 → 再把书签挪进「已归档文档」 */
     if(can.length){
      dlPoll();
      let n=0;
      const t=setInterval(async()=>{
       n++;
       try{
        const rr=await api("/api/links"); const its=rr.items||[];
        const norm=s=>String(s||"").replace(/\/$/,"");
        const done=can.every(u=>{ const h=its.find(x=>norm(x.url)===norm(u)); return h&&h.downloaded; });
        if(done){
         clearInterval(t);
         await api("/api/links/archive",{method:"POST",body:JSON.stringify({urls:can,on:true})});
         toast(`${can.length} 条下载完成，已归档`);
         await moveMarks(can);
         window._CLSHOW="pending"; reload();
        }else if(n>90){ clearInterval(t); toast("部分还在后台下载，稍后点「整理已归档书签」补挪"); }
       }catch(e){ clearInterval(t); }
      },4000);
     }
    }
    window._CLSHOW="pending"; reload();
   }catch(e){ toast(e.message) }
  };
  const b1=Q("#mkAdd"),b2=Q("#mkAddDl");
  if(b1)b1.onclick=()=>addMarks(false);
  if(b2)b2.onclick=()=>addMarks(true);
  /* 手动补做：把「已归档」里那些文档的书签统一挪过去（以前下载过的也能补） */
  const tb=Q("#mkTidy");
  if(tb) tb.onclick=async()=>{
   const us=(d.items||[]).filter(it=>it.downloaded).map(it=>it.url);
   if(!us.length) return toast("还没有下载完成的文档");
   tb.disabled=true; const old=tb.textContent; tb.textContent="整理中…";
   const r=await moveMarks(us);
   tb.disabled=false; tb.textContent=old;
   if(r) toast(r.moved?`已归档 ${us.length} 条，书签移动 ${r.moved} 条${r.missing?`，${r.missing} 条没收藏`:""}`:`已归档 ${us.length} 条，书签没有需要移动的`);
  };
  /* 进页面补做一次：以前下载归档、但书签还没归位的，自动整理 */
  if(!window._CLMK_TIDY){
   window._CLMK_TIDY=true;
   const us=(d.items||[]).filter(it=>it.downloaded).map(it=>it.url);
   if(us.length) setTimeout(()=>{ moveMarks(us); },800);
  }
  extVersion().then(v=>{
   checkExtVer(v);
   const t=Q("#mkTip");
   if(v&&t&&!/扩展 v/.test(t.textContent)) t.textContent+="（扩展 v"+v+"）";
   if(v&&v.localeCompare("1.4.1","en")<0) toast(`扩展还是 v${v}：归档挪书签要 1.4.1，去 edge://extensions 点「重新加载」`);
  });
  if(marks().length){ const w=Q("#mkWrap"); if(w)w.style.display=""; fillDirs(); renderMk(); }
 }

 /* 勾选 / 搜索 / 全选 / 批量下载 */
 const cks=()=>[...R().querySelectorAll(".clck")];
 const visRows=()=>[...R().querySelectorAll("table.cltab2 tbody tr")].filter(tr=>tr.querySelector(".clck")&&tr.style.display!=="none");
 const syncSel=()=>{
  const all=cks(), vis=visRows().map(tr=>tr.querySelector(".clck")).filter(c=>!c.disabled);
  const on=vis.filter(c=>c.checked);
  const box=$("#clAll");
  if(box){ box.checked=vis.length>0&&on.length===vis.length; box.indeterminate=on.length>0&&on.length<vis.length; box.disabled=!vis.length; }
  const n=all.filter(c=>c.checked).length;
  const s=$("#clSel"); if(s) s.textContent=n?`已选 ${n} 条`:"未选";
  const b=$("#clDlSel"); if(b) b.disabled=!n;
 };
 const applyQ=()=>{
  const q=(($("#clQ")||{}).value||"").trim().toLowerCase();
  let n=0;
  [...R().querySelectorAll("table.cltab2 tbody tr")].forEach(tr=>{
   if(!tr.querySelector(".clck")) return;
   const hit=!q||tr.innerText.toLowerCase().includes(q);
   tr.style.display=hit?"":"none";
   const c=tr.querySelector(".clck");
   if(!hit&&c) c.checked=false;
   if(hit) n++;
  });
  const cnt=$("#clCnt"); if(cnt) cnt.textContent=`显示 ${n} / ${items.length}`;
  syncSel();
 };
 const q=$("#clQ");
 if(q) q.oninput=()=>{ window._CLQ=q.value; applyQ(); };
 const allBox=$("#clAll");
 if(allBox) allBox.onchange=()=>{
  const on=allBox.checked;
  visRows().forEach(tr=>{ const c=tr.querySelector(".clck"); if(c&&!c.disabled) c.checked=on; });
  syncSel();
 };
 cks().forEach(c=>c.onchange=syncSel);
 const btnDl=$("#clDlSel");
 if(btnDl) btnDl.onclick=async()=>{
  const ticked=cks().filter(c=>c.checked&&!c.disabled);
  const us=ticked.map(c=>c.dataset.u);
  if(!us.length){
   
   return toast("先勾选要下载的文档");
  }
  
  btnDl.disabled=true; btnDl.textContent="提交中…";
  let ok=0;
  for(const u of us){ try{ await api("/api/links/download",{method:"POST",body:JSON.stringify({url:u})}); ok++; }catch(e){} }
  btnDl.textContent=`⬇ 下载选中`;
  toast(ok?`已提交 ${ok} 条，下载完自动移入「已归档」`:"提交失败，看下服务端日志");
  dlPoll();
  let n=0;
  const t=setInterval(async()=>{
   n++;
   try{
    const r=await api("/api/links"); const its=r.items||[];
    const norm=s=>String(s||"").replace(/\/$/,"");
    const done=us.every(u=>{ const h=its.find(x=>norm(x.url)===norm(u)); return h&&h.downloaded; });
    if(done){
     clearInterval(t);
     await api("/api/links/archive",{method:"POST",body:JSON.stringify({urls:us,on:true})});
     toast(`${us.length} 条下载完成，已移入「已归档」`);
     moveMarks(us);
     reload();
    }else if(n>90){ clearInterval(t); toast("部分仍在后台下载，稍后点「刷新」可见"); reload(); }
   }catch(e){ clearInterval(t); reload(); }
  },4000);
 };
 applyQ();
 cks().forEach(c=>{ if(c.disabled) c.checked=false; });
 syncSel();
 R().querySelectorAll("button[data-cp]").forEach(b=>b.onclick=async()=>{
  try{await navigator.clipboard.writeText(b.dataset.cp);toast("安装命令已复制")}catch(e){toast("复制失败，请手动选中命令")}});
 R().querySelectorAll("button[data-dl]").forEach(b=>b.onclick=async()=>{
  const u=b.dataset.dl; b.disabled=true; b.textContent="下载中…";
  try{
   await api("/api/links/download",{method:"POST",body:JSON.stringify({url:u})});
   toast("已开始下载，完成后自动移入「已归档」");
   dlPoll();
   let n=0;
   const t=setInterval(async()=>{
    n++;
    try{
     const r=await api("/api/links");
     const hit=(r.items||[]).find(x=>String(x.url).replace(/\/$/,"")===String(u).replace(/\/$/,""));
     if(hit&&hit.downloaded){
      clearInterval(t);
      await api("/api/links/archive",{method:"POST",body:JSON.stringify({urls:[u],on:true})});
      toast("下载完成，已移入「已归档」");
      moveMarks([u]);
      reload();
     }else if(n>45){clearInterval(t); toast("仍在后台下载，稍后刷新可见"); reload();}
    }catch(e){clearInterval(t); reload();}
   },4000);
  }catch(e){toast(e.message); b.disabled=false; b.textContent="下载";}
 });
 R().querySelectorAll("button[data-arch]").forEach(b=>b.onclick=async()=>{
  try{await api("/api/links/archive",{method:"POST",body:JSON.stringify({urls:[b.dataset.arch],on:true})});
   toast("已移入已归档");moveMarks([b.dataset.arch]);reload()}catch(e){toast(e.message)}});
 R().querySelectorAll("button[data-unarch]").forEach(b=>b.onclick=async()=>{
  try{await api("/api/links/archive",{method:"POST",body:JSON.stringify({urls:[b.dataset.unarch],on:false})});
   toast("已移回待处理");window._CLSHOW="pending";reload()}catch(e){toast(e.message)}});
 R().querySelectorAll("button[data-del]").forEach(b=>b.onclick=async()=>{
  if(!confirm("从清单里删除这条？\n\n"+b.dataset.del))return;
  try{await api("/api/links/delete",{method:"POST",body:JSON.stringify({urls:[b.dataset.del]})});
   toast("已删除");reload()}catch(e){toast(e.message)}});
}

/* 从文件管理器跳到「文档」页签并打开某篇 md */
function openInDocs(path){
 CTAB="docs";GRPUI.tab="docs";saveGrp();TAB="content";nav();render();
 let n=0;
 const t=setInterval(()=>{
  const el=[...document.querySelectorAll("#view #list div[data-p]")].find(d=>d.dataset.p===path);
  if(el){clearInterval(t);el.click();return}
  if(++n>25)clearInterval(t);
 },150);
}

render();
/* 刷新/重开面板：如果后台还有下载任务，自动切到下载页并把日志、进度接回来 */
(async()=>{
 try{
  const [wx,wa]=await Promise.all([api("/api/wechat/status"),api("/api/wechat/album/status")]);
  if(dlBusy(wx)||dlBusy(wa)){
   if(TAB==="content"&&CTAB==="wx"){vImport("wx")}
   else{CTAB="wx";GRPUI.tab="wx";saveGrp();goTab("content")}
   toast("检测到后台正在下载，已恢复到任务页");
  }
 }catch(e){}
})();
