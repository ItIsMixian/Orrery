"""Chinese-first relation confirmation inbox for the Unified Observatory."""
from __future__ import annotations

import html
import json
import re
from typing import Any, Mapping


RELATION_INBOX_CSS = r"""
.ri-shell{margin:18px 0;padding:18px;border:1px solid var(--line);border-radius:12px;background:linear-gradient(135deg,rgba(244,201,107,.055),transparent 55%),var(--bg2)}.ri-head{display:flex;justify-content:space-between;gap:16px;align-items:start}.ri-head h3{margin:3px 0;font-size:17px}.ri-head p{margin:0;color:var(--mut);font-size:11px}.ri-kicker{color:#f4c96b;font:700 9px "Cascadia Code",Consolas,monospace;letter-spacing:.11em}.ri-count{padding:6px 8px;border:1px solid var(--line);border-radius:6px;color:var(--mut);font:700 10px "Cascadia Code",Consolas,monospace}.ri-list{display:grid;gap:9px;margin-top:14px}.ri-card{min-width:0;padding:13px;border:1px solid var(--line);border-left:4px solid #f4c96b;border-radius:8px;background:var(--bg)}.ri-card h4{margin:0;font-size:13px;overflow-wrap:anywhere}.ri-direction{margin:5px 0;color:var(--fg);font-size:11.5px;overflow-wrap:anywhere}.ri-gate{display:inline-block;margin-right:7px;padding:3px 6px;border-radius:4px;background:rgba(244,201,107,.1);color:#f4c96b;font:700 9px "Cascadia Code",Consolas,monospace}.ri-consequence,.ri-rationale{margin:6px 0;color:var(--mut);font-size:10.5px;line-height:1.55}.ri-evidence{display:flex;gap:5px;flex-wrap:wrap}.ri-evidence span{max-width:100%;padding:4px 6px;border:1px solid var(--line);border-radius:5px;color:var(--mut);font:9px "Cascadia Code",Consolas,monospace;overflow-wrap:anywhere}.ri-actions{display:flex;align-items:end;gap:7px;flex-wrap:wrap;margin-top:10px;padding-top:10px;border-top:1px solid var(--line)}.ri-actions button,.ri-actions select{min-height:36px;border:1px solid var(--line);border-radius:6px;background:var(--bg2);color:var(--fg);padding:0 9px;font:600 10px inherit}.ri-actions button{cursor:pointer}.ri-actions button.primary{border-color:#6ee7dd;color:#6ee7dd}.ri-actions button.danger{color:#ff8c82}.ri-actions label{display:grid;gap:3px;color:var(--mut);font-size:9px}.ri-empty{padding:12px;border:1px dashed var(--line);border-radius:7px;color:var(--mut);font-size:11px}.ri-notice{min-height:18px;margin-top:8px;color:var(--mut);font-size:10px}.ri-request-only{margin-top:10px;padding:8px;border:1px dashed var(--line);border-radius:6px;color:var(--mut);font-size:10px}@media(max-width:640px){.ri-shell{margin:14px 0;padding:14px}.ri-head{display:grid}.ri-count{justify-self:start}.ri-actions{display:grid;grid-template-columns:1fr}.ri-actions button,.ri-actions select{width:100%;min-width:0}}
.ri-card h4{font-size:14px;line-height:1.5}.ri-section{margin:9px 0;padding:9px 11px;border-left:2px solid var(--line);color:var(--mut);font-size:10.5px;line-height:1.58}.ri-section b{display:block;margin-bottom:3px;color:var(--fg);font-size:10px}.ri-effects{display:grid;grid-template-columns:1fr 1fr;gap:8px}.ri-effects .accept{border-left-color:#6ee7dd}.ri-effects .reject{border-left-color:#ff8c82}.ri-warning{border-left-color:#f4c96b}.ri-tech{margin-top:9px;border-top:1px solid var(--line);padding-top:8px}.ri-tech summary{cursor:pointer;color:var(--mut);font-size:10px}.ri-tech-grid{display:grid;gap:5px;margin-top:8px;color:var(--mut);font:9px/1.5 "Cascadia Code",Consolas,monospace;overflow-wrap:anywhere}@media(max-width:640px){.ri-effects{grid-template-columns:1fr}}
.ri-search{display:grid;gap:6px;margin-top:14px;font-size:12px;color:var(--mut)}
.ri-search input{box-sizing:border-box;width:100%;min-width:0;min-height:36px;padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg);font:inherit}
.ri-group{min-width:0;border-top:1px solid var(--line);padding-top:12px}
.ri-group>summary,.ri-group>h4{margin:0;color:var(--fg);font-family:inherit;font-size:13px;font-weight:600;line-height:1.6}
.ri-group>summary{cursor:pointer;min-height:32px}
.ri-group[data-ri-group="check"] .ri-card,.ri-group[data-ri-group="history"] .ri-card{border-left-color:var(--line)}
.ri-selected{outline:2px solid #6ee7dd;outline-offset:2px}
.ri-search input:focus-visible,.ri-group>summary:focus-visible,.ri-tech>summary:focus-visible{outline:2px solid #6ee7dd;outline-offset:3px}
"""


_RELATION_TRIAGE_JS = r"""
// Presentation only: neither classification nor freshness grants an action.
function triageRelation(item, {dynamic=false, requestOnly=false}={}) {
 const p=item.current||{}, view=item.decision_presentation||{}, capability=item.local_confirmation||{};
 const history={accepted:'已有接受记录；是否仍有效另看当前证据',rejected:'已有拒绝记录',
  'deferred-unknown':'已暂缓，仍为 Unknown',superseded:'已有替代记录'};
 if(Object.hasOwn(history,p.status))return {bucket:'history',reasons:[history[p.status]]};
 const reasons=[];
 if(p.status!=='proposed')reasons.push('缺少受支持的当前提案状态');
 if(p.relation_type==='derived_from')reasons.push('来源关系需由 Core 机械核实，不能人工接受 Unknown');
 if(!['depends_on','absorbs','derived_from'].includes(p.relation_type))reasons.push('关系类型待核查');
 const oid=value=>typeof value==='string'&&/^[0-9a-f]{40}$/.test(value);
 if(![p.source_workstream_id,p.target_workstream_id].every(value=>typeof value==='string'&&value.trim())||
    !oid(p.source_head_oid)||!oid(p.target_head_oid))reasons.push('端点身份或精确版本不完整');
 if(item.fresh!==true)reasons.push('尚无当前有效端点证据');
 if(!Array.isArray(item.freshness_reason_codes))reasons.push('缺少新鲜度诊断');
 else if(item.freshness_reason_codes.length)reasons.push('端点核查：'+item.freshness_reason_codes.join('、'));
 const dependency=p.relation_type==='depends_on'&&['implementation','validation','integration','release'].includes(p.required_for)&&
  view.decision_kind==='depends-on'&&view.gate===p.required_for;
 const absorption=p.relation_type==='absorbs'&&view.decision_kind==='absorbs'&&view.accept_allowed===true;
 const semantics=view.complete===true&&view.actionable===true&&(dependency||absorption);
 if(!semantics)reasons.push('当前业务决定的语义或可用动作不足');
 if(requestOnly||capability.central_request_only===true)reasons.push('仅请求视图：决定须回到有权限的成员本机');
 else if(!dynamic)reasons.push('只读快照：未连接本机操作入口');
 else if(capability.allowed!==true)reasons.push('当前本机缺少所需决定权限');
 return {bucket:reasons.length?'check':'decide',reasons:reasons.length?reasons:['当前证据与本机决定条件齐备，提交时仍由 Core 校验']};
}
function triageRelations(data, options) {
 const full=Array.isArray(data.proposals), items=full?data.proposals:(Array.isArray(data.pending_proposals)?data.pending_proposals:[]);
 const entries=items.map(item=>({item,triage:triageRelation(item,options)}));
 const counts={decide:0,check:0,history:0,total:entries.length};
 entries.forEach(({triage})=>counts[triage.bucket]++);
 return {entries,counts,full};
}
"""


RELATION_INBOX_JS = "(()=>{'use strict';\n" + _RELATION_TRIAGE_JS + r"""
const panels=[...document.querySelectorAll('[data-relation-inbox]')];if(!panels.length)return;
const states=new WeakMap(),groupLabels={decide:'需要你决定',check:'待核查',history:'历史记录'};
const gateLabels={implementation:'开始实现前',validation:'开始验证前',integration:'合入主线前',release:'发布前'};
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n};
async function api(path,body){const response=await fetch(path,{method:body?'POST':'GET',headers:body?{'Content-Type':'application/json'}:{},body:body?JSON.stringify(body):undefined});const value=await response.json();if(!response.ok)throw new Error(value.error||'本机关系操作失败');return value}
function section(cls,title,copy){const value=el('div',`ri-section ${cls||''}`);value.append(el('b',null,title),document.createTextNode(copy));return value}
function render(panel,data){
 const list=panel.querySelector('[data-ri-list]'),count=panel.querySelector('[data-ri-count]'),requestOnly=panel.dataset.requestOnly==='true';
 const state=states.get(panel);state.data=data;
 const result=triageRelations(data,{requestOnly,dynamic:panel.dataset.dynamic==='true'});
 const query=panel.querySelector('[data-ri-search]').value.trim().toLocaleLowerCase();
 const selected=panel.dataset.selectedProposalId||new URLSearchParams(globalThis.location?.search||'').get('proposal_id');
 const entries=result.entries.filter(({item,triage})=>{
  const p=item.current||{};
  return !query||p.proposal_id===selected||JSON.stringify([p,item.decision_presentation,triage.reasons]).toLocaleLowerCase().includes(query);
 });
 list.replaceChildren();count.textContent=`当前待办 ${result.counts.decide} · 总记录 ${result.counts.total}`;
 const groups={};
 for(const key of ['decide','check','history']){
  const matches=entries.filter(({triage})=>triage.bucket===key),container=el(key==='decide'?'section':'details','ri-group');
  container.dataset.riGroup=key;
  container.append(el(key==='decide'?'h4':'summary',null,`${groupLabels[key]} · ${result.counts[key]}${query?'（匹配 '+matches.length+'）':''}`));
  if(key!=='decide'){
   const forced=!!query&&matches.length>0||matches.some(({item})=>item.current?.proposal_id===selected);
   container.open=forced||state.open[key]===true;
   container.addEventListener('toggle',()=>{if(!forced)state.open[key]=container.open});
  }
  groups[key]=el('div','ri-list');container.append(groups[key]);list.append(container);
  if(!matches.length)groups[key].append(el('div','ri-empty',query?'此分组没有匹配记录。':key==='decide'?
   '当前没有可由你处理的关系决定；不代表没有待核查或历史债务。':'此分组暂无记录。'));
 }
 if(!result.full)list.append(el('p','ri-request-only','仅收到待处理摘要；历史范围未提供，总数仅计已收到记录。'));
 entries.forEach(({item,triage})=>{
  const p=item.current||{},view=item.decision_presentation||{},card=el('article','ri-card');card.dataset.proposalId=p.proposal_id||'';
  if(p.proposal_id===selected)card.className+=' ri-selected';
  card.append(el('h4',null,view.question||'这条关系目前无法解释。'),section('warning','分流原因',triage.reasons.join('；')),
   section('', '为什么提出',view.why_suggested||'缺少可解释原因。'));
  const effects=el('div','ri-effects');effects.append(section('accept','接受后',view.accept_effect||'当前不能接受。'),section('reject','拒绝／暂缓后',view.reject_effect||'不会形成有效关系。'));
  card.append(effects,section('warning','证据边界',view.evidence_note||'证据不足，保持 Unknown。'));
  const details=el('details','ri-tech'),grid=el('div','ri-tech-grid'),evidence=el('div','ri-evidence');details.append(el('summary',null,'技术详情与原来源'));
  details.open=state.technical[p.proposal_id]===true||p.proposal_id===selected;
  details.addEventListener('toggle',()=>{state.technical[p.proposal_id]=details.open});
  grid.append(el('span',null,`proposal ${p.proposal_id||'unknown'} · revision ${p.revision??'unknown'} · status ${p.status||'unknown'}`),
   el('span',null,`${p.source_workstream_id||'unknown'} → ${p.target_workstream_id||'unknown'}`),
   el('span',null,`source ${p.source_head_oid||'missing'} · target ${p.target_head_oid||'missing'}`),
   el('span',null,`fresh ${item.fresh===true?'true':'unverified'} · ${Array.isArray(item.freshness_reason_codes)?item.freshness_reason_codes.join(' / '):'missing diagnostics'}`),
   el('span',null,`type ${p.relation_type||'unknown'} · gate ${p.required_for||'none'}`),el('span',null,`rationale ${p.rationale||'unknown'}`));
  (p.evidence||[]).forEach(value=>evidence.append(el('span',null,`${value.category} · ${value.ref} · ${value.fact_scope}`)));
  details.append(grid,evidence);card.append(details);
  // Preserve the original legal action controls, even in the expanded check group.
  // A bucket never supplies permission; Core rechecks every action and revision.
  const capability=item.local_confirmation||{},allowed=!requestOnly&&capability.central_request_only!==true&&p.status==='proposed'&&
   capability.allowed===true&&panel.dataset.dynamic==='true'&&view.actionable!==false;
  if(allowed){
   const actions=el('div','ri-actions'),accept=el('button','primary','接受这项决定'),defer=el('button',null,'暂缓，保持 Unknown'),reject=el('button','danger','拒绝这项建议'),
    canAccept=view.accept_allowed===true&&p.relation_type!=='derived_from',canChangeGate=p.relation_type==='depends_on',bindings=[];
   let label=null,select=null,change=null;if(canAccept)bindings.push([accept,'accept']);
   if(canChangeGate){label=el('label',null,'改为在……前等待');select=el('select');['implementation','validation','integration','release'].forEach(gate=>{
    const option=el('option',null,gateLabels[gate]);option.value=gate;option.selected=gate===p.required_for;select.append(option)});
    label.append(select);change=el('button',null,'更改等待阶段');bindings.push([change,'change-gate'])}
   bindings.push([defer,'defer'],[reject,'reject']);bindings.forEach(([button,action])=>button.addEventListener('click',async()=>{
    button.disabled=true;try{const body={proposal_id:p.proposal_id,expected_revision:p.revision};if(action==='change-gate')body.required_for=select.value;
     await api(`/api/v1/workstreams/relations/${action}`,body);await refresh();
    }catch(error){panel.querySelector('[data-ri-notice]').textContent=error.message;button.disabled=false}}));
   if(canAccept)actions.append(accept);if(canChangeGate)actions.append(label,change);actions.append(defer,reject);card.append(actions);
  }else{card.append(el('div','ri-request-only',triage.bucket==='history'?'保留历史来源；不在此重写决定。':
   requestOnly||capability.central_request_only===true?'中央／团队视图不能在此确认；请回到有权限的成员本机。':
   '当前视图没有可用的本机操作权限或决策条件；记录保持可查。'))}
  groups[triage.bucket].append(card);
 });
}
async function refresh(){try{const data=await api('/api/v1/workstreams/relations');panels.forEach(panel=>render(panel,data));}catch(error){panels.forEach(panel=>panel.querySelector('[data-ri-notice]').textContent=error.message)}}
panels.forEach(panel=>{states.set(panel,{open:{},technical:{},data:{}});panel.querySelector('[data-ri-search]').addEventListener('input',()=>render(panel,states.get(panel).data));
 const payload=panel.querySelector('[data-ri-payload]');if(payload)render(panel,JSON.parse(payload.textContent))});
if(panels.some(panel=>panel.dataset.dynamic==='true'))refresh();})();
"""


def _panel(capture: Mapping[str, Any], *, dynamic: bool, request_only: bool) -> str:
    payload = json.dumps(dict(capture), ensure_ascii=False, sort_keys=True, separators=(",", ":")).replace("<", "\\u003c")
    return (
        '<section class="ri-shell" data-relation-inbox data-dynamic="%s" data-request-only="%s" '
        'aria-label="关系决定与核查"><div class="ri-head"><div><span class="ri-kicker">RELATION INBOX / 本机证据</span>'
        '<h3>关系决定与核查</h3><p>当前决定优先；待核查和历史记录保留原来源，不自动改变关系。</p></div>'
        '<span class="ri-count" data-ri-count>正在读取计数</span></div>'
        '<label class="ri-search">搜索全部记录<input type="search" data-ri-search '
        'placeholder="任务、建议编号、证据或原因" autocomplete="off"></label><div class="ri-list" data-ri-list></div>'
        '<div class="ri-notice" data-ri-notice aria-live="polite"></div>'
        '<script type="application/json" data-ri-payload>%s</script></section>'
        % (str(dynamic).lower(), str(request_only).lower(), payload)
    )


def _inject_before_article_end(page: str, article_id: str, panel: str) -> str:
    """Insert into one generated page article without depending on its internal presentation."""
    identity = 'id="%s"' % article_id
    identity_at = page.find(identity)
    article_at = page.rfind("<article", 0, identity_at + 1)
    if identity_at < 0 or article_at < 0:
        raise ValueError("Unified %s article is unavailable" % article_id)

    depth = 0
    for match in re.finditer(r"</?article\b[^>]*>", page[article_at:], flags=re.IGNORECASE):
        token = match.group(0)
        if token.startswith("</"):
            depth -= 1
            if depth == 0:
                insert_at = article_at + match.start()
                return page[:insert_at] + panel + page[insert_at:]
        else:
            depth += 1
    raise ValueError("Unified %s article boundary is incomplete" % article_id)


def inject_relation_inbox(page: str, capture: Mapping[str, Any], *, dynamic: bool) -> str:
    """Inject Personal local-confirmation and Team request-only views without adding navigation."""
    if 'data-relation-inbox' in page:
        raise ValueError("relation inbox is already present")
    if "</style>" not in page or "</body>" not in page:
        raise ValueError("Unified Personal/Team composition markers are unavailable")
    result = page.replace("</style>", RELATION_INBOX_CSS + "</style>", 1)
    result = _inject_before_article_end(
        result,
        "personal-observatory",
        _panel(capture, dynamic=dynamic, request_only=False),
    )
    result = _inject_before_article_end(
        result,
        "team-observatory",
        _panel(capture, dynamic=False, request_only=True),
    )
    return result.replace("</body>", "<script>" + RELATION_INBOX_JS + "</script></body>", 1)


__all__ = ["RELATION_INBOX_CSS", "RELATION_INBOX_JS", "inject_relation_inbox"]
