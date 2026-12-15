// @page key=mirror title=镜像同步 icon=🛰 order=3 group=backup
/* 区别：不是压缩包，是 7.130 上的在线副本，每 5 分钟单向同步，用于 7.40 故障时立即切站 */
/* 站点镜像：7.40（主）⇄ 7.130（备）同步状态、日志、按时辰记录 */
function _mt(t){ if(!t)return "—"; const d=new Date(t*1000); const p=n=>String(n).padStart(2,"0");
 return `${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`; }
function _mine(s){
 if(!s||!s.at)return `<span class="bad">还没有同步记录</span>`;
 const age=Math.max(0,Math.round(Date.now()/1000-(s.ts||0)));
 const ok=s.ok!==false;
 return `${ok?'<span class="ok">✔ 正常</span>':'<span class="bad">✘ 失败</span>'}
  <span class="muted">· ${age<120?age+" 秒前":Math.round(age/60)+" 分钟前"}（${esc(s.at)}）</span>`;
}
async function vMirror(){
 const d=await api("/api/mirror");
 if(!(document.querySelector("#grpBody2")||document.querySelector("#view")))return;
 const L=d.local||{}, PS=d.peer_state||{}, P=PS.local||{};
 const log=(d.log||[]).join("\n")||"（暂无日志）";
 const bk=(d.backups||[]).map(b=>`<tr><td>${esc(b.name)}</td><td>${b.size} MB</td><td class="muted">${esc(b.mtime)}</td></tr>`).join("")
   || `<tr><td colspan="3" class="muted">暂无节点备份包</td></tr>`;
 V().innerHTML=`
 <div class="card"><div class="spread"><h3>站点镜像（主备双活）</h3>
  <div class="row">${(L.role==="mirror")?'<span class="muted">备节点只接收同步</span>':'<button class="btn pri" id="mNow">立即同步一次</button>'}
   <button class="btn" id="mRef">刷新状态</button></div></div>
  <div class="muted">主站 7.40 每 5 分钟把 <code>docs/</code>（含待归档）+ 站点/面板程序推到 7.130，并触发对端重建；两台都能看到同一条状态记录。</div>
  <div class="grid2" style="margin-top:12px">
   <div><h4>本机 ${esc(d.host||"")} · ${esc(d.ip||"")} <span class="muted">(${esc(L.role||"—")})</span></h4>
    <div>同步结果：${_mine(L)}</div>
    <div class="muted">对端：${esc(d.peer||"—")} · 文档 ${L.docs||0} 篇 / 待归档 ${L.archive||0} 篇 · 本次 ${esc(L.files||0)} 个文件 ${esc(L.bytes||"0")} · 耗时 ${L.ms||0} ms</div></div>
   <div><h4>对端 ${esc(PS.host||d.peer||"")} · ${esc(PS.ip||"")} ${d.peer_reach?'<span class="ok">在线</span>':'<span class="bad">不可达</span>'}</h4>
    <div>同步结果：${_mine(P)}</div>
    <div class="muted">文档 ${P.docs||0} 篇 / 待归档 ${P.archive||0} 篇 · 构建 ${esc(P.peer_build||"—")} · ${esc(P.err||"")}</div></div>
  </div></div>
 <div class="card"><h3>同步日志 tail -40（/var/log/kb-mirror-sync.log）</h3>
  <pre class="log" style="max-height:320px;overflow:auto;white-space:pre-wrap">${kbLogHTML(log)}</pre></div>
 <div class="card"><h3>节点备份包（保留最近 5 份）</h3>
  <table><thead><tr><th>文件</th><th>大小</th><th>时间</th></tr></thead><tbody>${bk}</tbody></table>
  <div class="muted" style="margin-top:6px">节点包含 systemd 单元、/usr/local 脚本、samba 配置与口令库、面板 token/设置/GitHub 凭据、Windows SMB 访问信息；每天 03:30 打一次，同步到对端与 GitHub <code>node-backups/</code>。</div></div>`;
 $("#mRef").onclick=()=>vMirror();
 if($("#mNow"))$("#mNow").onclick=async()=>{const b=$("#mNow");b.disabled=true;b.textContent="同步中…";
  try{const r=await api("/api/mirror/sync",{method:"POST",body:"{}"});
   toast(r.ok?"已触发同步，约 1 分钟后看结果":"触发失败："+(r.error||""));setTimeout(vMirror,6000);
  }catch(e){toast("触发失败："+e.message)}finally{b.disabled=false;b.textContent="立即同步一次"}};
}
kbRegister({key:"mirror",render:vMirror});
