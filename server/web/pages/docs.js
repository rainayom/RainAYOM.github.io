// @page key=docs title=文档 icon=🗂 order=20 group=content
/* ---------------- 文档 ---------------- */
async function vDocs(){
 V().innerHTML=`<div class="card"><div class="row"><input type="search" id="q" placeholder="搜索路径，如 kylin 或 05-mall">
 <span class="muted" style="font-size:12px">右键文档可调显示顺序</span>
 <button class="btn" id="bn">新建</button><span class="muted" id="cnt"></span></div></div>
 <div class="split" style="margin-top:12px"><div class="card list" id="list"></div>
 <div class="card"><div class="spread"><div class="muted" id="dp">未选择文件</div>
 <div class="row"><button class="btn" id="open">线上预览</button><button class="btn" id="save">保存</button><button class="btn danger" id="del">删除</button></div></div>
 <textarea id="ed" placeholder="从左侧选择文件…" style="margin-top:8px"></textarea>
 <div class="muted" id="meta" style="margin-top:6px"></div></div></div>`;
 const load=async()=>{if(!$("#list"))return;const q=$("#q").value.trim();const rows=await api("/api/docs?q="+encodeURIComponent(q));
  $("#cnt").textContent=`${rows.length} 篇`;
  $("#list").innerHTML=rows.map(r=>{const arc=r.path.startsWith("待归档/");
   return `<div data-p="${esc(r.path)}" title="${esc(r.path)}">${arc?'<span class="tagv">归档</span>':""}${esc(r.path)}<span class="muted"> · ${r.words}字</span></div>`}).join("")||'<div class="muted">无匹配</div>';
  $("#list").querySelectorAll("div[data-p]").forEach(el=>{el.onclick=()=>open(el.dataset.p);
   el.oncontextmenu=e=>{e.preventDefault();odMenuFor(el.dataset.p,e.clientX,e.clientY)};});
  $("#list").querySelectorAll("div[data-p]").forEach(el=>el.classList.toggle("on",el.dataset.p===CUR));};
 window._reloadDocs=load;
 const open=async p=>{CUR=p;const d=await api("/api/doc?path="+encodeURIComponent(p));
  const arc=p.startsWith("待归档/");
  $("#dp").innerHTML=esc(p)+(arc?' <span class="tagv">归档·不发布</span>':"");
  $("#open").textContent=arc?"本地阅读":"线上预览";
  $("#ed").value=d.content;$("#ed").disabled=false;window._saved=d.content;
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
 $("#open").onclick=()=>{if(!CUR)return toast("先选一个文件");
  if(CUR.startsWith("待归档/"))return openArchived(CUR);
  window.open(siteUrl(CUR),"_blank")};
 load();
}

/* ---------------- 显示顺序：右键菜单 + 目录顺序面板 ----------------
   顺序存在仓库根的 .kborders.json（kb-docorder 维护），左导航和右侧表格都按它排；
   面板里改完立刻重写 .pages 并触发一次站点重建。 */
function _odMenu(){
 let m=document.getElementById("odMenu");
 if(m)return m;
 m=document.createElement("div");m.id="odMenu";m.className="od-menu";
 document.body.appendChild(m);
 document.addEventListener("click",()=>{m.style.display="none"});
 document.addEventListener("scroll",()=>{m.style.display="none"},true);
 return m;
}
function _odShow(x,y,items){
 const m=_odMenu();
 m.innerHTML=items.map((it,i)=>`<div data-i="${i}" class="${it.dis?"dis":""}">${esc(it.t)}</div>`).join("");
 m.style.display="block";
 const w=190,h=items.length*30+10;
 m.style.left=Math.min(x,innerWidth-w-12)+"px";
 m.style.top=Math.min(y,innerHeight-h-12)+"px";
 m.onclick=async e=>{const d=e.target.closest("div[data-i]");if(!d)return;
  m.style.display="none";const it=items[+d.dataset.i];if(it&&!it.dis&&it.fn)it.fn();};
}
async function _odMove(p,action,target){
 try{
  const r=await api("/api/doc/order/move",{method:"POST",body:JSON.stringify({path:p,action,target:target||""})});
  toast("顺序已调整，站点约 1 分钟后重建完成");odDialog(p);
 }catch(e){toast("调整失败："+e.message)}
}
function odMenuFor(p,x,y){
 const other=d=>"dis";
 _odShow(x,y,[
  {t:"⬆ 上移一位",fn:()=>_odMove(p,"up")},
  {t:"⬇ 下移一位",fn:()=>_odMove(p,"down")},
  {t:"⇤ 移到最前",fn:()=>_odMove(p,"top")},
  {t:"⇥ 移到最后",fn:()=>_odMove(p,"bottom")},
  {t:"🎯 查看目录顺序 / 移到某篇前后…",fn:()=>odDialog(p)},
  {t:"↗ 打开线上页面",fn:()=>{if(p.startsWith("待归档/"))return openArchived(p);window.open(siteUrl(p),"_blank")}}
 ]);
}
async function odDialog(p){
 let info;
 try{info=await api("/api/doc/order?path="+encodeURIComponent(p))}catch(e){return toast("读取顺序失败："+e.message)}
 const dir=info.dir||"（根目录）",items=info.items||[],cur=info.name;
 const rowHtml=items.map((n,i)=>{
  const on=n===cur?" on":"";
  const isMd=n.endsWith(".md");
  return `<div class="od-row${on}" data-n="${esc(n)}" data-i="${i}">
   <span class="od-no">${String(i+1).padStart(2,"0")}</span>
   <span class="od-nm">${esc(n.replace(/\.md$/,""))}${isMd?"":"<span class='muted'> ·目录</span>"}</span>
   <span class="od-btns">
    <button class="btn mini" data-a="up" ${i===0?"disabled":""}>↑</button>
    <button class="btn mini" data-a="down" ${i===items.length-1?"disabled":""}>↓</button>
    <button class="btn mini" data-a="before" ${n===cur?"disabled":""}>移到这之前</button>
    <button class="btn mini" data-a="after" ${n===cur?"disabled":""}>之后</button>
   </span></div>`}).join("");
 let ov=document.getElementById("odDlg");
 if(!ov){ov=document.createElement("div");ov.id="odDlg";ov.className="od-ov";
  ov.innerHTML=`<div class="od-box card"><div class="spread"><h3 id="odTitle" style="margin:0"></h3>
   <span class="row"><span class="muted">改完自动重建站点</span><button class="btn" id="odClose">关闭</button></span></div>
   <div class="muted" id="odSub" style="margin:6px 0 8px"></div>
   <div class="od-list" id="odList"></div></div>`;
  document.body.appendChild(ov);
  ov.querySelector("#odClose").onclick=()=>ov.classList.remove("show");
  ov.addEventListener("click",e=>{if(e.target===ov)ov.classList.remove("show")});
 }
 ov.querySelector("#odTitle").textContent="目录顺序 · "+(dir===""?"（根目录）":dir);
 ov.querySelector("#odSub").textContent=`共 ${items.length} 项；顺序即站点左侧目录与右侧表格的顺序。当前：${cur}`;
 const list=ov.querySelector("#odList");
 list.innerHTML=rowHtml||'<div class="muted">空目录</div>';
 list.onclick=e=>{
  const b=e.target.closest("button[data-a]");if(!b)return;
  const row=b.closest(".od-row");
  const action=b.dataset.a,n=row.dataset.n;
  _odMove(p,action,n==="up"||n==="down"?"":n);
 };
 ov.classList.add("show");
}

kbRegister({key:"docs",render:vDocs});
