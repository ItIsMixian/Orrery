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
 <div class="sectionhead"><h1>Engineering activity</h1><button id="dailyReport" class="chip">View recap →</button><button id="refreshData" class="chip">Refresh</button></div>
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
 byId('dailyReport').onclick=()=>{recapDay=date||dates.at(-1);recapWeek=false;location.hash='recap'};
 byId('refreshData').onclick=refreshActivity;
 const place=document.createElement('div');
 byId('activity').querySelector('.kpis').after(place);
 followupPanel(place,date||[...dates].sort().at(-1),'activity');
 byId('goModel').onclick=()=>location.hash='models';
 if(cur)byId('investigate').onclick=()=>{
    if(!data)return;
    editTask(null);byId('stage').value='Backlog';byId('stage').onchange();
    byId('caption').textContent='Investigate session';
    byId('subject').value='Check '+cur.name+' '+cur.id+' · '+(date||'all days')+' · '+fmt(cur.out)+' output tokens. Verify scope and delivery before attributing effort.';
 };
}



// Each entry points to one chosen Git revision and the model that scored it.
function followupPanel(host,day,origin,initialSha=null,expectedModel=null){
 if(!day)return;
 const root=document.createElement('section');
 root.className='follow';
 host.append(root);
 const zh=document.documentElement.lang.startsWith('zh'),t=(z,u)=>zh?z:u;
 const safe=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
 const role=k=>k==='Code'?t('代码负责人','Code owner'):t('文档负责人','Docs owner');
 const outcomes={verified:t('已验证','Verified'),rework:t('需返工','Rework requested'),inconclusive:t('证据不足','Inconclusive')};
 const trigger=document.createElement('button');
 trigger.className='chip';trigger.textContent=t('跟进这一天的改动','Follow up on this day')+' · '+day;
 root.append(trigger);
 const box=document.createElement('div');root.append(box);
 trigger.onclick=()=>{if(box.hidden||!box.childElementCount){box.hidden=false;read()}else box.hidden=true};
 if(initialSha)trigger.click();
 async function read(){
  try{
   const res=await fetch('/followup?day='+encodeURIComponent(day),{cache:'no-store'});
   if(!res.ok)throw Error();
   const a=await res.json();
   const scope=initialSha?a.cases.filter(c=>c.day===day&&c.sha===initialSha):origin==='recap'?a.cases.filter(c=>c.day===day):a.cases;
   const open=scope.filter(c=>!c.outcome),closed=scope.filter(c=>c.outcome);
   function card(c){
    return `<section><strong>#${c.id}　${safe(c.question)}</strong>
    <small>${safe(c.day)} · ${safe(c.sha.slice(0,8))} · ${safe(c.subject)}</small>
    <small>${c.origin==='recap'?t('来自日报','Daily recap'):t('来自效能分析','Activity')} · ${t('模型建议','Suggested')} ${role(c.suggested)} → ${t('实际选择','Selected')} ${role(c.chosen)} · ${safe(c.model_id.slice(0,15))}</small>
    ${c.outcome?'<p>'+outcomes[c.outcome]+' · '+safe(c.note)+'</p>':`<form data-close="${c.id}"><select aria-label="Outcome" name="outcome" required><option value="">${t('选择核查结果','Choose outcome')}</option>${Object.entries(outcomes).map(([k,v])=>'<option value="'+k+'">'+v+'</option>').join('')}</select><input name="note" maxlength="400" required aria-label="Evidence" placeholder="${t('记录验证依据或未解决的问题','Evidence or remaining question')}"><button class="chip">${t('保存结论','Save outcome')}</button></form>`}
    </section>`;
   }
   box.innerHTML=`<p>${day} · ${safe(a.zone)} · Codex ${fmt(a.tokens)} Token · ${a.choices.length} ${t('次提交','commits')}</p>
   <small>${t('当天用量仅作背景。请手动选定要检查的提交。记录只保存在本次演示数据库，不会派单或验收。','Daily usage is context only. Choose a commit to investigate. This run stores local notes only. No dispatch or approval.')}</small>
   ${a.choices.length?`<form data-new><select aria-label="Commit" name="sha" required><option value="">${t('选择相关提交','Choose a commit')}</option>${a.choices.map(c=>'<option value="'+c.sha+'">'+c.sha.slice(0,8)+' · '+safe(c.subject)+'</option>').join('')}</select>
   <small data-reason></small><input name="question" maxlength="240" required aria-label="Question" placeholder="${t('要核实什么？例如，任务显示后能否开工？','What needs checking?')}">
   <select required aria-label="Owner" name="chosen"><option value="">${t('跟进角色','Owner')}</option><option value="Code">${role('Code')}</option><option value="Docs">${role('Docs')}</option></select>
   <button class="primary">${t('记录跟进','Save follow-up')}</button></form>`:'<p>'+t('当天没有已分类的提交。可切换日期，或等模型更新后重新打开。','No classified commit for this day. Try another day or reopen after training.')+'</p>'}
   <h4>${t('项目待核查',origin==='recap'?'Open on this day':'Open in project')} · ${open.length}</h4>${open.map(card).join('')}
   ${closed.length?'<details><summary>'+t('已记录结论','Recorded outcomes')+' · '+closed.length+'</summary>'+closed.map(card).join('')+'</details>':''}`;
   if(initialSha&&(a.model!==expectedModel||!a.choices.some(c=>c.sha===initialSha))){
    box.textContent=t('模型或提交已变化，请重新读取日报。','The commit or model changed. Reload the recap.');return;
   }
   const create=box.querySelector('[data-new]');
   if(create)create.elements.sha.onchange=()=>{
    const c=a.choices.find(x=>x.sha===create.elements.sha.value);
    create.elements.chosen.value=c?.lane||'';
    create.querySelector('[data-reason]').textContent=c?t(`改动 ${c.files} 个文件、${c.lines} 行。模型建议由${role(c.lane)}跟进，可改选。`,`${c.files} file${c.files===1?"":"s"} · ${c.lines} changed lines · Suggested ${role(c.lane)}. You can override it.`):'';
   };
   if(initialSha&&create){
    create.elements.sha.value=initialSha;
    create.elements.sha.onchange();
    for(const item of create.elements.sha.options)item.disabled=item.value!==initialSha;
    if(a.cases.some(c=>c.sha===initialSha&&c.outcome)&&box.querySelector('details'))box.querySelector('details').open=true;
   }
   for(const form of box.querySelectorAll('form'))form.onsubmit=async ev=>{
    ev.preventDefault();const btn=form.querySelector('button');btn.disabled=true;
    const body=Object.fromEntries(new FormData(form));if(form.dataset.close)body.id=form.dataset.close;
    try{
     const result=await fetch('/followup',{method:'POST',headers:{'Content-Type':'application/json','X-Review-Token':token},body:JSON.stringify({...body,model:a.model,origin,day})});
     if(!result.ok)throw Error();
     await read();
     const done=document.createElement('p');done.setAttribute('role','status');done.textContent=t('已写入 PostgreSQL','Saved to PostgreSQL');box.prepend(done);
     if(origin==='recap'&&typeof showRecap==='function'){
      await showRecap();
      notify('Saved to PostgreSQL');
      if(!body.id)byId('dayAction')?.querySelector('button')?.click();
      return;
     }
     if(body.id&&box.querySelector('details'))box.querySelector('details').open=true;
    }catch{btn.disabled=false;btn.textContent=t('未保存，核对内容或刷新','Not saved. Check or reload');}
   };
  }catch{box.textContent=t('暂时无法读取，点上方重试。','Unavailable. Click above to retry.')}
 }
}

// Day and week views share the same activity, model and human findings.
let recapDay='', recapWeek=false, recapSerial=0;
async function showRecap(){
 const root=byId('recap'),seq=++recapSerial;
 try{
  const res=await fetch('/activity',{cache:'no-store'});
  if(!res.ok)throw Error();
  const a=await res.json(),dates=[...new Set(a.points.map(r=>day(r[2])))].sort().reverse();
  if(!dates.includes(recapDay))recapDay=dates[0];
  const r=await fetch('/followup?day='+recapDay,{cache:'no-store'});
  if(!r.ok)throw Error();
  const audit=await r.json();
  if(seq!==recapSerial)return;
  if(a.model!==audit.model)throw Error();
  const monday=s=>{const x=new Date(s+'T00:00:00Z');x.setUTCDate(x.getUTCDate()-(x.getUTCDay()+6)%7);return x.toISOString().slice(0,10)};
  const include=d=>recapWeek?monday(d)===monday(recapDay):d===recapDay;
  const rows=a.points.filter(x=>include(day(x[2]))),changes=a.days.filter(x=>include(x[0]));
  const records=audit.cases.filter(x=>include(x.day)),open=records.filter(x=>!x.outcome);
  const count=total(changes,2),code=total(changes.filter(x=>x[1]==='Code'),2);
  const days=[...new Set(dates.map(x=>recapWeek?monday(x):x))];
  const focus=records.find(x=>x.outcome)||open[0];
  const role=k=>k==='Docs'?'Docs owner':'Code owner';
  const outcomes={verified:'Verified',rework:'Rework requested',inconclusive:'Inconclusive'};
  const headline=focus?esc(focus.question):count?'Which changes need a closer look?':'No classified changes in this period';
  root.innerHTML=`<div class="sectionhead"><h1>Development recap</h1><button id="reread" class="chip">Refresh</button></div>
  <div class="actbar"><div><button data-period="day" class="${recapWeek?'':'chosenAgent'}">Daily</button><button data-period="week" class="${recapWeek?'chosenAgent':''}">Weekly</button></div>
  <select aria-label="Reporting period" id="period">${days.map(d=>`<option value="${d}" ${include(d)?'selected':''}>${recapWeek?'Week of ':''}${d} · UTC</option>`).join('')}</select></div>
  <article class="takeaway"><small>${focus?esc(focus.day)+'　/　'+esc(focus.sha.slice(0,8)):'PROJECT ACTIVITY'}</small>
  <h2>${headline}</h2><p>${focus?focus.outcome?'<b>'+outcomes[focus.outcome]+'</b> · '+esc(focus.note):'Awaiting evidence from the '+role(focus.chosen).toLowerCase()+'.':'Use a commit to investigate a change. The same date alone cannot tell us who produced it.'}</p>
  ${focus?`<small>Model suggested ${role(focus.suggested)}　→　Selected ${role(focus.chosen)}　·　${esc(focus.subject)}</small>`:''}</article>
  <div class="kpis">${[['Output tokens',total(rows,8)],['Code changes',code],['Documentation',count-code],['Open follow-ups',open.length]].map(([k,n])=>`<div><small>${k}</small><strong>${fmt(n)}</strong></div>`).join('')}</div>
  <div id="dayAction"></div><div id="periodRows"></div>`;
  byId('reread').onclick=showRecap;
  root.querySelectorAll('[data-period]').forEach(b=>b.onclick=()=>{recapWeek=b.dataset.period==='week';showRecap()});
  byId('period').onchange=x=>{recapDay=dates.find(d=>(recapWeek?monday(d):d)===x.target.value);showRecap()};
  if(!recapWeek)followupPanel(byId('dayAction'),recapDay,'recap');
  const block=document.createElement('div');
  byId('dayAction').after(block);
  const period=recapWeek?Array.from({length:7},(_,n)=>new Date(Date.parse(monday(recapDay))+86400000*n).toISOString().slice(0,10)):[recapDay];
  renderChangeMix(block,period);
  const list=byId('periodRows');
  if(recapWeek){
   list.innerHTML=dates.filter(include).map(d=>`<button class="dayrow" data-rday="${d}"><b>${d}</b><span>${fmt(total(rows.filter(v=>day(v[2])===d),8))} output tokens</span><span>${total(changes.filter(v=>v[0]===d),2)} commits</span><span>${records.filter(v=>v.day===d).length} follow-up${records.filter(v=>v.day===d).length===1?'':'s'} →</span></button>`).join('');
   list.querySelectorAll('button').forEach(b=>b.onclick=()=>{recapDay=b.dataset.rday;recapWeek=false;showRecap()});
  }else list.innerHTML='<h3>Reviewer suggestions</h3>'+audit.choices.map(c=>`<div class="dayrow"><code>${esc(c.sha.slice(0,8))}</code><span>${esc(c.subject)}</span><span>${c.files} file${c.files===1?"":"s"} · ${c.lines} lines</span><span>${role(c.lane)}</span></div>`).join('');
 }catch{if(seq===recapSerial)root.innerHTML='<p>Could not load a consistent snapshot.</p><button class="chip" id="retryRecap">Retry</button>';if(byId('retryRecap'))byId('retryRecap').onclick=showRecap}
}

// Count a revision once, even if several validation sections refer to it.
function changeMix(days, snapshots, dispatch, report) {
 const model=snapshots[0]?.model;
 if(!model || snapshots.length!==days.length || snapshots.some(x=>x.model!==model)) throw Error('Inconsistent model');
 const unique=new Map(), cases=snapshots[0].cases||[];
 snapshots.forEach((x,i)=>x.choices.forEach(c=>{
  if(!['Docs','Code'].includes(c.lane)||!Number.isSafeInteger(c.lines)||c.lines<0)throw Error('Invalid change');
  if(!unique.has(c.sha))unique.set(c.sha,{...c,day:days[i],cases:cases.filter(r=>r.sha===c.sha&&r.day===days[i])});
 }));
 const list=[...unique.values()].sort((a,b)=>b.lines-a.lines||a.sha.localeCompare(b.sha));
 const sum=xs=>xs.reduce((a,c)=>a+c.lines,0);
 const groups=['Code','Docs'].map(lane=>{
  const items=list.filter(c=>c.lane===lane);
  const n=items.length,med=n?(items[Math.floor(n/2)].lines+items[Math.floor((n-1)/2)].lines)/2:0;
  return {lane,items,med,lines:sum(items)};
 });
 const unresolved=c=>c.cases.some(r=>r.outcome!=='verified');
 const compare=(a,b)=>Number(unresolved(b))-Number(unresolved(a))||b.lines-a.lines;
 const next=groups[0].items.filter(c=>!c.cases.length||unresolved(c)).sort(compare)[0];
 const topics=[];
 const aligned=dispatch && report && model==='git-v1-'+dispatch.head && dispatch.head.startsWith(report.head);
 if(aligned)for(const day of days){
  const part=report.days[day]?.parts?.['QUERY-INDEX-BOOTSTRAP'];
  if(!part)continue;
  for(const [id,v] of Object.entries(part.scopes)){
   const team=dispatch.teams.find(t=>String(t.n)===id);
   if(!team)continue;
   const links=list.filter(c=>c.day===day&&team.ids.includes(c.sha));
   const g=part.case?.groups.find(group=>group[0].includes(+id));
   topics.push({id,day,tokens:Object.values(v.roles).reduce((a,b)=>a+b,0),links,g});
  }
 }
 topics.sort((a,b)=>b.tokens-a.tokens);
 return {model,list,groups,lines:sum(list),next,topics,aligned};
}
async function renderChangeMix(host,days,report=null){
 if(!host||!days.length)return;
 const cn=document.documentElement.lang.startsWith('zh'),t=(z,u)=>cn?z:u;
 const e=escapeText,number=n=>n.toLocaleString('en-US'),percent=(x,y)=>y?(100*x/y).toFixed(1)+'%':'—';
 const label=l=>l==='Code'?t('代码与测试','Code and tests'):t('文档为主','Documentation');
 const fetchJSON=async url=>{const res=await fetch(url,{cache:'no-store'});if(!res.ok)throw Error();return res.json()};
 const id=host.dataset.run=String((Number(host.dataset.run)||0)+1);
 try{
  const [snapshots,dispatch]=await Promise.all([Promise.all(days.map(d=>fetchJSON('/followup?day='+encodeURIComponent(d)))),report?fetchJSON('/static/real-work.json').catch(()=>null):null]);
  if(!host.isConnected||host.dataset.run!==id)return;
  const a=changeMix(days,snapshots,dispatch,report);
  if(!a.list.length){host.textContent=t('该时段暂无已分类提交。','No classified commits for this period.');return}
  const code=a.groups[0],candidate=a.next,cut=a.model.replace('git-v1-','').slice(0,8);
  const explanation=code.items.length&&a.lines?t(
   `代码与测试占提交数的 ${percent(code.items.length,a.list.length)}，占增删行数的 ${percent(code.lines,a.lines)}。`,
   `Code and test changes account for ${percent(code.items.length,a.list.length)} of commits and ${percent(code.lines,a.lines)} of lines changed.`):'';
  const focus=candidate?a.topics.filter(g=>g.links.some(c=>c.sha===candidate.sha)):[];
  const action=candidate?.cases.some(c=>c.outcome==='rework')?t('核对返工结果','Check rework'):candidate?.cases.some(c=>c.outcome==='inconclusive')?t('补充验证','Missing evidence'):candidate?.cases.length?t('继续核查','Open question'):t('建议优先核查','Check first');
  const row=(g)=>`<div class="mixRow"><span>${label(g.lane)}</span><b>${g.items.length}</b><span class="mixTrack"><i style="width:${100*g.lines/(a.lines||1)}%"></i></span><b>${number(g.lines)}</b><span>${number(g.med)}</span></div>`;
  const one=c=>`<button type="button" class="mixChange" data-change="${c.sha}"><span>${e(c.subject)}</span><small>${c.day.slice(5)} · ${number(c.lines)} ${t('行','lines')} →</small></button>`;
  host.className='effBlock';
  host.innerHTML=`<div class="effTitle"><b>${t('开发投入与改动','Development effort and changes')}</b><small>K-means · ${e(cut)} · ${a.list.length} ${t('次提交','commits')}</small></div>
   <p>${explanation}</p><div class="mixRow mixHead"><span>${t('提交类型','Profile')}</span><span>${t('提交数','Commits')}</span><span></span><span>${t('增删行数','Lines changed')}</span><span>${t('中位数','Median')}</span></div>
   ${a.groups.map(row).join('')}
   ${candidate?`<div class="mixFocus"><small>${action} · ${candidate.day} · ${e(candidate.sha.slice(0,8))}</small><b>${e(candidate.subject)}</b><span>${number(candidate.lines)} ${t('行变更，同类中位数','lines changed · group median')} ${number(code.med)}${focus.length===1?' · Scope '+focus[0].id+' · '+number(focus[0].tokens)+t(' Token（该日整个范围）',' tokens across this scope that day'):''}</span>
   <button class="chip" data-change="${candidate.sha}">${t('查看并跟进','Inspect change')} →</button></div>`:'<p>'+t('没有待核查的代码类提交。','No outstanding code candidates.')+'</p>'}
   ${candidate&&code.med>0&&candidate.lines>=2*code.med?`<p>${t('这次改动的增删行数是同类中位数的','This change is')} <b>${(candidate.lines/code.med).toFixed(1)}×</b> ${t('。先核对已有测试是否覆盖整项改动。','the group median. Check that the tests cover the full change.')}</p>`:''}
   <small>${t('先看未解决的代码问题，再按改动大小排查。行数包含新增和删除，不能据此判断产出或分摊 Token。','Open findings come first, then larger code changes. Lines count additions and deletions, not productivity or token cost.')}</small>
   ${a.topics.length?`<details><summary>${t('按执行范围核对投入与证据','Compare effort and evidence by scope')} · ${a.topics.length}</summary>
    <p>${t('按当天派单统计。一个提交可能关联多段验证记录。','Usage comes from dispatch records. One commit can touch multiple validation sections.')}</p>
    ${a.topics.map(g=>`<div class="mixScope"><strong>${g.day.slice(5)} · Scope ${g.id}　${g.g?e(g.g[cn?1:2]):''}</strong> <b>${number(g.tokens)} Token</b><small>${g.links.length?g.links.filter(c=>c.lane==='Code').length+t(' 代码 / ',' code / ')+g.links.filter(c=>c.lane==='Docs').length+t(' 文档',' docs'):t('无同日提交证据','No same-day commit evidence')} · ${g.g?e(g.g[cn?3:4]):''}</small>${g.links.map(one).join('')}</div>`).join('')}</details>`:''}
   ${a.groups.filter(g=>g.items.length).map(g=>`<details><summary>${label(g.lane)} · ${g.items.length}</summary>${g.items.map(one).join('')}</details>`).join('')}`;
  for(const b of host.querySelectorAll('[data-change]'))b.onclick=()=>{
   const c=a.list.find(x=>x.sha===b.dataset.change);
   let slot=host.querySelector('.mixAction');
   if(!slot){slot=document.createElement('div');slot.className='mixAction';host.append(slot)}
   slot.replaceChildren();
   followupPanel(slot,c.day,'recap',c.sha,a.model);
   slot.scrollIntoView({block:'center',behavior:'smooth'});
  };
 }catch{if(host.isConnected&&host.dataset.run===id)host.textContent=t('模型或数据已更新，请重新读取。','Reload to obtain a consistent model snapshot.')}
}
