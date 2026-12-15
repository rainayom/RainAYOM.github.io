// @page key=wx title=微信下载 icon=💬 order=24 group=content alias=yq:语雀下载:🕊:23
/* ---------------- 文档下载：语雀 + 公众号 合成一个页面 ---------------- */
async function vImport(only){
 let yq={},wx={},wxa={},kbs=[];
 try{ [yq,wx,wxa]=await Promise.all([api("/api/yuque/status"),api("/api/wechat/status"),api("/api/wechat/album/status")]); }catch(e){}
 try{ kbs=await api("/api/kbs"); }catch(e){}
 /* 异步返回时页面可能已经切走：不在下载页就丢弃这次渲染，避免把内容画到别的容器里 */
 if(!(TAB==="content"&&(CTAB==="wx"||CTAB==="yq")))return;
 const anyBusy=dlBusy(yq)||dlBusy(wx)||dlBusy(wxa);
 // 目标目录改成「知识库下拉 + 可选子目录」，没合适的就点 ＋ 新建
 const split2=d=>{const a=String(d||"").split("/");return {kb:a[0]||"",sub:a.slice(1).join("/")}};
 const yqS=split2(yq.dest||"语雀下载"), wxS=split2(/^待归档/.test(wx.dest||"")?wx.dest:"待归档/微信文章");
 const optHtml=(val)=>kbs.map(k=>`<option value="${esc(k.name)}"${k.name===val?" selected":""}>${esc(k.title)}（${k.files} 篇）</option>`).join("")
   ||`<option value="${esc(val)}">${esc(val)}（新建）</option>`;

 const yqCard=`<section class="card">
   <div class="spread"><h3>🐦 语雀</h3><span class="muted">单链接 · 整库或单篇</span></div>
   <div class="row dlrow">
    <input type="text" id="yqUrl" placeholder="https://www.yuque.com/用户名/知识库[/文档]" value="${esc(yq.url||"")}" ${anyBusy?"disabled":""}>
   </div>
   <div class="row dlrow">
    <label class="dllab">目标知识库</label>
    <select id="yqDest" style="width:180px" title="下载到哪个知识库；没有合适的就点＋新建" ${anyBusy?"disabled":""}>${optHtml(yqS.kb)}</select>
    <input type="text" id="yqSub" value="${esc(yqS.sub)}" placeholder="子目录(可选)" title="在该知识库下再开一层目录" style="width:110px" ${anyBusy?"disabled":""}>
    <button class="btn" id="yqNewKb" title="新建知识库" ${anyBusy?"disabled":""}>＋</button>
    <button class="btn pri" id="yqGo" ${dlBusy(yq)?"disabled":""}>开始下载</button>
    <button class="btn" id="yqRef">刷新</button>
    <button class="btn warn" id="yqClear" title="只清空这里的日志与进度显示，已下载的文件不动">清除</button>
    <span class="bar dlbar" title="进度"><i id="yqBar" style="width:${dlBar(yq)}%"></i></span><span class="dlpct" id="yqPct">${dlBar(yq)}%</span>
    <span class="dlspd" id="yqSpd"></span>
   </div>
   <pre class="log" id="yqLog">${kbLogHTML((yq.lines&&yq.lines.length)?yq.lines:"（还没有日志）")}</pre>
   <div class="dlfoot muted">整库会逐篇下载；单篇文档自动整理成 <code>文档名/index.md + assets/</code>，避免图片路径少一层。<br>
    下完去「内容中心 → 文件」可以把整篇拖到别的知识库。</div>
  </section>`;

 const wxCard=`<section class="card">
   <div class="spread"><h3>💬 微信公众号</h3><span class="muted">批量 · 一行一个，最多 20 篇</span></div>
   <div class="row dlrow">
    <textarea id="wxUrl" rows="4" placeholder="https://mp.weixin.qq.com/s/xxxxxxxx&#10;https://mp.weixin.qq.com/s/yyyyyyyy" ${anyBusy?"disabled":""}>${esc(dlBusy(wx)?(wx.url||""):"")}</textarea>
   </div>
   <div class="row dlrow">
    <label class="dllab">目标知识库</label>
    <select id="wxDest" style="width:180px" title="导入到哪个知识库；没有合适的就点＋新建" ${anyBusy?"disabled":""}>${optHtml(wxS.kb)}</select>
    <input type="text" id="wxSub" value="${esc(wxS.sub)}" placeholder="子目录(可选)" title="在该知识库下再开一层目录" style="width:110px" ${anyBusy?"disabled":""}>
    <button class="btn" id="wxNewKb" title="新建知识库" ${anyBusy?"disabled":""}>＋</button>
    <button class="btn pri" id="wxGo" ${dlBusy(wx)?"disabled":""}>开始导入</button>
    <button class="btn" id="wxRef">刷新</button>
    <button class="btn warn" id="wxClear" title="只清空这里的日志与进度显示，已下载的文件不动">清除</button>
    <span class="bar dlbar" title="进度"><i id="wxBar" style="width:${dlBar(wx)}%"></i></span><span class="dlpct" id="wxPct">${dlBar(wx)}%</span>
    <span class="dlspd" id="wxSpd"></span>
   </div>
   <pre class="log" id="wxLog">${kbLogHTML((wx.lines&&wx.lines.length)?wx.lines:"（还没有日志）")}</pre>
   <div class="dlfoot muted">每篇存成 <code>标题/index.md</code> + 同级 <code>assets/</code>，还原标题层级、代码块、表格与列表，并写入 <code>title/author/date/source</code>。</div>
   <div class="spread" style="margin-top:16px;border-top:1px solid var(--line);padding-top:14px">
    <h3>📚 整本专辑</h3><span class="muted">一次下载全篇 + 生成目录主页</span>
   </div>
   <div class="row dlrow">
    <input type="text" id="wxAlbUrl" placeholder="https://mp.weixin.qq.com/mp/appmsgalbum?...&album_id=..." value="${esc(wxa.url||"")}" ${anyBusy?"disabled":""}>
   </div>
   <div class="row dlrow">
    <label class="dllab">目标目录</label>
    <span class="muted" id="wxAlbDestHint">固定：待归档/微信专辑（不进正式库、不同步 Pages）</span>
    <button class="btn pri" id="wxAlbGo" ${dlBusy(wxa)?"disabled":""}>下载整本专辑</button>
    <button class="btn" id="wxAlbRef">刷新</button>
    <button class="btn warn" id="wxAlbClear" title="只清空这里的日志与进度显示，已下载的文件不动">清除记录</button>
    <span class="bar dlbar" title="进度"><i id="wxAlbBar" style="width:${dlBar(wxa)}%"></i></span><span class="dlpct" id="wxAlbPct">${dlBar(wxa)}%</span>
    <span class="dlspd" id="wxAlbSpd"></span>
   </div>
   <pre class="log" id="wxAlbLog">${kbLogHTML((wxa.lines&&wxa.lines.length)?wxa.lines:"（还没有日志）")}</pre>
   <div class="dlfoot muted">专辑里每篇文章单独成篇：<code>专辑名/001-标题/index.md</code>，并生成 <code>专辑名/index.md</code> 目录主页（表格链接到每一篇）。<br>
    已下载的会跳过，再点一次只补新增/失败的那些。</div>
  </section>`;

 const cleanCard=`<section class="card" id="cleanCard">
   <div class="spread"><h3>🧹 正文净化</h3><span class="muted">删头尾引流/关注/推荐阅读/广告图，去重复段落</span></div>
   <div class="row dlrow">
    <label class="dllab">目标目录</label>
    <input type="text" id="clRoot" value="待归档/微信专辑" placeholder="docs 下的目录，如 待归档/微信专辑" style="width:220px" title="要清理哪个知识库目录（docs 下的相对路径）">
    <button class="btn" id="clScan">扫描</button>
    <button class="btn pri" id="clApply">一键清理</button>
   </div>
   <div class="row dlrow">
    <label class="dllab">重复段落</label>
    <input type="text" id="clPat" value="大家好，我是民工哥" placeholder="要删的句子，多个用 | 分隔" style="flex:1;min-width:180px">
    <button class="btn" id="clScanDup">扫描重复</button>
    <button class="btn danger" id="clDelDup">全部删除</button>
   </div>
   <pre class="log" id="clLog">（还没扫描）</pre>
   <div class="dlfoot muted">「扫描」只统计不动文件；「一键清理」会先备份再写文件，删掉的头尾图片连同 assets 一起清掉。清理完点右上角「🚀 推送到 GitHub」才会更新线上。</div>
  </section>`;

 const title=only==="yq"?"语雀下载":only==="wx"?"微信文章下载":"文档下载";
 V().innerHTML=`
 <div class="card dlhead">
  <div class="dlhead-txt">
   <h2>${title}</h2>
   <p class="muted">把来源页面抓成本地 Markdown，落到 <code>docs/</code> 下的知识库子目录，图片自动下载并本地化。下载完点右上角「🚀 推送到 GitHub」发布。</p>
  </div>
  <div class="dlpills">
   <span class="dlpill" id="pillYq"><b>语雀</b>${dlPill("yq",yq)}</span>
   <span class="dlpill" id="pillWx"><b>公众号</b>${dlPill("wx",wx)}</span>
   <span class="dlpill" id="pillWxa"><b>专辑</b>${dlPill("wxa",wxa)}</span>
  </div>
 </div>
 <div class="${only?"dlone":"dlcols"}">${only==="yq"?yqCard:only==="wx"?wxCard:yqCard+wxCard}</div>
 ${only==="yq"?"":`<div style="margin-top:12px">${cleanCard}</div>`}
 <div class="card" style="margin-top:12px"><div class="spread"><h3 style="margin:0">🧽 图片去水印（公众号水印）</h3>
  <span class="row"><span class="muted" id="wmAt">-</span>
   <button class="btn" id="wmScan">扫描已有图片</button>
   <button class="btn pri" id="wmClean">扫描并清理</button></span></div>
  <div class="muted" style="margin-top:6px">识别图片右下角的公众号水印（浅灰一行字）并原地抹平，只动水印那一小块；原图第一次处理前备份到 <code>backup/img-orig/</code>。
   以后新下载的文章图片会自动走同一步，不用再手动点。全库约 7900 张，扫描约 3 分钟、清理约 6 分钟，点「刷新」看进度。</div>
  <div class="row" style="margin-top:8px"><b id="wmSum" style="font-weight:600">-</b>
   <span style="flex:1"></span><button class="btn mini" id="wmRef">刷新</button></div>
  <pre class="log" id="wmlog" style="margin-top:8px;max-height:220px"></pre></div>`;

 const lock=on=>["yqUrl","yqDest","yqSub","wxUrl","wxDest","wxSub","wxAlbUrl"].forEach(id=>{const el=$("#"+id);if(el)el.disabled=on});
 // 下拉里选的知识库 + 子目录 → docs 相对路径
 const destOf=(sel,sub)=>{const kb=$("#"+sel).value||"";const s=$("#"+sub).value.trim().replace(/^\/+|\/+$/g,"");
  return s?`${kb}/${s}`:kb};
 // ＋ 新建知识库：建完直接把两边下拉刷新并选中新库
 const newKb=async sel=>{
  const n=prompt("新知识库名称（目录名，如 中间件运维）"); if(!n)return;
  const t=prompt("导航显示标题（留空同目录名）",n)||n;
  try{
   await api("/api/kb/new",{method:"POST",body:JSON.stringify({name:n.trim(),title:t.trim()})});
   const list=await api("/api/kbs");
   document.querySelectorAll("#yqDest,#wxDest").forEach(s=>{s.innerHTML=kbOpts(list,s.value)});
   if(sel)sel.value=n.trim();
   toast("已创建知识库："+n.trim());
  }catch(e){toast(e.message)}
 };

 // ---- 图片去水印：扫描 / 清理 / 进度
 const wmRender=st=>{
  const el=$("#wmSum"); if(!el)return;
  const at=$("#wmAt");
  at.textContent=st.at_end?("上次完成 "+st.at_end):(st.running?"进行中…":"-");
  el.textContent=`扫描 ${st.scanned||0}/${st.total||"?"} · 命中 ${st.found||0} · 已清 ${st.cleaned||0} · 失败 ${st.failed||0}${st.secs?" · "+st.secs+"s":""}`;
  kbLogPaint($("#wmlog"),(st.log&&st.log.length)?st.log:"（暂无日志）");
 };
 const wmLoad=async()=>{try{const st=await api("/api/watermark");wmRender(st);return st}catch(e){return null}};
 let wmTimer=null;
 const wmStart=async mode=>{
  const btn=mode==="scan"?$("#wmScan"):$("#wmClean");
  if(!confirm(mode==="scan"?"扫描全库图片，只统计不修改？":"扫描并直接清理命中的水印？\n\n原图会先备份到 backup/img-orig/，清理后需重建站点。"))return;
  btn.disabled=true;
  try{await api("/api/watermark",{method:"POST",body:JSON.stringify({mode})});toast("已开始，稍等刷新");
   if(wmTimer)clearInterval(wmTimer);
   wmTimer=setInterval(async()=>{const st=await wmLoad();if(st&&!st.running){clearInterval(wmTimer);wmTimer=null;toast("处理结束")}},4000);
  }catch(e){toast(e.message)}finally{btn.disabled=false}
 };
 if($("#wmScan"))$("#wmScan").onclick=()=>wmStart("scan");
 if($("#wmClean"))$("#wmClean").onclick=()=>wmStart("clean");
 if($("#wmRef"))$("#wmRef").onclick=wmLoad;
 wmLoad();
 const ref=()=>vImport(only);
 if($("#yqRef"))$("#yqRef").onclick=ref;
 if($("#wxRef"))$("#wxRef").onclick=ref;
 // 「清除」：只清界面上的日志/进度/结果，已下载的文件一个都不动；任务在跑时后端会拒绝
 const dlClear=async kind=>{
  if(!confirm("清空这块的日志和进度显示？\n\n只清面板记录，已下载的文件不会删；下次下载会重新开始显示。"))return;
  try{
   await api("/api/job/clear",{method:"POST",body:JSON.stringify({kind})});
   toast("已清除"); dlPoll();
  }catch(e){toast(e.message)}
 };
 if($("#yqClear"))$("#yqClear").onclick=()=>dlClear("yq");
 if($("#wxClear"))$("#wxClear").onclick=()=>dlClear("wx");
 if($("#wxAlbClear"))$("#wxAlbClear").onclick=()=>dlClear("wxa");
 if($("#yqNewKb"))$("#yqNewKb").onclick=()=>newKb($("#yqDest"));
 if($("#wxNewKb"))$("#wxNewKb").onclick=()=>newKb($("#wxDest"));
 if($("#yqGo"))$("#yqGo").onclick=async()=>{
  const url=$("#yqUrl").value.trim(), dest=destOf("yqDest","yqSub");
  if(!/yuque\.com/.test(url))return toast("请填语雀链接");
  $("#yqGo").disabled=true; lock(true);
  try{ await api("/api/yuque",{method:"POST",body:JSON.stringify({url,dest})});
   toast("已开始下载，完成后在「内容中心 → 文件」里整理"); dlPoll(); }catch(e){ toast(e.message); $("#yqGo").disabled=false; lock(false); }
 };
 if($("#wxGo"))$("#wxGo").onclick=async()=>{
  const urls=$("#wxUrl").value.trim(), dest=destOf("wxDest","wxSub");
  if(!urls)return toast("请先粘贴公众号链接");
  if(!/mp\.weixin\.qq\.com/.test(urls))return toast("链接要含 mp.weixin.qq.com");
  $("#wxGo").disabled=true; lock(true);
  try{ await api("/api/wechat",{method:"POST",body:JSON.stringify({urls,dest})});
   toast("已开始导入，完成后在「内容中心 → 文件」里整理"); dlPoll(); }catch(e){ toast(e.message); $("#wxGo").disabled=false; lock(false); }
 };
 if($("#wxAlbRef"))$("#wxAlbRef").onclick=ref;
 const clGo=async(action,apply)=>{
  const root=$("#clRoot").value.trim()||"待归档/微信专辑";
  const pattern=$("#clPat").value.trim();
  const log=$("#clLog");
  const btns=["clScan","clApply","clScanDup","clDelDup"].map(i=>$("#"+i)).filter(Boolean);
  btns.forEach(b=>b.disabled=true);
  kbLogPaint(log,(apply?"正在清理，稍等…":"正在扫描…"));
  try{
   const r=await api("/api/docs/clean",{method:"POST",body:JSON.stringify({action,root,pattern,apply})});
   const head=action==="dedupe"
     ? `${apply?"已删除重复段落":"重复段落命中"}：${r.changed||0}/${r.files||0} 篇，共 ${r.lines_removed||0} 行`
     : `${apply?"已清理":"扫描结果"}：共 ${r.files||0} 篇，${apply?"改动":"需要清理"} ${r.changed||0} 篇，删 ${r.lines_removed||0} 行、${r.images_removed||0} 张图${r.bytes_freed?`，释放 ${fmtB(r.bytes_freed)}`:""}`;
   const tail=(r.samples||[]).map(s=>s.head_count!==undefined
     ? `· ${s.path}（头 ${s.head_count} 行 / 尾 ${s.tail_count} 行）`
     : `· ${s.path}（${s.removed} 行）`).join("\n");
   kbLogPaint(log,[head].concat(tail?["",tail]:[]).concat(apply?["","改完点右上角「🚀 推送到 GitHub」发布。"]:[]));
  }catch(e){kbLogPaint(log,"❌ 失败："+e.message)}
  finally{btns.forEach(b=>b.disabled=false)}
 };
 if($("#clScan"))$("#clScan").onclick=()=>clGo("clean",false);
 if($("#clApply"))$("#clApply").onclick=()=>{ if(confirm("先备份再清理 docs/"+($("#clRoot").value.trim()||"待归档/微信专辑")+"，继续？")) clGo("clean",true); };
 if($("#clScanDup"))$("#clScanDup").onclick=()=>clGo("dedupe",false);
 if($("#clDelDup"))$("#clDelDup").onclick=()=>{ if(confirm("把命中的重复段落全部删掉？")) clGo("dedupe",true); };
 if($("#wxAlbGo"))$("#wxAlbGo").onclick=async()=>{
  const url=$("#wxAlbUrl").value.trim(), dest="待归档/微信专辑";
  if(!url)return toast("请先粘贴专辑链接");
  if(!/album_id=/.test(url))return toast("专辑链接里要有 album_id；单篇链接请用上面的批量导入");
  $("#wxAlbGo").disabled=true; lock(true);
  try{ await api("/api/wechat/album",{method:"POST",body:JSON.stringify({url,dest})});
   toast("已开始下载整本专辑，先抓目录再逐篇下载，稍等"); dlPoll(); }
  catch(e){ toast(e.message); $("#wxAlbGo").disabled=false; lock(false); }
 };

 if(anyBusy)dlPoll();
}

/* 轮询：只就地更新日志/状态/进度，不重建页面，避免清掉已输入内容 */

kbRegister({key:"wx",render:()=>vImport("wx")});
kbRegister({key:"yq",render:()=>vImport("yq")});
