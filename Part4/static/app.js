const byId = id => document.getElementById(id);
const escapeText = value => String(value ?? '').replace(/[&<>"']/g, ch =>
  ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
const verdictNames = {accepted:'Accepted', needs_rework:'Changes requested', rejected:'Rejected'};
let data, selected, lastDetail, tab = 'pending', saving = false, sequence = 0, timer;
const drafts = new Map();
const key = row => [row.task_id,row.scope_rev_no,row.version_no,row.commit_sha].join('/');
function notify(text) {
  byId('notice').innerText = text;
  byId('notice').hidden = false;
  clearTimeout(timer);
  timer = setTimeout(() => byId('notice').hidden = true, 3500);
}
function navigate(page) {
  byId('recap').hidden=page!=='recap';if(page==='recap')showRecap();
  showPage(page);byId("activity").hidden=page!=="activity";if(page==="activity")refreshActivity();
  byId('reviews').hidden = page !== 'reviews';
  byId('models').hidden = page !== 'models';
  byId('title').textContent = page === 'reviews' ? 'Review desk' : 'Model history';
  document.querySelectorAll('nav button').forEach(b => b.classList.toggle('active',b.dataset.page === page));
}
document.querySelectorAll('[data-page]').forEach(b => b.onclick = () => location.hash==="#"+b.dataset.page?navigate(b.dataset.page):location.hash=b.dataset.page);
const esc=escapeText;
const lane=r=>!r.label?'':r.label.startsWith('Code')?'Code':'Docs';
function prepare(items){
  for(const r of items){
    r.blocked=!r.verdict && !r.pending && r.blockers.length>0;
    r.next=items.filter(x=>!x.verdict && x.blockers.length===1 && x.blockers[0]===r.readable_code).map(x=>x.title);
    r.size=r.files.reduce((n,f)=>n+(+f.added||0)+(+f.removed||0),0);
  }
}
function chooseTab(t){
  tab=t; selected=null; byId('lane').value='';render();
}
document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>chooseTab(b.dataset.tab));
for(const id of ['lane','order'])byId(id).onchange=()=>{selected=null;render()};
function render(){
  if(!data)return;
  const current=data.history[0], items=data.items;
  prepare(items);drawTeam();observatory();
  const order=byId('order').value;
  const rows=items.filter(r=>r[tab] && (tab!=='pending'||!byId('lane').value||lane(r)===byId('lane').value));
  if(tab==='pending') rows.sort((a,b)=>order==='small'?a.size-b.size:order==='large'?b.size-a.size:b.next.length-a.next.length||b.size-a.size);
  if(tab==='verdict')rows.sort((a,b)=>Date.parse(b.reviewed_at)-Date.parse(a.reviewed_at));
  const row=rows.find(r=>key(r)===selected)||rows[0];
  selected=row?key(row):null;
  for(const [id,k] of [['np','pending'],['nb','blocked'],['nr','verdict']])byId(id).textContent=items.filter(r=>r[k]).length;
  byId('filters').hidden=tab!=='pending';
  document.querySelectorAll('[data-tab]').forEach(b=>b.classList.toggle('active',b.dataset.tab===tab));
  byId('status').textContent=data.busy?'Checking Git…':'K-means  /  '+current.total.toLocaleString('en-US')+' commits';
  byId('error').textContent=data.error||'';
  byId('sync').disabled=data.busy;
  const html=rows.map((r,i)=>`<button class="item ${r===row?'chosen':''}" data-index="${i}">
    <span class="itemtop"><code>${esc(r.readable_code)} · v${r.version_no}</code><em>${verdictNames[r.verdict] || (r.blocked?'Waiting on '+esc(r.blockers.join(', ')):r.next.length?'Unblocks '+r.next.length:lane(r)?lane(r)+' owner':'Classifying…')}</em></span>
    <strong>${esc(r.title)}</strong><small>${r.files.length} file${r.files.length===1?'':'s'} &nbsp;·&nbsp; ${r.size} changed lines</small></button>`).join('') || '<p class="blank">'+(tab==='pending'?'No matching deliveries.':tab==='blocked'?'No open dependencies.':'No decisions yet.')+'</p>';
  if(byId('list').innerHTML!==html) byId('list').innerHTML=html;
  document.querySelectorAll('[data-index]').forEach(b=>b.onclick=()=>{selected=key(rows[+b.dataset.index]);render();if(innerWidth<760)byId('detail').scrollIntoView()});
  let picker=byId('picker');
  if(!picker){
    picker=document.createElement('select');
    picker.id='picker';
    picker.setAttribute('aria-label','Choose delivery');
    byId('list').before(picker);
    picker.onchange=()=>{selected=picker.value;render()};
  }
  const options=rows.map((r,i)=>`<option value="${esc(key(r))}">${i+1} / ${rows.length}   ·   ${esc(r.readable_code)}   ${esc(r.title)}</option>`).join('');
  if(picker.innerHTML!==options)picker.innerHTML=options;
  picker.hidden=!rows.length;
  picker.value=selected||'';
  const signature=JSON.stringify([tab,row,order]);
  if(signature!==lastDetail&&!saving){lastDetail=signature;drawDetail(row);}

byId('models').innerHTML=`
    <p class="eyebrow">K-MEANS · TWO PROFILES</p><h2>Automatic retraining</h2>
    <p>Orrery checks the local Git branch every minute. When its commit changes, the model learns from the updated non-merge history. A new model goes live after validation and queue scoring.</p>
    <p class="muted">Last check: ${data.checked?new Date(data.checked).toLocaleString('en-US'):'In progress'} · Current session</p>
    <table><thead><tr><th>Source</th><th>Commits</th><th>Silhouette</th><th>Activated</th></tr></thead>
    <tbody>${data.history.map((m,i)=>`<tr><td><code>${m.source.slice(0,8)}</code> ${i===0?'<span class="pass">Active</span>':''}</td><td>${m.total.toLocaleString('en-US')}</td><td>${m.score??'—'}</td><td>${m.at?new Date(m.at).toLocaleString('en-US'):'Bundled baseline'}</td></tr>`).join('')}</tbody></table>
    <p class="muted">Silhouette describes how well the two groups separate on the training data. The model uses file counts and lines added or removed. The reviewer decides whether to accept each version.</p>`;
}
function drawDetail(r){
  const panel=byId('detail');
  if(!r){panel.innerHTML='<h2>No delivery selected</h2><p>Choose another queue or reviewer.</p>';return}
  const sorted=r.files.map((f,i)=>({...f,i,n:(+f.added||0)+(+f.removed||0)})).sort((a,b)=>b.n-a.n);
  const file=sorted[0], basename=f=>esc(f.path.split('/').pop());
  const owner=r.blocked?'Review on hold':lane(r)==='Docs'?'Docs owner':lane(r)?'Code owner':'Classifying…';
  const message=r.blocked?'Waiting for '+esc(r.blockers.join(', ')):r.verdict?verdictNames[r.verdict]:r.next.length?'Accept to unblock '+r.next.length+' review'+(r.next.length===1?'':'s'):'No immediate unlocks';
  const changes=sorted.map(f=>`<details data-file="${f.i}"><summary><span class="chev">›</span><code title="${esc(f.path)}">${basename(f)}</code><span class="add">+${f.added}</span><span class="del">−${f.removed}</span><span class="meter"><i style="width:${100*(+f.added||0)/(file.n||1)}%"></i><i style="width:${100*(+f.removed||0)/(file.n||1)}%"></i></span></summary><div class="path">${esc(f.path)}</div><pre>Loading diff…</pre></details>`).join('');
  panel.innerHTML=`<div class="meta"><code>${esc(r.owner)} · TASK ${esc(r.readable_code)} &nbsp; / &nbsp; V${r.version_no}</code> <span>${r.test==='pass'?'✓ Tests passed':'Test: '+esc(r.test)}</span></div>
  <h2>${esc(r.title)}</h2>
  <div class="byline"><code>${r.commit_sha.slice(0,8)}</code> · Scope ${r.scope_rev_no} &nbsp; / &nbsp; ${owner} <small></small></div>
  <div class="impact"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="5" cy="12" r="3"/><path d="M8 12h3V5h5m-5 7v7h5"/><circle cx="19" cy="5" r="3"/><circle cx="19" cy="19" r="3"/></svg><div><strong>${message}</strong>
  <div>${r.next.length&&r.pending?esc(r.next.join(' · ')):r.blocked?'The prerequisite needs approval first.':r.verdict?esc(r.reviewed_at):file?'Largest change: '+basename(file)+' · '+file.n+' lines':''}</div></div></div>
  <div class="stats"><h3>Changed files · ${sorted.length}</h3><button id="expand">Expand all</button></div><div class="files">${changes}</div>
  ${r.verdict?'<h3>Review note</h3><p class="note">'+esc(r.summary||'No note added.')+'</p>':r.blocked?'<button class="primary" id="back">View ready tasks →</button>':
  `<label for="note">Review note</label><textarea id="note" rows="2" maxlength="1500" placeholder="What should the author change or verify?"></textarea>
  <div class="actions"><button class="reject" data-choice="rejected">Reject</button><button class="outline" data-choice="needs_rework">Request changes</button><button class="primary" data-choice="accepted">Accept version &nbsp; ✓</button></div>`}`;
  const all=[...panel.querySelectorAll('details')];
  byId('expand').onclick=()=>{const open=all.some(d=>!d.open);all.forEach(d=>d.open=open)};
  all.forEach(d=>d.ontoggle=async()=>{
    const expand=panel.querySelector('#expand');
    if(!d.isConnected)return;
    expand.textContent=all.every(x=>x.open)?'Collapse all':'Expand all';
    if(!d.open||d.dataset.loaded)return;
    const pre=d.querySelector('pre');
    try{
      const res=await fetch('/patch/'+r.commit_sha+'/'+d.dataset.file);
      if(!res.ok)throw Error();
      const {patch}=await res.json();
      const lines=patch.split('\n'),start=lines.findIndex(l=>l.startsWith('@@'));
      pre.innerHTML=start<0?esc(patch||'No text diff available.'):lines.slice(start).map(l=>'<span class="'+(l.startsWith('+')?'plus':l.startsWith('-')?'minus':l.startsWith('@@')?'hunk':'')+'">'+esc(l)+'</span>').join('');
      d.dataset.loaded='1';
    }catch{pre.textContent='Diff unavailable. Reopen to retry.'}
  });
  if(r.blocked)byId('back').onclick=()=>chooseTab('pending');
  if(r.pending){
    const note=byId('note');
    note.value=drafts.get(key(r))||'';
    note.oninput=()=>drafts.set(key(r),note.value);
    panel.querySelectorAll('[data-choice]').forEach(b=>b.onclick=()=>submit(r,b.dataset.choice,note.value));
  }
}

async function post(path,body) {
  const response=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json','X-Review-Token':token},body:JSON.stringify(body)});
  if (!response.ok) throw new Error((await response.json()).error || 'Request failed');
}
async function submit(row,verdict,note) {
  if(saving) return;
  saving=true;
  document.querySelectorAll('[data-choice]').forEach(b=>b.disabled=true);
  try {
    const {task_id,version_no,scope_rev_no,commit_sha}=row;
    await post('/review',{task_id,version_no,scope_rev_no,commit_sha,verdict,note});
    drafts.delete(key(row));
    notify(verdictNames[verdict]+' · '+row.readable_code);
  } catch(e) { notify(e.message); }
  finally { saving=false;lastDetail=null;await load(); }
}
async function load() {
  const id=++sequence;
  try {
    const response=await fetch('/state',{cache:'no-store'});
    if(!response.ok) throw new Error();
    const result=await response.json();
    if(id===sequence){data=result;render();if(pageName==="activity"&&metrics?.model!==data.history[0].id)refreshActivity();}
  } catch {byId('error').textContent='Cannot reach the local review service. Retrying…';}
}
byId('sync').onclick=async()=>{
  try {await post('/sync',{});notify('Checking the latest Git revision');await load();}
  catch(e){notify(e.message);}
};
load();
setInterval(load,5000);




document.title='Orrery · Engineering activity';
const homeLink=document.createElement('a');
homeLink.textContent='Orrery';
homeLink.href='#activity';
homeLink.referrerPolicy='no-referrer';
homeLink.className='nativeLink';
document.querySelector('.brand').replaceChildren(homeLink);
const lab=document.createElement('div');
lab.className='labLabel';
lab.textContent='PART IV   /   Local demo · Simulated tasks and approvals';
document.querySelector('main').prepend(lab);
const entry=()=>navigate(['activity','recap','team','models','verify','reviews','graph','later','docs'].includes(location.hash.slice(1))?location.hash.slice(1):'activity');
window.addEventListener('hashchange',entry);
entry();

