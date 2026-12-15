// @page key=kbfiles title=文件备份 icon=🗄 order=2 group=backup
/* 区别：4 个 .tar.zst（前端站点/后端程序/正式文档/待归档），保留 5 份，每天打包并自动推 SMB，用于换机重建与异地留档 */
/* 知识库文件备份：前端/后端/文档/待归档 压缩包 + SMB 目标自动同步 */
function _kbMb(n){ return (n==null?"—":n+" MB"); }
async function vKbFiles(){
 const d=await api("/api/kbfiles");
 if(!(document.querySelector("#grpBody2")||document.querySelector("#view")))return;
 const KIND_NAME={frontend:"前端站点",docs:"知识库文档",archive:"待归档",backend:"后端程序与配置"};
 const snaps=(d.snapshots||[]).map(s=>{
   const packs=(s.packs||[]).map(p=>`<span title="${esc(p.desc||"")}">${esc(KIND_NAME[p.comp]||p.label||p.comp)} ${p.mb}MB</span>`).join(" · ")||"—";
   const src=(s.ip||s.host)?`${esc(s.ip||"")} <span class="muted">${esc(s.host||"")}${s.role?" · "+esc(s.role):""}</span>`:'<span class="muted">旧快照（无清单）</span>';
   return `<tr><td><b>${esc(s.ts)}</b></td><td>${src}</td><td>${s.mb} MB</td><td class="muted">${packs}</td>
    <td class="muted">${esc(s.md==null?"":s.md+" 篇正式")}${s.md_arc?" · "+esc(s.md_arc)+" 篇待归档":""}</td><td class="muted">${esc(s.at)}</td></tr>`;
 }).join("")||`<tr><td colspan="6" class="muted">还没有备份包</td></tr>`;
 const targets=(d.targets||[]).map(t=>{
   const st=t.ok===true?'<span class="ok">✔ 已同步</span>':t.ok===false?`<span class="bad">✘ 失败</span> <span class="muted">${esc(t.msg||"")}</span>`:'<span class="muted">待同步</span>';
   return `<tr><td>${esc(t.name||"")}</td><td class="muted">\\\\${esc(t.addr||"")}\\${esc(t.share||"")}\\${esc(t.dir||"kb")}</td>
    <td>${esc(t.user||"")} ${t.pass_set?'<span class="muted">· 口令已存</span>':'<span class="bad">· 无口令</span>'}</td>
    <td>${st}</td><td class="muted">${esc(t.last||"—")}${t.secs?" · "+t.secs+"s":""}</td>
    <td><button class="btn danger" data-kdel="${esc(t.id||"")}">删</button></td></tr>`;
 }).join("")||`<tr><td colspan="6" class="muted">还没有额外 SMB 目标（本机共享已直接落盘）</td></tr>`;
 const log=(d.log||[]).join("\n")||"（暂无日志）";
 const slog=(d.sync_log||[]).join("\n")||"（暂无日志）";
 V().innerHTML=`
 <div class="card"><div class="spread"><h3>知识库文件备份（压缩包）</h3>
  <div class="row"><button class="btn pri" id="kbBk">立即备份</button>
   <button class="btn" id="kbSy">立即同步到 SMB</button>
   <button class="btn" id="kbRef">刷新</button>
   <span class="muted">每天 03:45 打包 · 每 6 小时同步 · 保留 5 份</span></div></div>
  <div class="muted">本机共享：<code>\\\\192.168.7.40\\backup\\kb</code>（就是 <code>/srv/mkdocs/backup/kb</code>，Windows 里直接打开即可）。
   每个快照含 4 个压缩包：<b>前端站点</b>（site/ 静态页）、<b>知识库文档</b>（docs，不含待归档）、<b>待归档</b>（docs/待归档）、<b>后端程序与配置</b>（server 面板 + deploy 脚本 + tools + 编辑器 + mkdocs.yml）。快照里的 <code>source.json</code> 写明来源 IP、主机名与主备角色，同步到 SMB 时一起带过去。磁盘剩余 ${d.free_gb==null?"—":d.free_gb+" GB"}。</div>
  <table style="margin-top:10px"><thead><tr><th>快照</th><th>来源（IP / 主机）</th><th>合计</th><th>包明细（悬停看用途）</th><th>文档</th><th>时间</th></tr></thead><tbody>${snaps}</tbody></table>
  <div class="muted" style="margin-top:6px">最近一次同步：${esc((d.sync&&d.sync.at)||"—")} ${d.sync&&d.sync.snapshot?"（快照 "+esc(d.sync.snapshot)+"）":""}</div></div>

 <div class="card"><h3>额外 SMB 目标（只填地址、用户、密码即可）</h3>
  <div class="row" style="flex-wrap:wrap;gap:8px">
   <input id="tName" placeholder="名称（可空，默认用地址）" style="width:170px">
   <input id="tAddr" placeholder="地址 192.168.7.130" style="width:170px">
   <input id="tShare" placeholder="共享名 backup" value="backup" style="width:130px">
   <input id="tUser" placeholder="用户 mdftp" style="width:110px">
   <input id="tPass" type="password" placeholder="密码" style="width:130px">
   <input id="tDir" placeholder="子目录 kb" value="kb" style="width:100px">
   <button class="btn pri" id="tAdd">添加并同步</button></div>
  <table style="margin-top:10px"><thead><tr><th>名称</th><th>路径</th><th>用户</th><th>状态</th><th>上次</th><th></th></tr></thead><tbody>${targets}</tbody></table>
  <div class="muted" style="margin-top:6px">保存后立即触发一次同步；之后由 <code>kb-kb-sync.timer</code> 每 6 小时跟进。口令以 600 权限存在 <code>/srv/mkdocs/backup/admin/smb_targets.json</code>。</div></div>

 <div class="card"><h3>打包日志 tail -30（/var/log/kb-kb-backup.log）</h3>
  <pre class="log" style="max-height:240px;overflow:auto;white-space:pre-wrap">${kbLogHTML(log)}</pre>
  <h3 style="margin-top:10px">同步日志 tail -30（/var/log/kb-kb-sync.log）</h3>
  <pre class="log" style="max-height:240px;overflow:auto;white-space:pre-wrap">${kbLogHTML(slog)}</pre></div>`;

 $("#kbRef").onclick=()=>vKbFiles();
 $("#kbBk").onclick=async()=>{const b=$("#kbBk");b.disabled=true;b.textContent="打包中…（约 30 秒）";
  try{const r=await api("/api/kbfiles/backup",{method:"POST",body:"{}"});
   toast(r.ok?`已生成快照 ${r.snapshot?r.snapshot.ts:""}（${r.snapshot?r.snapshot.mb:0} MB）`:"失败："+(r.error||""));
   vKbFiles();
  }catch(e){toast("失败："+e.message)}finally{b.disabled=false;b.textContent="立即备份"}};
 $("#kbSy").onclick=async()=>{const b=$("#kbSy");b.disabled=true;b.textContent="同步中…";
  try{const r=await api("/api/kbfiles/sync",{method:"POST",body:"{}"});
   toast(r.ok?"已触发同步，看下方日志":"失败："+(r.error||""));setTimeout(vKbFiles,4000);
  }catch(e){toast("失败："+e.message)}finally{b.disabled=false;b.textContent="立即同步到 SMB"}};
 $("#tAdd").onclick=async()=>{
  const addr=$("#tAddr").value.trim(); if(!addr)return toast("地址不能为空");
  const body={action:"add",name:$("#tName").value.trim(),addr:addr,share:$("#tShare").value.trim()||"backup",
    user:$("#tUser").value.trim(),pass:$("#tPass").value,dir:$("#tDir").value.trim()||"kb"};
  try{const r=await api("/api/kbfiles/target",{method:"POST",body:JSON.stringify(body)});
   toast(r.msg||"已保存");$("#tPass").value="";vKbFiles();
  }catch(e){toast("失败："+e.message)}};
 document.querySelectorAll("button[data-kdel]").forEach(b=>b.onclick=async()=>{
  if(!confirm("删除该 SMB 目标？（已同步过去的文件不会删除）"))return;
  try{await api("/api/kbfiles/target",{method:"POST",body:JSON.stringify({action:"del",id:b.dataset.kdel})});
   toast("已删除");vKbFiles();
  }catch(e){toast("失败："+e.message)}});
}
kbRegister({key:"kbfiles",render:vKbFiles});
