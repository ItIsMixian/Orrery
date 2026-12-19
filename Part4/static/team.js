let filterOwner='', editOrder=null, boardKey='';
function openDelivery(r){
  tab=r.verdict?'verdict':r.blocked?'blocked':'pending';
  byId('lane').value='';
  selected=key(r);render();location.hash='reviews';
}
function editTask(order){
  editOrder=order;
  byId('caption').textContent=order?'Edit assignment':'Assign task';
  byId('subject').value=order?.title||'';
  byId('assignee').innerHTML=data.agents.map(a=>`<option value="${a.id}">${esc(a.name)}</option>`).join('');
  byId('assignee').value=order?.owner_id||data.agents.find(a=>a.name===filterOwner)?.id||data.agents[0].id;
  byId('stage').value=order?.phase||'Assigned';
  byId('stage').onchange=()=>byId('assignee').disabled=byId('stage').value==='Backlog';byId('stage').onchange();byId('editor').showModal();
}
function drawTeam(){
  const {items,orders,agents}=data;
  const phase=byId('phase').value;
  const hash=JSON.stringify([items,orders,agents,filterOwner,phase]);
  if(boardKey===hash)return;
  boardKey=hash;
  const plans=orders.filter(o=>o.phase!=="Backlog").map(o=>({...o,owner:agents.find(a=>a.id===o.owner_id).name,readable_code:'P'+o.id}));
  const ranked=[...items].sort((a,b)=>Number(b.pending)-Number(a.pending)||b.next.length-a.next.length||b.size-a.size);
  const jobs=[...plans,...ranked.map(r=>({...r,phase:verdictNames[r.verdict]||(r.blocked?'Blocked':r.pending?'Ready':'Waiting')}))];
  const active=j=>!['Accepted','Rejected','Completed'].includes(j.phase);
  const icon=name=>`<span class="glyph ${name==='Claude'?'amber':'blue'}">${name==='Claude'?'✳':'⌘'}</span>`;
  byId('agents').innerHTML=agents.map((a,i)=>{
    const list=jobs.filter(j=>j.owner===a.name&&active(j)),n=list.length;
    const ready=list.filter(j=>j.pending).length, blocked=list.filter(j=>j.blocked).length;
    return `<button class="agent" aria-pressed="${a.name===filterOwner}" data-agent="${i}"><span>${icon(a.name)}${esc(a.name)}<b>${n} open</b></span>
      <div class="strip">${list.map(j=>`<i class="${j.pending?'ready':j.blocked?'stuck':'other'}"></i>`).join('')}</div>
      <small>${[ready+' ready',blocked?blocked+' blocked':'',...['Assigned','In progress','Changes requested'].map(s=>{const count=list.filter(j=>j.phase===s).length;return count?count+' '+(s==='Changes requested'?'rework':s.toLowerCase()):''})].filter(Boolean).join(' · ')}</small></button>`;
  }).join('');
  document.querySelectorAll('[data-agent]').forEach(b=>b.onclick=()=>{const name=agents[b.dataset.agent].name;filterOwner=filterOwner===name?'':name;drawTeam()});
  const visible=jobs.filter(j=>(!filterOwner||j.owner===filterOwner)&&(!phase||j.phase===phase));
  const first=visible.find(j=>j.pending);
  byId('priority').innerHTML=first?`<button id="focus"><span><small>NEXT REVIEW &nbsp; / &nbsp; ${esc(first.owner)}</small><strong>${esc(first.title)}</strong>
    <span>${first.next.length?'Approval unlocks '+esc(first.next.join(', ')):first.size+' changed lines · '+(lane(first)?lane(first)+' owner review':'Awaiting classification')}</span></span><b>→</b></button>`:'';
  if(first)byId('focus').onclick=()=>openDelivery(first);
  byId('jobs').innerHTML=visible.map((j,i)=>`<button class="job" data-job="${i}"><span class="jobtitle">${esc(j.title)}<small>${esc(j.readable_code)} · ${j.id?'Assignment':j.blocked?'Waiting on '+esc(j.blockers.join(', ')):j.next.length&&j.pending?'Unblocks '+j.next.length:j.size+' changed lines'}</small></span><span class="who">${icon(j.owner)}${esc(j.owner)}</span><span class="state ${j.pending?'ready':j.blocked?'stuck':active(j)?'other':''}">${esc(j.phase)}</span><span>›</span></button>`).join('')||'<p class="blank">No matches. Change the status or clear the agent filter.</p>';
  document.querySelectorAll('[data-job]').forEach(b=>b.onclick=()=>{const j=visible[b.dataset.job];j.id?editTask(j):openDelivery(j)});
}
document.addEventListener('DOMContentLoaded',()=>{
  byId('phase').onchange=drawTeam;
  byId('create').onclick=()=>{if(data)editTask(null)};
  byId('cancel').onclick=()=>byId('editor').close();
  byId('assignment').onsubmit=async e=>{
    e.preventDefault();
    const button=e.submitter;button.disabled=true;
    try{
      await post('/orders',{id:editOrder?.id,revision:editOrder?.revision,title:byId('subject').value,owner_id:byId('assignee').value,phase:byId('stage').value});
      byId('editor').close();location.hash=byId('stage').value==='Backlog'?'later':'team';filterOwner='';byId('phase').value='';await load();notify('Assignment saved');
    }catch(err){byId('editor').close();notify(err.message)}
    finally{button.disabled=false}
  };
});


