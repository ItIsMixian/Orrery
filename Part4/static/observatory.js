let pageName='verify', library=null, doc='0083', focusKey='',showClosed=false,lastView='',libraryError=false;
const sections=['verify','graph','docs','later'];
function showPage(page){
  pageName=page;window.scrollTo(0,0);byId('scope').textContent='Local demo';for(const id of sections)if(id!==page)byId(id).replaceChildren();
  for(const id of [...sections,'team'])byId(id).hidden=id!==page;
  byId('pagehead').hidden=!['reviews','models'].includes(page);
  document.querySelector('.finder').hidden=!sections.includes(page);
  byId('search').value='';
  lastView='';observatory();
}
async function readDocs(){
  try{
    const res=await fetch('/library');if(!res.ok)throw Error();
    library=await res.json();libraryError=false;
  }catch{libraryError=true}
  observatory();
}
const titles={'0083':'When a closed task looks unfinished','0078':'Choose stable evidence','0067':'When a prior closure still applies','0062':'Who can accept a delivery?','0077':'Progress records and mismatches','back':'Unscheduled work'};
const docID=d=>d.path.split('/').pop().slice(0,4);
const labelDoc=id=>id==='back'?'Backlog':'ADR-'+id;
const stamp=x=>new Date(x).toLocaleString('en-US',{month:'short',day:'numeric',hour:'numeric',minute:'2-digit'});
function stateOf(r){
  return verdictNames[r.verdict]||(r.blocked?'Waiting on '+r.blockers.join(', '):r.pending?'Review needed':'Waiting');
}
function observatory(){
  if(!data||!sections.includes(pageName))return;
  const el=byId(pageName),q=byId('search').value.toLowerCase().trim();
  const sig=JSON.stringify([pageName,q,focusKey,showClosed,doc,library?.rev,libraryError,data.items,data.orders]);
  if(sig===lastView)return;lastView=sig;
  const matches=s=>s.toLowerCase().includes(q);
  const all=data.items, rows=all.filter(r=>matches([r.readable_code,r.title,r.owner,r.commit_sha,r.summary,r.scope,...r.files.map(f=>f.path)].join(' ')));
  const tasks=rows.filter(r=>showClosed||!['accepted','rejected'].includes(r.verdict));
  const ready=tasks.filter(r=>r.pending).sort((a,b)=>b.next.length-a.next.length||b.size-a.size);
  const active=tasks.find(r=>key(r)===focusKey)||ready[0]||tasks[0];
  const docs=(library?.docs||[]).filter(d=>matches([d.path,titles[docID(d)],d.body].join(' '))).reverse();
  const ideas=data.orders.filter(x=>x.phase==='Backlog'&&matches(x.title));
  const empty='<p class="empty">No matches in this view.</p>';
  const history=`<button id="history" class="chip">${showClosed?'Hide closed':'Show closed'} · ${rows.length-rows.filter(r=>!['accepted','rejected'].includes(r.verdict)).length}</button>`;
  const pick=(r,body)=>`<button class="pick ${active===r?'picked':''}" data-pick="${esc(key(r))}" aria-pressed="${r===active}">${body}</button>`;
  const title=(text,extra='')=>`<div class="sectionhead"><h1>${text}</h1>${extra}</div>`;
  const detail=r=>!r?'':`<article class="trace"><div class="kicker">${esc(r.owner)} &nbsp; / &nbsp; ${esc(r.readable_code)} · V${r.version_no}</div>
  <h2>${esc(r.title)}</h2><p class="why">${esc(stateOf(r))}${r.pending&&r.next.length?' · Approval unlocks '+esc(r.next.join(', ')):''}</p>
  <ol><li><b>Scope ${r.scope_rev_no} · ${r.authorized?'Authorized':'No authorization found'}</b><p>${esc(r.scope)}</p></li>
  <li><b>Delivered · ${r.files.length} files</b><p><code>${esc(r.commit_sha.slice(0,10))}</code> · ${stamp(r.delivered_at)}</p></li>
  ${(r.tests||[]).map(t=>`<li class="${t.result==='pass'?'':'warn'}"><b>Test ${t.no} · ${esc(t.result)}</b><p>${esc(t.suite)} · ${stamp(t.at)}</p></li>`).join('')}
  <li class="${r.verdict==='accepted'?'':'warn'}"><b>Review · ${r.verdict?verdictNames[r.verdict]:'No verdict yet'}</b><p>${r.verdict?stamp(r.reviewed_at)+' '+esc(r.summary):r.blocked?'Depends on '+esc(r.blockers.join(', ')):esc(r.label||'Awaiting classification')}</p></li></ol>
  <button class="primary" id="inspect">${r.pending?'Review changes':'View delivery'} →</button></article>`;
  if(pageName==='verify'){
    const stages=[['Scope',r=>r.authorized],['Delivered',r=>!!r.commit_sha],['Tested',r=>r.test==='pass'],['Accepted',r=>r.verdict==='accepted']];
    el.innerHTML=title('Verification',history)+`<div class="split"><div>
    <div class="brief"><b>${ready.length} awaiting review</b><span>${tasks.filter(r=>r.blocked).length} blocked</span></div>
    <div class="matrix"><div class="lineup legend"><span>Delivery</span>${stages.map(([n])=>'<span>'+n+'</span>').join('')}</div>
    ${tasks.map(r=>pick(r,`<span class="lineup"><span><b>${esc(r.title)}</b><small>${esc(r.readable_code)} · ${esc(stateOf(r))}</small></span>${stages.map(([n,test],i)=>`<i class="s${i} ${test(r)?'yes':''}" aria-label="${n} ${test(r)?'yes':'no'}" title="${n} · ${test(r)?'recorded':'not established'}"></i>`).join('')}</span>`)).join('')||'<p class="empty">No open deliveries. Try Show closed or clear your search.</p>'}</div>
    <p class="hint">Open circles indicate missing or unmet evidence. Select a row for the full record.</p>
    <button class="link" data-doc="0083">Why can a closed task look unfinished? &nbsp; ADR-0083 ↗</button></div>${detail(active)}</div>`;
  }else if(pageName==='graph'){
    const connected=all.filter(r=>r.upstream.length);
    const node=r=>pick(r,`<code>${esc(r.readable_code)} · ${esc(r.owner)}</code><b>${esc(r.title)}</b><small>${esc(stateOf(r))}</small>`);
    const edges=connected.flatMap(r=>r.upstream.map(id=>[all.find(u=>u.readable_code===id),r])).filter(([a,b])=>a&&(tasks.includes(a)||tasks.includes(b)));
    const solo=tasks.filter(r=>!edges.some(pair=>pair.includes(r)));
    el.innerHTML=title('Task graph',history)+`<div class="split"><div class="network"><h3>Prerequisite → dependent</h3>
    ${edges.map(([a,b])=>`<div class="edge">${node(a)}<span class="${b.blockers.includes(a.readable_code)?'wait':''}">${b.blockers.includes(a.readable_code)?'blocks':'cleared'}<strong>→</strong></span>${node(b)}</div>`).join('')||'<p class="hint">No linked tasks in view.</p>'}
    <h3>Independent work</h3><div class="solo">${solo.map(node).join('')||empty}</div></div>${detail(active)}</div>`;
  }else if(pageName==='docs'){
    const d=docs.find(x=>docID(x)===doc)||docs[0];
    el.innerHTML=title('Project memory')+`<div class="reader"><div>${docs.map(x=>`<button data-doc="${docID(x)}" class="pick ${x===d?'picked':''}"><code>${labelDoc(docID(x))}</code><b>${esc(titles[docID(x)])}</b></button>`).join('')||(libraryError?'Unable to load local documents.':library?empty:'Reading local Git…')}</div>
    ${d?`<article><div class="kicker">GIT · ${library.rev.slice(0,8)}</div><h2>${esc(titles[docID(d)])}</h2>
    ${docID(d)==='0083'?'<p class="why">Q4 was accepted on September 18. A navigation edit to an upstream plan changed its digest. The scope stayed the same. Check what changed before reopening the task.</p><button class="link" data-doc="0078">Earlier warning · ADR-0078 →</button>':''}
    <p class="path">${esc(d.path)}</p><div class="source" lang="zh">${d.body.split('\n').map(line=>/^#+ /.test(line)?'<h3>'+esc(line.replace(/^#+ /,''))+'</h3>':'<p>'+esc(line)+'</p>').join('')}</div></article>`:''}</div>`;
  }else{
    el.innerHTML=title('Backlog','<button class="primary" id="idea">＋ Add idea</button>')+`<p class="hint">Unscheduled ideas stay out of agent workloads until assigned.</p>
    ${ideas.map((o,i)=>`<button class="pick" data-idea="${i}"><b>${esc(o.title)}</b><small>Unassigned · Edit or schedule →</small></button>`).join('')||'<p class="empty">No unscheduled ideas in this view.</p>'}
    <button class="link" data-doc="back">Read the original Orrery backlog ↗</button>`;
    byId('idea').onclick=()=>{editTask(null);byId('caption').textContent='Add idea';byId('stage').value='Backlog';byId('stage').onchange()};
    el.querySelectorAll('[data-idea]').forEach(b=>b.onclick=()=>editTask(ideas[b.dataset.idea]));
  }
  el.querySelectorAll('[data-pick]').forEach(button=>{
    button.onclick=()=>{
      const id=button.dataset.pick;
      if(!tasks.some(r=>key(r)===id)){showClosed=true;byId('search').value=''}
      focusKey=id;
      lastView='';
      observatory();
      if(innerWidth<850)el.querySelector('.trace')?.scrollIntoView({block:'center'});
    };
  });
  el.querySelectorAll('[data-doc]').forEach(b=>b.onclick=()=>{doc=b.dataset.doc;if(pageName!=='docs')navigate('docs');else{observatory();if(innerWidth<850)el.querySelector('article')?.scrollIntoView()}});
  if(byId('history'))byId('history').onclick=()=>{showClosed=!showClosed;observatory()};
  if(byId('inspect'))byId('inspect').onclick=()=>openDelivery(active);
}
document.addEventListener('DOMContentLoaded',()=>{
  byId('search').oninput=()=>{observatory();byId('scope').textContent=byId('search').value?'In this view':'Local demo'};
  document.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'&&!byId('editor').open){e.preventDefault();if(!sections.includes(pageName))navigate('verify');byId('search').focus()}});
  readDocs();
});

