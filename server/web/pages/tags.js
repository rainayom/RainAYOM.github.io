// @page key=tags title=标签 icon=🏷 order=30 group=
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

kbRegister({key:"tags",render:vTags});
