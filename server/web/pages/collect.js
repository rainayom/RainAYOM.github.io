// @page key=collect title=采集归档 icon=🗃 order=28 group=content
/* ---------------- 采集归档：链接排队 → 下载 → 归档收藏夹 ---------------- */
/* 扩展是否已装：靠 content.js 在 <html> 上打的标记判断 */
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

kbRegister({key:"collect",render:vCollect});
