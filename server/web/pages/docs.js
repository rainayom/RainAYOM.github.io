// @page key=docs title=文档 icon=🗂 order=20 group=content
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
  $("#list").innerHTML=rows.map(r=>{const arc=r.path.startsWith("待归档/");
   return `<div data-p="${esc(r.path)}" title="${esc(r.path)}">${arc?'<span class="tagv">归档</span>':""}${esc(r.path)}<span class="muted"> · ${r.words}字</span></div>`}).join("")||'<div class="muted">无匹配</div>';
  $("#list").querySelectorAll("div[data-p]").forEach(el=>el.onclick=()=>open(el.dataset.p));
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

kbRegister({key:"docs",render:vDocs});
