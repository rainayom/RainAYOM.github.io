// @page key=files title=文件 icon=📁 order=22 group=content
/* ---------------- 文件管理器：双栏跨知识库移动/复制/删除 ----------------
   左栏 = 当前 md 所在的知识库，右栏 = 目标知识库；勾选后点「发送」，或者直接把行拖到对面。
   路径统一用 docs 相对路径，和「文档」页签里的 rel 是同一套。 */
let FM={L:{kb:"",sub:""},R:{kb:"",sub:""},sel:{L:new Set(),R:new Set()}};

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

kbRegister({key:"files",render:vFiles});
