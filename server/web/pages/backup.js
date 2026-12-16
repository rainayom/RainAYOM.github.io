// @page key=backup title=整库快照 icon=💾 order=1 group=backup
/* 备份类型：kb-docs-（知识库文档）/ kb-conf-（站点配置）/ kb-full-（文档+配置）/ kb-arc-（待归档）/ kb-pre-restore-（恢复前快照）。
   每个包有同名 .json 清单（来源主机/IP、内容范围、篇数、文件数），包内还有 BACKUP-MANIFEST.json。 */
/* ---------------- 备份 / 恢复 ---------------- */
async function vBackup(){
 const rows=await api("/api/backups");
 if(TAB!=="backup")return;
 const tot=rows.reduce((a,b)=>a+b.size,0);
 const tag=r=>`<span class="bk-tag k-${esc(r.kind)}">${esc(r.kind_label||r.kind)}</span>`;
 const src=r=>r.ip?`${esc(r.ip)}<br><span class="muted" style="font-size:11px">${esc(r.host||"")}</span>`:'<span class="muted">—</span>';
 const scope=r=>{const p=[];if(r.md!=null)p.push(`${r.md} 篇`);if(r.files!=null)p.push(`${r.files} 文件`);
   return `<span title="${esc(r.desc||"")}">${p.join(" · ")||'<span class="muted">旧包（无清单）</span>'}</span>`;};
 /* 打完包就自动解包体检过一次，结论在这里；失败的点开看哪一项没过 */
 const vfy=r=>{const v=r.verify;
   if(!v)return '<span class="muted" style="font-size:11px">未校验</span>';
   const tip=(v.ok?"自动校验通过":"未通过："+(v.failed||[]).join("、").slice(0,120))
     +(v.note?" · "+v.note:"")+" · "+(v.at||"");
   return `<span class="tg ${v.ok?"ok":"bad"}" title="${esc(tip)}">${v.ok?"✔ 已校验":"✘ 校验失败"}<span class="muted" style="font-weight:400"> ${esc((v.at||"").slice(5))}</span></span>`};
 V().innerHTML=`<div class="card"><div class="spread"><h3>整库备份（${rows.length} 份，共 ${tot.toFixed(1)} MB）</h3>
  <div class="row">
   <select id="mkKind" class="inp" title="选要备份的内容">
    <option value="full">文档+配置</option>
    <option value="docs">仅知识库文档</option>
    <option value="conf">仅站点配置</option>
   </select>
   <button class="btn pri" id="mk">立即备份</button>
   <button class="btn" id="mkArc">待归档单独备份</button>
   <label class="btn" style="cursor:pointer">上传备份包<input type="file" id="up" accept=".gz,.tgz" class="hide"></label>
   <span class="muted">常规保留 15 份 · 恢复前快照 5 份</span></div></div>
  <table><thead><tr><th>文件</th><th>类型</th><th>来源</th><th>内容</th><th>可恢复性</th><th>大小</th><th>时间</th><th style="width:330px"></th></tr></thead><tbody>
  ${rows.map(r=>`<tr><td style="font-family:var(--mono);font-size:12px">${esc(r.name)}</td>
   <td>${tag(r)}</td><td style="white-space:nowrap">${src(r)}</td><td class="muted">${scope(r)}</td>
   <td style="white-space:nowrap">${vfy(r)}</td>
   <td>${r.size} MB</td><td class="muted">${esc(r.mtime)}</td>
   <td class="row"><button class="btn" data-rs="${esc(r.name)}">恢复</button>
   <button class="btn" data-vf="${esc(r.name)}" title="解包体检：清单、md 篇数、可读性，不动仓库">校验</button>
   <a class="btn" href="/api/backup/download?name=${encodeURIComponent(r.name)}">下载</a>
   <button class="btn" data-up="${esc(r.name)}">传 GitHub</button>
   <button class="btn danger" data-x="${esc(r.name)}">删</button></td></tr>`).join("")||'<tr><td colspan="8" class="muted">还没有备份</td></tr>'}
  </tbody></table>
  <div class="bk-legend">
   <div><b>知识库文档</b> <code>kb-docs-&lt;主机&gt;-&lt;时间&gt;.tar.gz</code>：docs/ 全部 md 与图片，<b>不含待归档</b>，最常用来回滚误删误改。</div>
   <div><b>站点配置</b> <code>kb-conf-…</code>：mkdocs.yml、hooks/、overrides/、requirements*.txt、VERSION，换机器重建站点用。</div>
   <div><b>文档+配置</b> <code>kb-full-…</code>：「立即备份」默认项，一份包同时含上面两类。</div>
   <div><b>待归档</b> <code>kb-arc-…</code>：只含 docs/待归档，恢复只覆盖该目录，正式文档不受影响。</div>
   <div><b>恢复前快照</b> <code>kb-pre-restore-…</code>：执行任何恢复前自动生成，用于撤销这次恢复。</div>
   <div><b>升级前快照</b> <code>pre-upgrade-…</code>：面板「一键升级」前自动打，升级出问题用它回滚。</div>
   <div>每个包同名 <code>.json</code> 清单记录来源主机/IP、内容范围、篇数与文件数；包内也有 <code>BACKUP-MANIFEST.json</code>，拷到别处也认得出。</div>
   <div class="muted">「校验」= 解包到临时目录核对清单与可读性，不动仓库；「恢复」= 先自动快照，再用包覆盖对应目录。</div>
   <div><b>可恢复性</b>：每个包打完会<b>自动解包体检一次</b>（能否解开、顶层路径、清单、篇数、md 能否按 UTF-8 读），
    结论记在同名 <code>.json</code> 的 <code>verify</code> 字段和 <code>backup_verify.json</code> 汇总里；
    待归档包动辄 1GB，只做不解包的浅校验。失败的点「校验」看具体哪一项没过。</div>
  </div></div>`;

 $("#mk").onclick=async()=>{const b=$("#mk"),kind=$("#mkKind").value;b.disabled=true;b.textContent="打包中…";
  try{const r=await api("/api/backup",{method:"POST",body:JSON.stringify({kind})});
   toast(`已生成 ${r.kind_label}：${r.name}（${r.size} MB，${r.md} 篇）${r.verify?(r.verify.ok?" · 已自动校验通过":" · 自动校验未通过，见「可恢复性」列"):""}`);vBackup()}
  catch(e){toast(e.message);b.disabled=false;b.textContent="立即备份"}};

 $("#mkArc").onclick=async()=>{const b=$("#mkArc");b.disabled=true;b.textContent="打包中…";
  try{const r=await api("/api/backup/archive",{method:"POST",body:"{}"});toast(`待归档已单独备份 ${r.name}（${r.size} MB）`);vBackup()}
  catch(e){toast(e.message)}finally{b.disabled=false;b.textContent="待归档单独备份"}};

 $("#up").onchange=async e=>{const f=e.target.files[0];if(!f)return;
  if(!confirm(`上传「${f.name}」并准备恢复？\n当前状态会先自动快照。`))return;
  toast("上传中…");
  try{
    const r=await fetch("/api/restore/upload",{method:"POST",headers:{"Content-Type":"application/gzip"},body:f});
    const j=await r.json(); if(!r.ok) throw new Error(j.error||r.status);
    toast(`已上传：${j.name}（${j.md} 篇 md）`);
    if(confirm(`包内 ${j.md} 篇文档、${j.entries} 个条目。\n确认恢复到当前仓库？`)) await doRestore(j.name);
  }catch(err){toast(err.message)}};

 $("#view").querySelectorAll("button[data-x]").forEach(x=>x.onclick=async()=>{const n=x.dataset.x;
  if(!confirm2("删除备份 "+n+" ？","再次确认：备份包将被永久删除，无法恢复。"))return;
  try{await api("/api/backup/delete",{method:"POST",body:JSON.stringify({name:n})});toast("已删除");vBackup()}catch(e){toast(e.message)}});

 $("#view").querySelectorAll("button[data-vf]").forEach(b=>b.onclick=async()=>{const n=b.dataset.vf;
  b.disabled=true;b.textContent="校验中…";
  try{
   const v=await api("/api/backup/verify",{method:"POST",body:JSON.stringify({name:n})});
   const bad=(v.checks||[]).filter(c=>!c.ok);
   if(v.ok) banner("ok",`校验通过 · ${v.kind_label} · ${v.md} 篇 md / ${v.entries} 个条目 · ${v.size} MB（${v.host||"?"} ${v.ip||""}）`);
   else banner("bad",`校验未通过：${bad.map(c=>c.item+(c.detail?"（"+c.detail+"）":"")).join("；")}`);
  }catch(e){toast("校验失败："+e.message)}
  finally{b.disabled=false;b.textContent="校验"}});

 $("#view").querySelectorAll("button[data-rs]").forEach(x=>x.onclick=async()=>{const n=x.dataset.rs;
  try{
    const i=await api("/api/restore/inspect?name="+encodeURIComponent(n));
    if(i.bad&&i.bad.length)return toast("包内含非预期路径："+i.bad.join(","));
    if(!confirm(`恢复 ${n} ？\n\n• 含 ${i.md} 篇 md、${i.entries} 个条目\n• 会先快照当前状态（kb-pre-restore-*）\n• 只覆盖包内有的目录（docs/ 或配置），包里没有的新文件会消失\n\n确认继续？`))return;
    await doRestore(n);
  }catch(e){toast(e.message)}});

 $("#view").querySelectorAll("button[data-up]").forEach(b=>b.onclick=async()=>{const n=b.dataset.up;
  if(!confirm(`把 ${n} 推送到 GitHub 的 backups/ 目录？\n\n走仓库 deploy key 直接提交到 main 分支。`))return;
  b.disabled=true;b.textContent="上传中…";
  try{const r=await api("/api/backup/push",{method:"POST",body:JSON.stringify({name:n})});
   toast(`已上传 ${r.name}（${r.size} MB）`);loadRemote();}
  catch(e){toast("上传失败："+e.message)}
  finally{b.disabled=false;b.textContent="传 GitHub"}});

 appendRemoteCard();
}

function appendRemoteCard(){
 const card=document.createElement("div");
 card.className="card";
 card.style.marginTop="12px";
 card.innerHTML=`<div class="spread"><h3>远程备份（GitHub · main: backups/）</h3>
   <div class="row"><button class="btn pri" id="rbPush">立即备份并上传</button>
   <button class="btn" id="rbRef">刷新远程列表</button></div></div>
  <div class="row" id="rbLine" style="gap:8px;margin-top:8px;align-items:center;flex-wrap:wrap">
   <span class="muted">GitHub 通道：<code id="rbIp">读取中…</code></span>
   <button class="btn mini" id="rbOpt" title="检查 Steamcommunity 302 是否在跑，没起来就拉起来">检查通道</button>
   <span class="muted" id="rbIpHint"></span></div>
  <div id="rbBox" class="muted" style="margin-top:10px">正在读取远程…</div>
  <div class="hint" style="margin-top:10px">用仓库的 deploy key 提交到 <code>main</code> 分支 <code>backups/</code> 目录，不用另配 token；
   换机器或重装后点「拉取并恢复」就能把整库拉回来（会先快照当前 docs）。</div>`;
 $("#view").appendChild(card);
 $("#rbPush").onclick=async()=>{
  const b=$("#rbPush");b.disabled=true;b.textContent="打包并上传…";
  try{const r=await api("/api/backup/push",{method:"POST",body:"{}"});
   toast(`已上传 ${r.name}（${r.size} MB）`);loadRemote();
  }catch(e){toast("上传失败："+e.message)}
  finally{b.disabled=false;b.textContent="立即备份并上传"}};
 $("#rbRef").onclick=()=>{loadLine();loadRemote(true)};
 $("#rbOpt").onclick=()=>optLine(true);
 loadLine();
 loadRemote(false);
}

async function loadLine(){
 try{
  const st=await api("/api/gh/ip");
  const g=(st.best||{})["github.com"]||{};
  if($("#rbIp"))$("#rbIp").textContent=st.ok?("Steamcommunity 302 · "+g.ms+"ms"):"302 未运行";
  if($("#rbIpHint"))$("#rbIpHint").textContent=st.ok?"（解析到本机 127.0.0.1，自带加速）":"（点「检查通道」会尝试拉起）";
 }catch(e){ if($("#rbIp"))$("#rbIp").textContent="读取失败"; }
}

async function loadRemote(force){
 const box=$("#rbBox");
 if(!box)return;
 const btn=$("#rbRef"); if(btn){btn.disabled=true;btn.textContent="读取中…";}
 box.innerHTML='<div class="skel"><i></i><i style="width:82%"></i><i style="width:64%"></i></div>';
 const t0=Date.now();
 try{
  const d=await api("/api/backup/remote"+(force?"?force=1":""));
  const items=d.items||[];
  if(!items.length){box.innerHTML='<div class="muted">仓库 backups/ 里还没有备份。点「立即备份并上传」生成第一份。</div>';return;}
  box.innerHTML=`<table><thead><tr><th style="width:46%">远程文件</th><th style="width:14%">大小</th><th></th></tr></thead><tbody>
   ${items.map(r=>`<tr><td>${esc(r.name)}</td><td class="muted">${r.size} MB</td>
    <td class="row"><button class="btn" data-pl="${esc(r.name)}">拉取并恢复</button></td></tr>`).join("")}
   </tbody></table>`;
  box.querySelectorAll("button[data-pl]").forEach(b=>b.onclick=async()=>{const n=b.dataset.pl;
   if(!confirm(`从 GitHub 拉取 ${n} 并覆盖当前 docs/ ？\n\n会先快照当前状态，恢复完需要再推送发布。`))return;
   b.disabled=true;b.textContent="拉取中…";
   try{const r=await api("/api/backup/pull",{method:"POST",body:JSON.stringify({name:n})});
    toast(`已恢复 ${r.md} 篇（快照 ${r.snapshot}）`);
    if(confirm("恢复完成。现在立即推送发布？")){
     try{const p=await api("/api/autopush",{method:"POST",body:"{}"});
      banner(p.ok?"ok":"bad",p.ok?"推送成功，约 1 分钟后线上生效":"推送失败："+String(p.msg||"").split("\n").filter(Boolean).pop());
     }catch(e){banner("bad","推送失败："+e.message)}
    }
    vBackup();
   }catch(e){toast("拉取失败："+e.message);b.disabled=false;b.textContent="拉取并恢复"}});
 }catch(e){
  if(!force&&Date.now()-t0<3000){          /* 首次失败：等 2 秒自动再来一次（线路刚换过常见） */
   box.innerHTML=`<div class="muted">通道刚建立，2 秒后自动重试…</div>`;
   setTimeout(()=>loadRemote(true),2000);
   return;
  }
  box.innerHTML=`<div class="muted">读取远程失败：${esc(e.message)}</div>
   <div class="row" style="margin-top:8px"><button class="btn" id="rbTry">再试一次</button>
   <button class="btn" id="rbOpt2">检查 GitHub 通道</button></div>`;
  if($("#rbTry"))$("#rbTry").onclick=()=>loadRemote(true);
  if($("#rbOpt2"))$("#rbOpt2").onclick=()=>optLine(true);
 }finally{
  if(btn){btn.disabled=false;btn.textContent="刷新远程列表";}
 }
}

async function optLine(reload){
 const b=$("#rbOpt"); if(b){b.disabled=true;b.textContent="测速中…";}
 if($("#rbIpHint"))$("#rbIpHint").textContent="正在并发探测 GitHub 各 IP…";
 try{
  const r=await api("/api/gh/ip/refresh",{method:"POST",body:"{}"});
  if(!r.ok)throw new Error(r.error||"测速失败");
  await loadLine();
  toast("已切到最快线路");
  if(reload)loadRemote(true);
 }catch(e){ toast("测速失败："+e.message); }
 finally{ if(b){b.disabled=false;b.textContent="测速优选";} }
}

kbRegister({key:"backup",render:vBackup});
