let metrics, fetching=false, who='', date='', sid='';
const fmt=n=>n.toLocaleString('en-US'), total=(list,i)=>list.reduce((n,r)=>n+r[i],0);
const day=t=>new Date(t*1000).toISOString().slice(0,10);
const uniq=(rows,i)=>new Set(rows.map(r=>r[i])).size;
async function refreshActivity(){
 if(fetching)return;
 fetching=true;
 try{
   const res=await fetch('/activity',{cache:'no-store'});
   if(!res.ok)throw Error();
   metrics=await res.json();
   for(const r of metrics.points)r.day=day(r[2]);
   showMetrics();
 }catch{byId('activity').textContent='Activity unavailable. Select Activity to retry.'}
 finally{fetching=false}
}
function showMetrics(){
 const {points,days,sample}=metrics;
 const options=['','Claude','Codex'];
 const pool=points.filter(r=>!who||r[0]===who);
 const daily=new Map();
 for(const r of pool)daily.set(r.day,(daily.get(r.day)||0)+r[8]);
 const dates=[...daily.keys()], peak=Math.max(...daily.values(),1);
 const rows=pool.filter(r=>!date||r.day===date);
 const sessions=[...new Set(rows.map(r=>r[1]))].map(id=>{
   const group=rows.filter(r=>r[1]===id);
   return {id,name:group[0][0],group,out:total(group,8),calls:total(group,4),windows:uniq(group,2)};
 }).sort((a,b)=>b.out-a.out);
 const cur=sessions.find(s=>s.id===sid)||sessions[0];
 const stats=[['Sessions',sessions.length],['Responses',total(rows,4)],['Output tokens',total(rows,8)],['Tool calls',total(rows,9)]];
 const count=days.reduce((n,d)=>n+d[2],0), code=days.filter(d=>d[1]==='Code').reduce((n,d)=>n+d[2],0);
 const first=dates[0],last=dates.at(-1);
 const span=dates.length?1+Math.round((Date.parse(last)-Date.parse(first))/86400000):0;
 const models=cur?[...new Set(cur.group.filter(r=>r[4]).map(r=>r[3]))]:[];
 const focusDay=date||cur?.group.at(-1).day;
 const hours=Array.from({length:24},(_,i)=>i);
 byId('activity').innerHTML=`
 <div class="sectionhead"><h1>Engineering activity</h1><button id="refreshData" class="chip">Refresh</button></div>
 <div class="actbar"><div>${options.map(a=>`<button data-who="${a}" class="${a===who?'chosenAgent':''}">${a||'All agents'}</button>`).join('')}</div>
 <small>${sample?'Synthetic sample':'Local usage snapshot'} · UTC</small></div>
 <div class="kpis">${stats.map(([k,n])=>`<div><small>${k}</small><strong>${fmt(n)}</strong></div>`).join('')}</div>
 <div class="gridA"><article><div class="stats"><h3>Daily output</h3><button id="resetDate">${date?date+' ×':'All days'}</button></div>
 <div class="chart">${Array.from({length:span},(_,i)=>{
   const d=new Date(Date.parse(first)+86400000*i).toISOString().slice(0,10), n=daily.get(d);
   return n===undefined?'<i></i>':`<button style="--v:${Math.max(2,n*100/peak)}%" data-date="${d}" title="${d} · ${fmt(n)} output tokens" aria-label="${d} · ${fmt(n)} output tokens" class="${d===date?'marked':''}"></button>`;
 }).join('')}</div><div class="stats"><small>${first||'No observations'}</small><small>${last||''}</small></div>
 <p class="hint">Select a bar to filter sessions. Blank days have no recorded events.</p></article>
 <article><div class="stats"><h3>Git change profiles</h3><button id="goModel">Model ↗</button></div>
 <h2>${fmt(count)} commits</h2><div class="mix"><i style="width:${count?100*code/count:0}%"></i></div>
 <div class="stats"><span>Code & tests</span><b>${fmt(code)}</b></div><div class="stats"><span>Documentation</span><b>${fmt(count-code)}</b></div>
 <p class="hint">All non-merge history · K-means. Commits have no verified session links.</p></article></div>
 <article class="heat"><div class="stats"><h3>Session timeline</h3><small>${focusDay||''} UTC</small></div>
 ${options.slice(1).map(a=>`<div class="hour"><span>${a}</span>${hours.map(h=>{
 const n=uniq(points.filter(r=>r.day===focusDay&&r[0]===a&&Math.floor(r[2]/3600)%24===h),2);
 return `<i class="${a}" title="${a} · ${h}:00 UTC · ${n} observed bins" style="opacity:${n?.32+.68*n/12:.07}"></i>`}).join('')}</div>`).join('')}
 <div class="hour"><span></span>${hours.map(h=>`<small>${h%6===0?String(h).padStart(2,'0'):''}</small>`).join('')}</div>
 <p class="hint">Both agents · ${date?'Selected date':'Last observed day of the selected session'}. Brightness counts five-minute windows with activity, not working time.</p></article>
 <div class="gridA"><article><h3>Sessions by output</h3><div class="scrollA">${sessions.map((s,i)=>`<button data-sess="${i}" class="srow ${s===cur?'current':''}"><span>${s.name} <code>${s.id.slice(0,6)}</code></span><i><b style="width:${100*s.out/Math.max(1,sessions[0].out)}%"></b></i><span>${fmt(s.out)}</span></button>`).join('')}</div></article>
 ${cur?`<article id="sessionInfo"><div class="kicker">${cur.name} / ${cur.id.slice(0,6)}</div><h2>${fmt(cur.out)} output tokens</h2>
 <p class="muted">${models.map(esc).join(' · ')||'No model record'}</p>
 ${[['Responses',cur.calls],['Tool calls',total(cur.group,9)],['Cache reads',total(cur.group,6)],['Observed 5-min windows',cur.windows]].map(([k,v])=>`<div class="stats"><span>${k}</span><b>${fmt(v)}</b></div>`).join('')}
 <button id="investigate" class="primary">Add to investigation backlog →</button>
 </article>`:''}</div>
 <p class="hint">Usage is a measure of activity. Cost, active labor time and accepted work per session are unknown. Sessions can span several days. Cached reads are shown separately.</p>`;
 document.querySelectorAll('[data-who]').forEach(b=>b.onclick=()=>{who=b.dataset.who;date=sid='';showMetrics()});
 document.querySelectorAll('[data-date]').forEach(b=>b.onclick=()=>{date=date===b.dataset.date?'':b.dataset.date;sid='';showMetrics()});
 document.querySelectorAll('[data-sess]').forEach(b=>b.onclick=()=>{const y=b.parentNode.scrollTop;sid=sessions[b.dataset.sess].id;showMetrics();document.querySelector('.scrollA').scrollTop=y;if(innerWidth<760)byId('sessionInfo').scrollIntoView()});
 byId('resetDate').onclick=()=>{date='';showMetrics()};
 byId('refreshData').onclick=refreshActivity;
 byId('goModel').onclick=()=>navigate('models');
 if(cur)byId('investigate').onclick=()=>{
    if(!data)return;
    editTask(null);byId('stage').value='Backlog';byId('stage').onchange();
    byId('caption').textContent='Investigate session';
    byId('subject').value='Check '+cur.name+' '+cur.id+' · '+(date||'all days')+' · '+fmt(cur.out)+' output tokens. Verify scope and delivery before attributing effort.';
 };
}


