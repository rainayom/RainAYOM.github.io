// @page key=kb title=知识库 icon=📚 order=26 group=content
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

kbRegister({key:"kb",render:vKb});
