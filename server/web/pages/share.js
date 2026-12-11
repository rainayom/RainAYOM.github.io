// @page key=share title=共享 icon=🔗 order=50 group=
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

kbRegister({key:"share",render:vShare});
