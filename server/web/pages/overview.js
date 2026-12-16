// @page key=overview title=运行监控 icon=📊 order=10 group=
/* ---------------- 概览（唯一带刷新/自动刷新的页面） ---------------- */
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
function drawChart(host,series,opt){
 if(!host)return;opt=opt||{};
 const acc=getComputedStyle(document.body).getPropertyValue("--acc").trim()||"#4f8cff";
 series=(series||[]).filter(s=>s&&s.pts&&s.pts.length);
 /* 7 天 × 每分钟 ≈ 1 万点，直接画路径既慢又占内存：抽稀到 400 点再画 */
 const MAXP=400;
 series=series.map(se=>{
  if(se.pts.length<=MAXP)return se;
  const step=se.pts.length/MAXP,out=[];
  for(let i=0;i<MAXP;i++)out.push(se.pts[Math.floor(i*step)]);
  out.push(se.pts[se.pts.length-1]);
  return Object.assign({},se,{pts:out,raw:se.pts.length});
 });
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
/* ---------------- 全屏弹层：检查结果 / 服务全量列表 / 资源明细 ---------------- */
function ovFull(title,bodyHTML,foot){
 let el=$("#ovFullPage");
 if(!el){
   el=document.createElement("div");el.id="ovFullPage";document.body.appendChild(el);
   // 统一：点全屏窗口外的空白（遮罩本身）直接关闭；点框内不关
   el.addEventListener("click",ev=>{if(ev.target===el)ovFullClose();});
 }
 el.innerHTML=`<div class="ovf-box">
   <div class="spread ovf-head"><h3 style="margin:0">${title}</h3>
    <button class="btn mini" id="ovfX">✕ 关闭</button></div>
   <div class="ovf-body">${bodyHTML}</div>
   ${foot?`<div class="ovf-foot">${foot}</div>`:""}</div>`;
 el.classList.add("show");
 const x=$("#ovfX");if(x)x.onclick=ovFullClose;
 return el;
}
function ovFullClose(){const el=$("#ovFullPage");if(el)el.classList.remove("show");}
document.addEventListener("keydown",e=>{if(e.key==="Escape")ovFullClose()});
/* 右上角问题提示：只列异常单元，点一下直接开对应全屏窗口 */
function ovAlerts(list){
 let box=$("#ovAlert");
 if(!box){box=document.createElement("div");box.id="ovAlert";document.body.appendChild(box);}
 if(!list||!list.length){box.classList.remove("show");box.innerHTML="";return}
 box.innerHTML=`<div class="ova-t"><b>⚠ ${list.length} 个单元异常</b>
   <span class="muted">点一项看详情</span></div>`+
  list.map(s=>`<div class="ova-i" data-u="${esc(s.name)}">
    <span class="dot bad"></span><b>${esc(svcName(s.name))}</b>
    <span class="muted">${esc(s.name)}</span></div>`).join("");
 box.classList.add("show");
 box.querySelectorAll(".ova-i").forEach(it=>it.onclick=()=>{OV_BACK=null;chkAndShow(it.dataset.u,true)});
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

/* 先把版式画出来（KPI 卡 / 图表框 / 服务条都在），数据到了再往里填 —— 不让用户对着白屏等 */
function vOverviewSkeleton(){
 const linkHtml=(CFG.links||[]).map(l=>`<a class="btn" href="${esc(l.url)}" target="_blank" rel="noopener">${linkIcon(l.url,l.label)}${esc(l.label)}</a>`).join("");
 return `<div class="row" style="margin-bottom:10px">${linkHtml}<span style="flex:1"></span>
  <span class="muted"><span class="spin" style="vertical-align:-2px"></span> 正在读取服务器状态…</span></div>
 <div class="grid">
  ${`<div class="card"><h3>&nbsp;</h3><div class="kpi skl w55"></div><div class="muted skl w70" style="margin-top:8px"></div></div>`.repeat(4)}
 </div>
 <div class="card" style="margin-top:12px">
  <div class="skl w40" style="height:14px;margin-bottom:12px"></div>
  <div class="skl" style="height:150px;border-radius:8px"></div>
 </div>`;
}

/* 异常单元：服务/定时器检查失败 + systemd failed 列表（去重） */
function badUnits(d){
 const out=[],seen=new Set();
 (d.services||[]).forEach(s=>{
  seen.add(s.name);
  const c=CHK_CACHE[s.name];
  if(!(c?c.ok:s.ok))out.push({name:s.name});
 });
 (d.failed_units||[]).forEach(n=>{if(!seen.has(n)){seen.add(n);out.push({name:n})}});
 return out;
}
/* ---- 单元检查结果缓存：自动刷新只刷接口数据，不把已有检查结果冲掉 ---- */
const CHK_CACHE={};
/* 单元详情的返回栈：从全屏总表进入时记 {kind}，详情页显示“返回整体列表” */
let OV_BACK=null;
function chkText(s){return (CHK_CACHE[s]&&CHK_CACHE[s].at)?"上次 "+CHK_CACHE[s].at:"未检查"}
function unitOK(r){return !!(r&&r.ok)}
/* 行内只留一眼能认的短标识：中文名之外补一个去前缀/后缀的 unit 短名，重复就不显示 */
const unitShort=n=>n.replace(/^mkdocs-/,"").replace(/\.(service|timer)$/,"");
function rowBad(s,failed){
 const c=CHK_CACHE[s.name];
 if(c)return !c.ok;
 return !s.ok||(failed&&failed.has(s.name));
}
function chkUnitRowHTML(s,kind,failed){
 const c=CHK_CACHE[s.name];
 const ok=!rowBad(s,failed);
 const label=svcName(s.name);
 const short=unitShort(s.name);
 const showCode=short&&short!==label;
 return `<div class="urow ${ok?"":"bad"}" data-u="${esc(s.name)}" data-kind="${kind}" title="${esc(s.name)}">
   <span class="dot ${ok?"ok":"bad"}"></span>
   <span class="u-name"><b>${esc(label)}</b>${showCode?`<code>${esc(short)}</code>`:""}
    <span class="tg ${ok?"ok":"bad"}">${esc(c?c.short:(s.ok?(kind==="tmr"?"定时运行":"运行正常"):"异常"))}</span></span>
   <span class="u-res muted">${c?esc(c.at||""):""}</span>
   <button class="btn mini u-chk">检查</button></div>`;
}
function unitListHTML(list,kind,failed){
 if(!list.length)return `<div class="muted" style="padding:8px">没有${kind==="tmr"?"定时器":"常驻服务"}</div>`;
 /* 有问题的（含 systemd 已标记 failed、还没手动检查过的）排最前面，一眼看到 */
 const bad=list.filter(s=>rowBad(s,failed));
 const good=list.filter(s=>!rowBad(s,failed));
 return bad.concat(good).map(s=>chkUnitRowHTML(s,kind,failed)).join("");
}
/* 单个单元：跑检查 → 写缓存 → 打开全屏结果窗口 */
async function chkAndShow(name,autoOpen){
 const btn=document.querySelector(`.urow[data-u="${CSS.escape(name)}"] .u-chk`);
 if(btn){btn.disabled=true;btn.textContent="检查中…"}
 let r=null,err="";
 try{r=await api("/api/unit/check",{method:"POST",body:JSON.stringify({name})})}
 catch(e){err=e.message}
 if(btn){btn.disabled=false;btn.textContent="检查"}
 const at=new Date().toLocaleTimeString("zh-CN",{hour12:false});
 if(r){
  CHK_CACHE[name]={ok:!!r.ok,text:r.text||"",detail:r.detail||"",log:r.log||[],at,
                   short:r.ok?(r.type==="timer"?"定时运行":"运行正常"):"异常"};
 }else{
  CHK_CACHE[name]={ok:false,text:"检查失败",detail:err,log:[],at,short:"异常"};
 }
 const row=document.querySelector(`.urow[data-u="${CSS.escape(name)}"]`);
 if(row){
  const c=CHK_CACHE[name];
  row.classList.toggle("bad",!c.ok);
  row.querySelector(".dot").className="dot "+(c.ok?"ok":"bad");
  const tg=row.querySelector(".tg");tg.className="tg "+(c.ok?"ok":"bad");tg.textContent=c.short;
  row.querySelector(".u-res").textContent=c.at;
 }
 if(autoOpen!==false)showUnitFull(name);
 return CHK_CACHE[name];
}
function showUnitFull(name){
 const c=CHK_CACHE[name]||{ok:false,text:"还没检查",detail:"",log:[],at:""};
 const ok=c.ok?"ok":"bad";
 ovFull(`<span class="dot ${ok}"></span> ${esc(svcName(name))}`,
  `<div class="ovf-kv"><span>单元</span><code>${esc(name)}</code></div>
   <div class="ovf-kv"><span>结论</span><b class="${ok==="ok"?"lg-ok":"lg-err"}">${c.ok?"✔ ":"✘ "}${esc(c.text||"")}</b></div>
   <div class="ovf-kv"><span>详情</span><span>${esc(c.detail||"-")}</span></div>
   <div class="ovf-kv"><span>检查时间</span><span>${esc(c.at||"-")}</span></div>
   <div class="ovf-sub">最近日志（journalctl / systemctl show）</div>
   <pre class="log" style="max-height:none">${kbLogHTML(c.log&&c.log.length?c.log:"（无日志）")}</pre>`,
  `${OV_BACK?`<button class="btn pri" id="ovfBack">← 返回整体${OV_BACK.kind==="tmr"?"定时器":"服务"}窗口</button>`:""}
   <button class="btn" id="ovfRechk">重新检查</button>
   <button class="btn mini" id="ovfChkAll">全部检查一遍</button>`);
 const bk=$("#ovfBack");
 if(bk)bk.onclick=()=>showUnitsFull(OV_BACK.kind,window._ovLastData||{});
 const rb=$("#ovfRechk");
 if(rb)rb.onclick=async()=>{rb.disabled=true;rb.textContent="检查中…";await chkAndShow(name);rb.disabled=false;rb.textContent="重新检查"};
 const ab=$("#ovfChkAll");
 if(ab)ab.onclick=()=>chkAllUnits();
}
async function chkAllUnits(){
 const rows=[...document.querySelectorAll(".urow")];
 for(const row of rows){await chkAndShow(row.dataset.u,false)}
 /* 全部跑完才按「异常在前」重排一次，并把滚动位置还原到原来的地方 */
 resortLists();
 const bad=rows.filter(r=>{const c=CHK_CACHE[r.dataset.u];return c&&!c.ok});
 if(bad.length){toast(`有 ${bad.length} 个单元异常，已排到最前，点开可看详情`);showUnitFull(bad[0].dataset.u)}
 else banner("ok","全部单元检查正常");
}
/* ---- 列表就地更新 / 重排：自动刷新不再把列表整体重写 ---- */
function bindUnitChk(root){
 (root||document).querySelectorAll(".urow .u-chk").forEach(b=>{
  b.onclick=()=>{OV_BACK=null;chkAndShow(b.closest(".urow").dataset.u)};
 });
}
function paintRow(row,s,kind,failed){
 const c=CHK_CACHE[s.name];
 const ok=c?c.ok:!rowBad(s,failed);
 row.classList.toggle("bad",!ok);
 const dot=row.querySelector(".dot");if(dot)dot.className="dot "+(ok?"ok":"bad");
 const tg=row.querySelector(".tg");
 if(tg){tg.className="tg "+(ok?"ok":"bad");
        tg.textContent=c?c.short:(s.ok?(kind==="tmr"?"定时运行":"运行正常"):"异常")}
 const res=row.querySelector(".u-res");if(res)res.textContent=c?(c.at||""):"";
}
function patchList(id,list,kind,failed){
 const box=document.getElementById(id);if(!box)return;
 const rows=[...box.querySelectorAll(".urow")];
 if(rows.map(r=>r.dataset.u).join("|")!==list.map(s=>s.name).join("|")){
  /* 单元增删了才整块重绘；滚动位置照旧 */
  const top=box.scrollTop;
  box.innerHTML=unitListHTML(list,kind,failed);
  box.scrollTop=top;bindUnitChk(box);
  return;
 }
 const byName=new Map(rows.map(r=>[r.dataset.u,r]));
 list.forEach(s=>{const r=byName.get(s.name);if(r)paintRow(r,s,kind,failed)});
}
function resortLists(){
 const d=window._ovLastData||{};if(!d.services)return;
 const failed=new Set(d.failed_units||[]);
 [["listSvc",d.services.filter(s=>!s.name.endsWith(".timer")),"svc"],
  ["listTmr",d.services.filter(s=>s.name.endsWith(".timer")),"tmr"]].forEach(([id,list,kind])=>{
  const box=document.getElementById(id);if(!box)return;
  const top=box.scrollTop;
  box.innerHTML=unitListHTML(list,kind,failed);
  box.scrollTop=top;bindUnitChk(box);
 });
}

/* 资源明细：CPU / 内存 / 磁盘 / 进程 / 异常单元，分组全屏 */
function showResFull(d){
 const h=d.host||{};
 const cores=h.cpu_per_core||[];
 const coreBars=cores.length?`<div class="core-grid">${cores.map((v,i)=>
   `<div class="core-i"><span>核${i}</span><i class="bar"><i style="width:${Math.min(100,v)}%"></i></i><b>${v.toFixed(0)}%</b></div>`).join("")}</div>`:"";
 const kv=(k,v)=>`<div class="ovf-kv"><span>${k}</span><b>${esc(v==null||v===""?"-":String(v))}</b></div>`;
 const mb=v=>(v||0)/1048576;
 const disks=(h.disks||[]).map(x=>`<tr><td><code>${esc(x.mount)}</code></td><td>${esc(x.fstype)}</td>
   <td>${fmtB(x.total)}</td><td>${fmtB(x.used)}</td><td>${fmtB(x.avail)}</td>
   <td class="${x.pct>=90?"lg-err":(x.pct>=75?"lg-warn":"")}">${x.pct}%</td><td>${x.inode_pct}%</td></tr>`).join("");
 const procs=(h.top||[]).map(p=>`<tr><td>${p.pid}</td><td>${esc(p.user)}</td>
   <td class="${p.cpu>=80?"lg-err":""}">${p.cpu.toFixed(1)}%</td><td>${p.mem.toFixed(1)}%</td>
   <td>${fmtB(p.rss)}</td><td><code>${esc(p.cmd)}</code></td></tr>`).join("");
 const fr=(d.failed_res||[]).map(x=>{
   const cpuS=x.CPUUsageNSec?((x.CPUUsageNSec/1e9)/Math.max(1,(h.uptime_sec||1))*100):null;
   return `<tr><td><b>${esc(svcName(x.unit||""))}</b><br><code>${esc(x.unit||"")}</code></td>
    <td>${esc(x.ActiveState||"-")}/${esc(x.SubState||"-")}</td><td>${esc(x.Result||"-")}</td>
    <td>${x.NRestarts==null?"-":x.NRestarts}</td><td>${x.MainPID||0}</td>
    <td>${x.proc_threads||"-"}</td><td>${x.proc_vmrss?esc(x.proc_vmrss):"-"}</td>
    <td>${x.CPUUsageNSec?((x.CPUUsageNSec/1e9).toFixed(1)+"s 累计"):"-"}</td>
    <td><code>${esc(x.proc_cmd||"-")}</code></td></tr>`}).join("");
 ovFull("📊 资源明细 · "+esc(h.ip||"")+(h.host?" · "+esc(h.host):""),`
  <div class="ovf-grp"><h4>CPU</h4><div class="ovf-kvs">
   ${kv("型号",h.cpu_model)}${kv("物理核 / 线程",`${h.cpu_cores||"-"} 核 / ${h.cpu_threads||"-"} 线程`)}
   ${kv("当前频率",h.cpu_mhz?h.cpu_mhz+" MHz":"-")}${kv("最高频率",h.cpu_max_mhz?h.cpu_max_mhz+" MHz":"未上报")}
   ${kv("使用率",(h.cpu==null?"-":h.cpu+"%"))}${kv("负载 1/5/15",`${h.load1??"-"} / ${h.load5??"-"} / ${h.load15??"-"}`)}
  </div>${coreBars}</div>
  <div class="ovf-grp"><h4>内存 / 交换</h4><div class="ovf-kvs">
   ${kv("总内存",fmtB(h.mem_total))}${kv("已用",fmtB(h.mem_used)+"（"+(h.mem_pct||0)+"%）")}
   ${kv("可用",fmtB(h.mem_avail))}${kv("缓存 Cached",fmtB(h.mem_cached))}
   ${kv("缓冲 Buffers",fmtB(h.mem_buffers))}${kv("Swap",fmtB(h.swap_used)+" / "+fmtB(h.swap_total)+"（"+(h.swap_pct||0)+"%）")}
  </div></div>
  <div class="ovf-grp"><h4>磁盘 / inode</h4>
   <table class="ovf-tb"><thead><tr><th>挂载点</th><th>类型</th><th>总量</th><th>已用</th><th>可用</th><th>使用率</th><th>inode</th></tr></thead>
    <tbody>${disks||'<tr><td colspan="7" class="muted">无</td></tr>'}</tbody></table></div>
  <div class="ovf-grp"><h4>占用最高的进程（CPU）</h4>
   <table class="ovf-tb"><thead><tr><th>PID</th><th>用户</th><th>CPU</th><th>内存</th><th>RSS</th><th>命令</th></tr></thead>
    <tbody>${procs||'<tr><td colspan="6" class="muted">无</td></tr>'}</tbody></table></div>
  <div class="ovf-grp"><h4>异常单元资源（服务 / 定时器失败时的现场）</h4>
   <table class="ovf-tb"><thead><tr><th>单元</th><th>状态</th><th>Result</th><th>重启</th><th>主PID</th><th>线程</th><th>RSS</th><th>累计CPU</th><th>命令</th></tr></thead>
    <tbody>${fr||'<tr><td colspan="9" class="muted">当前没有异常单元 👍</td></tr>'}</tbody></table></div>`);
}
/* 服务/定时器全量列表（全屏） */
function showUnitsFull(kind,d){
 const list=(d.services||[]).filter(s=>kind==="tmr"?s.name.endsWith(".timer"):!s.name.endsWith(".timer"));
 const bad=list.filter(s=>CHK_CACHE[s.name]?!CHK_CACHE[s.name].ok:!s.ok);
 const good=list.filter(s=>!(CHK_CACHE[s.name]?!CHK_CACHE[s.name].ok:!s.ok));
 const rows=bad.concat(good).map(s=>{
  const c=CHK_CACHE[s.name],ok=c?c.ok:s.ok;
  return `<tr class="${ok?"":"bad-row"}">
   <td><span class="dot ${ok?"ok":"bad"}"></span></td>
   <td><b>${esc(svcName(s.name))}</b></td>
   <td><code>${esc(s.name)}</code></td>
   <td><span class="tg ${ok?"ok":"bad"}">${esc(c?c.short:(s.ok?(kind==="tmr"?"定时运行":"运行正常"):"异常"))}</span></td>
   <td class="muted">${esc(c?c.at:"")}</td>
   <td><button class="btn mini uf-chk" data-u="${esc(s.name)}">检查</button></td></tr>`}).join("");
 ovFull(`${kind==="tmr"?"⏱ 定时器任务":"⚙️ 常驻服务"} · 全部 ${list.length} 个`,
  `<div class="muted" style="margin-bottom:8px">${bad.length?`<b class="lg-err">${bad.length} 个异常</b>（排在最前），`:"全部正常，"}点任意「检查」在本窗口看结果。</div>
   <table class="ovf-tb"><thead><tr><th></th><th>名称</th><th>单元</th><th>状态</th><th>上次检查</th><th></th></tr></thead>
    <tbody>${rows||'<tr><td colspan="6" class="muted">无</td></tr>'}</tbody></table>`,
  `<button class="btn mini" id="ovfAllChk">全部检查一遍</button>`);
 document.querySelectorAll(".uf-chk").forEach(b=>b.onclick=()=>{OV_BACK={kind};chkAndShow(b.dataset.u)});
 const all=$("#ovfAllChk");
 if(all)all.onclick=async()=>{
  OV_BACK={kind};
  all.disabled=true;
  for(const s of list){await chkAndShow(s.name,false)}
  all.disabled=false;showUnitsFull(kind,window._ovLastData||d);
 };
}

/* 数据落位：全量重绘（切换页面/手动刷新） */
function renderOv(d,h,ex){
 const P=(h&&h.points)||[];
 const GAP=(h&&h.gap)||60;
 const H0=d.host||{};
 const push=d.git.ahead==="0"&&d.git.changed===0;
 const okCnt=d.services.filter(s=>s.ok).length;
 const cpu=H0.cpu==null?"-":H0.cpu.toFixed(0)+"%";
 const memp=(H0.mem_pct||0).toFixed(0);
 const svcList=d.services.filter(s=>!s.name.endsWith(".timer"));
 const tmrList=d.services.filter(s=>s.name.endsWith(".timer"));
 const okSvc=svcList.filter(s=>s.ok).length, okTmr=tmrList.filter(s=>s.ok).length;
 const FAILED=new Set(d.failed_units||[]);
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
  <div class="card"><h3>文档总数</h3><div class="kpi" id="ovDocs">${d.docs.files}</div><div class="muted" id="ovDocsSub">约 ${(d.docs.words/10000).toFixed(1)} 万字 · 最近更新 ${esc(d.docs.newest)}<br>不含待归档（待归档在「存储」页单独算）</div></div>
  <div class="card"><h3>推送状态</h3><div class="kpi" id="ovPush" style="color:${push?"var(--ok)":"var(--warn)"}">${push?"已同步":"待推送"}</div>
    <div class="muted" id="ovPushSub">本地改动 ${d.git.changed} 个 · 领先 ${esc(d.git.ahead)} / 落后 ${esc(d.git.behind)}</div></div>
  <div class="card"><h3>自动发布</h3><div class="kpi" id="ovPub">${esc(d.autopush.last_run||"-")}</div>
    <div class="muted" id="ovPubSub">下次 ${esc(d.autopush.timer_next)}</div></div>
  <div class="card"><h3>当前版本</h3><div class="kpi" id="ovVer">${esc(d.git.tag||"-")}</div>
    <div class="muted" id="ovVerSub">mike：${esc((d.mike||[]).join(" · ")||"-")}</div></div>
 </div>`)}
 ${foldS("host","服务器状态",`<div class="card">
  <div class="spread"><h3 style="margin:0" id="ovHostHead">${esc(H0.ip||"-")}${H0.host?" · "+esc(H0.host):""}</h3>
   <span class="row" style="gap:8px"><span class="muted" id="ovHostUp">已运行 ${esc(H0.uptime||"-")} · 负载 ${esc(H0.load1??"-")} / ${esc(H0.load5??"-")} / ${esc(H0.load15??"-")}</span>
    <button class="btn mini" id="resDetail">📊 明细</button></span></div>
  <div class="metrics">
   <div class="m"><b>CPU 使用率</b><span id="mCpu">${cpu}</span><i class="bar">${bar(H0.cpu||0)}</i></div>
   <div class="m"><b>内存</b><span id="mMem">${memp}%</span><em id="mMemTxt">${fmtB(H0.mem_used||0)} / ${fmtB(H0.mem_total||0)}</em><i class="bar">${bar(H0.mem_pct||0)}</i></div>
   <div class="m"><b>磁盘 ${esc(d.disk.mount||"")}</b><span id="mDisk">${esc(d.disk.pct||"-")}</span><em id="mDiskTxt">剩 ${esc(d.disk.avail||"-")}</em><i class="bar">${bar(parseFloat(d.disk.pct)||0)}</i></div>
   <div class="m"><b>服务</b><span id="mSvc">${okCnt}/${d.services.length}</span><em>在线单元</em><i class="bar">${bar(okCnt/d.services.length*100)}</i></div>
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
    <span class="muted" id="cSvcTxt">服务 ${okSvc}/${svcList.length} · 定时器 ${okTmr}/${tmrList.length}</span></div>
   <div class="chart" id="cSvc"></div>
   ${d.failed_units.length?`<div class="muted" style="margin-top:8px;color:#d14343">失败单元：${esc(d.failed_units.join(", "))}</div>`:""}
  </div>
  <div class="card">${zoomBtn}
   <div class="spread" style="padding-right:34px"><h3 style="margin:0">资源占用趋势</h3>
    <span class="row" style="gap:8px"><span class="muted">${esc(H0.ip||"-")} · CPU ${cpu} · 内存 ${memp}%</span></span></div>
   <div class="chart" id="cRes"></div>
   <div class="muted" style="margin-top:6px">CPU 线程 ${H0.cpu_threads??"-"} · 频率 ${H0.cpu_mhz?H0.cpu_mhz+" MHz":"-"} · 负载 ${H0.load1??"-"}</div>
  </div>
  <div class="card">${zoomBtn}
   <div class="spread" style="padding-right:34px"><h3 style="margin:0">文档占用趋势</h3>
    <span class="muted">${d.docs.files} 篇 · 图 ${d.docs.images||0} 张 · 共 ${fmtB(d.docs.bytes||0)}</span></div>
   <div class="chart" id="cDoc"></div>
   <div class="muted" style="margin-top:6px">整体 ${fmtB(d.docs.bytes||0)} = 正文 ${fmtB(d.docs.md_bytes||0)} + 引用图片 ${fmtB(d.docs.img_bytes||0)}（不含待归档)；${GAP} 秒一点，滚动保留 7 天</div>
  </div>
  ${(CFG.custom&&CFG.custom.length)?`<div class="card">${zoomBtn}
   <div class="spread" style="padding-right:34px"><h3 style="margin:0">自定义指标</h3>
    <span class="muted">${CFG.custom.length} 条 · 在设置里改</span></div>
   <div class="chart" id="cCus"></div>
   <div class="muted" style="margin-top:6px">数据源与单位换算在「⚙ 设置 → 自定义指标」里配</div>
  </div>`:""}
 </div>`)}
 ${foldS("units","功能服务与定时任务",`<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(360px,1fr))">
  <div class="card" id="cardSvc"><div class="spread"><h3 style="margin:0">常驻服务</h3>
    <span class="row" style="gap:6px"><span class="muted" id="svcCnt">${okSvc}/${svcList.length} 运行正常</span>
     <button class="btn mini ufull" data-kind="svc" title="全屏列出全部服务与状态">⛶</button></span></div>
   <div class="ulist svc" id="listSvc">${unitListHTML(svcList,"svc",FAILED)}</div>
   <div class="row" style="margin-top:8px"><button class="btn mini" id="chkSvcAll">全部检查</button>
    <span class="muted">列表可滚动；点「检查」全屏看结果</span></div></div>
  <div class="card" id="cardTmr"><div class="spread"><h3 style="margin:0">定时器任务</h3>
    <span class="row" style="gap:6px"><span class="muted" id="tmrCnt">${okTmr}/${tmrList.length} 定时运行</span>
     <button class="btn mini ufull" data-kind="tmr" title="全屏列出全部定时器与状态">⛶</button></span></div>
   <div class="ulist tmr" id="listTmr">${unitListHTML(tmrList,"tmr",FAILED)}</div>
   <div class="row" style="margin-top:8px"><button class="btn mini" id="chkTmrAll">全部检查</button>
    <span class="muted">下次触发时间在日志里</span></div></div>
  <div class="card"><div class="spread"><h3 style="margin:0">🩺 全站自检</h3>
    <span class="row"><span class="muted" id="scAt">还没跑过</span>
     <button class="btn mini" id="scFull" title="全屏查看全部自检结果">⛶</button>
     <button class="btn mini" id="scRun">立即自检</button></span></div>
   <div class="muted" style="margin:6px 0">服务、定时器、hooks、导航与表格顺序、站点/面板 HTTP、GitHub 302、SMB 同步、主备镜像、备份新鲜度、磁盘 —— 每项都能点开看检查日志。</div>
   <div id="scBox" class="sc-grid"><div class="muted">点「立即自检」跑一遍</div></div></div>
 </div>`)}
 ${foldS("log","推送与日志",`<div class="card">${zoomBtn}
  <div class="spread" style="padding-right:34px"><h3 style="margin:0">最近提交与自动发布日志</h3>
   <span class="row" style="gap:8px"><span class="muted">HEAD ${esc(d.git.head)}</span>
    <button class="btn mini" id="btnPLog">历史推送日志</button></span></div>
  ${d.git.changed_files.length?`<div class="muted" style="margin-top:6px;word-break:break-all;overflow-wrap:anywhere;white-space:normal">改动：${esc(d.git.changed_files.slice(0,8).join("、"))}${d.git.changed>8?" …":""}</div>`:""}
  <pre class="log" style="margin-top:8px">${kbLogHTML(d.autopush.log||"")}</pre>
  <div class="row" style="margin-top:10px"><button class="btn pri" id="btnPush">立即推送发布</button>
   <span class="spin" id="pushSpin" style="display:none"></span>
   <span class="hint inline" id="pushTip">全量提交（含 server/）并构建发布，约 30 秒</span></div>
 </div>`)}`;
 wireOv(d,h,ex);
}

/* 事件绑定（只在全量渲染后做一次） */
function wireOv(d,h,ex){
 const P=(h&&h.points)||[];
 const H0=d.host||{};
 const svcList=d.services.filter(s=>!s.name.endsWith(".timer"));
 const tmrList=d.services.filter(s=>s.name.endsWith(".timer"));
 const okSvc=svcList.filter(s=>s.ok).length, okTmr=tmrList.filter(s=>s.ok).length;
 /* ---- 单元：检查 / 全屏 ---- */
 document.querySelectorAll(".urow .u-chk").forEach(b=>{
  b.onclick=()=>{OV_BACK=null;chkAndShow(b.closest(".urow").dataset.u)};
 });
 document.querySelectorAll(".ufull").forEach(b=>{
  b.onclick=()=>showUnitsFull(b.dataset.kind,d);
 });
 const bsa=$("#chkSvcAll"),bta=$("#chkTmrAll");
 if(bsa)bsa.onclick=()=>{OV_BACK=null;chkAllUnits()};
 if(bta)bta.onclick=()=>{OV_BACK=null;chkAllUnits()};
 const rd=$("#resDetail");
 if(rd)rd.onclick=()=>showResFull(window._ovLastData||d);
 const plb=$("#btnPLog");if(plb)plb.onclick=openPushLog;
 /* ---- 全站自检 ---- */
 const scRoot=$("#scBox"),scAt=$("#scAt");
 const renderSC=res=>{
  if(!res||!res.items||!res.items.length){scRoot.innerHTML='<div class="muted">还没跑过，点「立即自检」</div>';return}
  scAt.textContent=(res.at||"")+" · "+(res.passed??"")+"/"+(res.total??"");
  /* 异常项排最前；同为异常的按原顺序，恢复后自然回到原来位置（sort 稳定） */
  const scItems=(res.items||[]).slice().sort((a,b)=>(a.ok?1:0)-(b.ok?1:0));
  scRoot.innerHTML=scItems.map(it=>{
   const ok=it.ok?"ok":"bad";
   return `<div class="sc-item ${ok}"><div class="sc-h sc-open" data-k="${esc(it.key||"")}" title="点击全屏查看本项日志"><span class="dot ${ok}"></span>
     <b>${esc(it.label||it.key)}</b><span style="flex:1"></span>
     <span class="tg ${ok}">${it.ok?"正常":"异常"}</span></div>
    <div class="muted sc-d">${esc(it.detail||"")}</div>
    <details class="sc-log"><summary>检查日志</summary>
     <pre class="log" style="max-height:150px">${kbLogHTML((it.log&&it.log.length)?it.log:"（无）")}</pre></details></div>`}).join("");
  scRoot.querySelectorAll(".sc-open").forEach(h=>{
   h.onclick=()=>showSelfItem(h.dataset.k);
  });
  window._scData=res;
 };
 const findSC=key=>(window._scData&&window._scData.items||[]).find(x=>String(x.key)===String(key));
 function showSelfItem(key){
  const it=findSC(key);if(!it)return;
  ovFull(`🩺 ${esc(it.label||key)}`,
   `<div class="ovf-kv"><span>结论</span><b class="${it.ok?"lg-ok":"lg-err"}">${it.ok?"✔ 正常":"✘ 异常"}</b></div>
    <div class="ovf-kv"><span>详情</span><span>${esc(it.detail||"-")}</span></div>
    <div class="ovf-sub">检查日志</div>
    <pre class="log" style="max-height:none">${kbLogHTML((it.log&&it.log.length)?it.log:"（无）")}</pre>`,
   `<button class="btn mini" id="ovfScBack">← 返回全部自检</button>`);
  const b=$("#ovfScBack");if(b)b.onclick=()=>showSelfAll();
 }
 function showSelfAll(){
  const res=window._scData;if(!res||!res.items)return;
  const items=res.items.slice().sort((a,b)=>(a.ok?1:0)-(b.ok?1:0));
  ovFull(`🩺 全站自检 · ${esc(res.at||"")} · ${res.passed??0}/${res.total??0}`,
   items.map(it=>{const ok=it.ok?"ok":"bad";return `
    <div class="ovf-grp scf-open" data-k="${esc(it.key||"")}" style="cursor:pointer" title="点击只看这一项">
     <h4 style="display:flex;align-items:center;gap:8px"><span class="dot ${ok}"></span>
      ${esc(it.label||it.key)}<span class="tg ${ok}">${it.ok?"正常":"异常"}</span></h4>
     <div class="muted">${esc(it.detail||"")}</div>
     <pre class="log" style="max-height:220px">${kbLogHTML((it.log&&it.log.length)?it.log:"（无）")}</pre></div>`;}).join(""),
   `<button class="btn pri" id="ovfScRun">重新自检</button>`);
  document.querySelectorAll(".scf-open").forEach(g=>g.onclick=()=>showSelfItem(g.dataset.k));
  const rb=$("#ovfScRun");if(rb)rb.onclick=()=>{$("#scRun")&&$("#scRun").click();ovFullClose();};
 }
 const scf=$("#scFull");
 if(scf)scf.onclick=()=>{
  if(window._scData&&window._scData.items)showSelfAll();
  else{$("#scRun")&&$("#scRun").click();toast("自检结果生成后可点右上角 ⛶ 全屏查看");}
 };
 api("/api/selfcheck").then(renderSC).catch(()=>{});
 const scb=$("#scRun");
 if(scb)scb.onclick=async()=>{
  scb.disabled=true;scb.textContent="自检中…";
  try{const r=await api("/api/selfcheck",{method:"POST"});renderSC(r);
      toast(r.ok?"全站自检全部通过":`有 ${(r.total-r.passed)} 项异常，点开对应项看日志`)}
  catch(e){toast("自检失败："+e.message)}
  scb.disabled=false;scb.textContent="立即自检";
 };
 /* ---- 扩展连接 ---- */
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
 drawOvCharts(d,h);
}

/* 图表：服务/定时器/总共 三条 + 资源 + 文档 */
function drawOvCharts(d,h){
 const P=(h&&h.points)||[];
 const svcT=P.filter(p=>p.so!=null).map(p=>({t:p.t,v:p.so}));
 const tmrT=P.filter(p=>p.to!=null).map(p=>({t:p.t,v:p.to}));
 const tot=P.filter(p=>p.s!=null).map(p=>({t:p.t,v:p.s}));
 const svcS=[
  {name:"常驻服务在线",color:"#4f8cff",pts:svcT,fmt:v=>v.toFixed(0)+" 个"},
  {name:"定时器在线",color:"#f0a33a",pts:tmrT,fmt:v=>v.toFixed(0)+" 个"},
  {name:"总共在线",color:"#37b26e",pts:tot,fmt:v=>v.toFixed(0)+" 个"}
 ].filter(s=>s.pts.length);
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
}

/* 自动刷新：只改数字与列表，不动结构，检查结果与全屏窗口都不受影响 */
function patchOv(d,h,ex){
 const H0=d.host||{};
 const $id=id=>document.getElementById(id);
 const push=d.git.ahead==="0"&&d.git.changed===0;
 const okCnt=d.services.filter(s=>s.ok).length;
 const svcList=d.services.filter(s=>!s.name.endsWith(".timer"));
 const tmrList=d.services.filter(s=>s.name.endsWith(".timer"));
 const okSvc=svcList.filter(s=>s.ok).length, okTmr=tmrList.filter(s=>s.ok).length;
 const setT=(id,txt,color)=>{const e=$id(id);if(!e)return;e.textContent=txt;if(color)e.style.color=color};
 setT("ovDocs",d.docs.files);
 setT("ovPush",push?"已同步":"待推送",push?"var(--ok)":"var(--warn)");
 setT("ovPushSub",`本地改动 ${d.git.changed} 个 · 领先 ${d.git.ahead} / 落后 ${d.git.behind}`);
 setT("ovPub",d.autopush.last_run||"-");
 setT("ovPubSub","下次 "+(d.autopush.timer_next||"-"));
 setT("ovVer",d.git.tag||"-");
 setT("ovHostHead",(H0.ip||"-")+(H0.host?" · "+H0.host:""));
 setT("ovHostUp",`已运行 ${H0.uptime||"-"} · 负载 ${H0.load1??"-"} / ${H0.load5??"-"} / ${H0.load15??"-"}`);
 setT("mCpu",H0.cpu==null?"-":H0.cpu.toFixed(0)+"%");
 setT("mMem",(H0.mem_pct||0).toFixed(0)+"%");
 setT("mMemTxt",`${fmtB(H0.mem_used||0)} / ${fmtB(H0.mem_total||0)}`);
 setT("mDisk",d.disk.pct||"-");setT("mDiskTxt","剩 "+(d.disk.avail||"-"));
 setT("mSvc",`${okCnt}/${d.services.length}`);
 setT("svcCnt",`${okSvc}/${svcList.length} 运行正常`);
 setT("tmrCnt",`${okTmr}/${tmrList.length} 定时运行`);
 setT("cSvcTxt",`服务 ${okSvc}/${svcList.length} · 定时器 ${okTmr}/${tmrList.length}`);
 [["mMem",H0.mem_pct],["mCpu",H0.cpu]].forEach(()=>{});
 /* 就地刷新两个列表：只改状态点和标签，不重排、不重绘 —— 检查结果、滚动位置都不动 */
 try{
  const failed=new Set(d.failed_units||[]);
  patchList("listSvc",svcList,"svc",failed);
  patchList("listTmr",tmrList,"tmr",failed);
 }catch(e){}
 ovAlerts(badUnits(d));
 drawOvCharts(d,h);
}

async function vOverview(){
 const silent=!!window.SILENT;
 if(!silent)V().innerHTML=vOverviewSkeleton();
 let d,h,ex;
 try{
  const [rd,rh,re]=await Promise.all([
   api("/api/status"),
   api(histUrl()).catch(()=>null),
   api("/api/ext/info").catch(()=>null)]);
  d=rd;h=rh;ex=re;
 }
 catch(e){V().innerHTML=`<div class="card">加载失败：${esc(e.message)} <button class="btn" onclick="vOverview()">重试</button></div>`;return}
 if(TAB!=="overview")return;
 window._ovLastData=d;
 if(silent&&window._ovMounted){patchOv(d,h,ex);return}
 renderVAndWire(d,h,ex);
}
function renderVAndWire(d,h,ex){
 renderOv(d,h,ex);
 window._ovMounted=true;
 ovAlerts(badUnits(d));
}

kbRegister({key:"overview",render:vOverview});
