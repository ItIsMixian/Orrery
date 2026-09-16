"""Execute the shipped classifier and renderer in Node, without a browser/server/Git.

The small DOM below tests structure and interaction state, not visual layout.
All fetches are an in-memory stub; only explicit action clicks can record a POST.
"""
from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for package in ("project-orrery-core", "project-orrery-observatory"):
    sys.path.insert(0, str(ROOT / "packages" / package / "src"))

from project_orrery_core.workstream_relation_capture import relation_decision_presentation
from project_orrery_observatory.relation_inbox import (
    RELATION_INBOX_JS, _RELATION_TRIAGE_JS, inject_relation_inbox,
)


def proposal(identifier="dependency", relation_type="depends_on", status="proposed"):
    current = {
        "proposal_id": identifier, "revision": 3, "status": status,
        "source_workstream_id": "source-task", "target_workstream_id": "target-task",
        "source_head_oid": "a" * 40, "target_head_oid": "b" * 40,
        "relation_type": relation_type, "required_for": "integration" if relation_type == "depends_on" else None,
        "rationale": "bounded source evidence", "recorded_at": "2000-01-01T00:00:00Z",
        "evidence": [{"category": "scope", "ref": "docs/plan.md", "fact_scope": "candidate"}],
    }
    return {"current": current, "fresh": True, "freshness_reason_codes": [],
            "local_confirmation": {"allowed": True, "central_request_only": False},
            "decision_presentation": relation_decision_presentation(current)}


NODE_RUNNER = r"""
const vm=require('node:vm'), fs=require('node:fs'), assert=require('node:assert/strict');
const payload=JSON.parse(fs.readFileSync(0,'utf8'));
const context=vm.createContext({input:payload.input,assert,URLSearchParams,setImmediate});
(async()=>{
 vm.runInContext(payload.setup||'',context,{timeout:5000});
 vm.runInContext(payload.source,context,{timeout:5000});
 await vm.runInContext('(async()=>{'+payload.test+'})()',context,{timeout:5000});
 process.stdout.write(JSON.stringify(context.output??null));
})().catch(error=>{console.error(error.stack);process.exitCode=1});
"""


DOM_SETUP = r"""
class Element {
 constructor(tag){this.tagName=tag;this.children=[];this.dataset={};this.className='';this.listeners={};this.open=false;this.value='';this._text=''}
 set textContent(value){this._text=String(value);this.children=[]}
 get textContent(){return this._text+this.children.map(child=>child.textContent).join('')}
 append(...children){this.children.push(...children)}
 replaceChildren(...children){this._text='';this.children=[...children]}
 addEventListener(type,handler){(this.listeners[type]??=[]).push(handler)}
 async fire(type){for(const handler of this.listeners[type]||[])await handler({target:this})}
 querySelectorAll(selector){
  const matches=node=>selector[0]==='.'?node.className.split(' ').includes(selector.slice(1)):
   selector.startsWith('[data-')?Object.hasOwn(node.dataset,selector.slice(6,-1).replace(/-([a-z])/g,(_,v)=>v.toUpperCase())):
   node.tagName===selector;
  return this.children.flatMap(child=>[...(matches(child)?[child]:[]),...child.querySelectorAll(selector)]);
 }
 querySelector(selector){return this.querySelectorAll(selector)[0]||null}
}
const make=(tag,key)=>{const node=new Element(tag);if(key)node.dataset[key]='';return node};
globalThis.panel=make('section','relationInbox');
panel.dataset.dynamic=input.dynamic===false?'false':'true';panel.dataset.requestOnly=input.requestOnly?'true':'false';
panel.append(make('div','riList'),make('span','riCount'),make('input','riSearch'),make('div','riNotice'),make('script','riPayload'));
panel.querySelector('[data-ri-payload]').textContent=JSON.stringify(input.data);
globalThis.document={querySelectorAll:()=>[panel],createElement:tag=>new Element(tag),createTextNode:text=>{
 const node=new Element('#text');node.textContent=text;return node}};
globalThis.location={search:input.search||''};
globalThis.requests=[];globalThis.nextData=input.data;
globalThis.fetch=async(path,options)=>{requests.push({path,...options});return {ok:true,json:async()=>nextData}};
globalThis.group=key=>panel.querySelectorAll('[data-ri-group]').find(node=>node.dataset.riGroup===key);
globalThis.card=id=>panel.querySelectorAll('[data-proposal-id]').find(node=>node.dataset.proposalId===id);
globalThis.button=(id,label)=>card(id).querySelectorAll('button').find(node=>node.textContent===label);
globalThis.tick=()=>new Promise(resolve=>setImmediate(resolve));
"""


@unittest.skipUnless(shutil.which("node"), "Node is required for shipped JavaScript execution")
class PersonalRelationTriageTests(unittest.TestCase):
    def run_js(self, script, data=None, *, dom=False):
        result = subprocess.run(
            [shutil.which("node"), "-e", NODE_RUNNER],
            input=json.dumps({"source": RELATION_INBOX_JS if dom else _RELATION_TRIAGE_JS,
                              "setup": DOM_SETUP if dom else "", "test": script,
                              "input": data if data is not None else proposal()}),
            capture_output=True, text=True, encoding="utf-8", timeout=20, check=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_current_dependency_and_absorption_use_core_semantics(self):
        self.run_js("for(const item of input)assert.equal(triageRelation(item,{dynamic:true}).bucket,'decide');",
                    [proposal(), proposal("absorption", "absorbs")])

    def test_authority_never_substitutes_for_fresh_complete_endpoints(self):
        variants = []
        for key in ("source_head_oid", "target_head_oid", "source_workstream_id", "target_workstream_id"):
            item = proposal(); item["current"].pop(key); variants.append(item)
        for key in ("fresh", "freshness_reason_codes"):
            item = proposal(); item.pop(key); variants.append(item)
        item = proposal(); item["fresh"] = False; variants.append(item)
        item = proposal(); item["freshness_reason_codes"] = ["source-head-drift"]; variants.append(item)
        item = proposal(); item["current"]["target_head_oid"] = "not-an-oid"; variants.append(item)
        self.run_js("for(const item of input){assert.equal(triageRelation(item,{dynamic:true}).bucket,'check');assert.equal(item.local_confirmation.allowed,true)}", variants)

    def test_unknown_lineage_and_partial_semantics_stay_under_check(self):
        items = [proposal("lineage", "derived_from")]
        for key in ("complete", "actionable"):
            item = proposal(); item["decision_presentation"][key] = False; items.append(item)
        item = proposal(); item["decision_presentation"]["gate"] = "release"; items.append(item)
        item = proposal(); item["current"]["relation_type"] = "unknown"; items.append(item)
        self.run_js("for(const item of input)assert.equal(triageRelation(item,{dynamic:true}).bucket,'check');", items)

    def test_current_dependency_without_accept_still_has_a_real_gate_decision(self):
        item = proposal(); item["decision_presentation"]["accept_allowed"] = False
        self.run_js("assert.equal(triageRelation(input,{dynamic:true}).bucket,'decide');", item)

    def test_only_explicit_states_form_history_not_age_or_publication(self):
        self.run_js("""
for(const status of ['accepted','rejected','deferred-unknown','superseded']){
 const item=JSON.parse(JSON.stringify(input));item.current.status=status;item.fresh=false;
 assert.equal(triageRelation(item,{dynamic:true}).bucket,'history');
}
input.published=true;assert.equal(triageRelation(input,{dynamic:true}).bucket,'decide');
input.fresh=false;assert.equal(triageRelation(input,{dynamic:true}).bucket,'check');
input.current.status='old';assert.equal(triageRelation(input,{dynamic:true}).bucket,'check');
""")

    def test_permission_request_only_and_snapshot_are_not_history(self):
        self.run_js("""
for(const options of [{dynamic:false},{dynamic:true,requestOnly:true}])assert.equal(triageRelation(input,options).bucket,'check');
input.local_confirmation.allowed=false;
assert.ok(triageRelation(input,{dynamic:true}).reasons.some(reason=>reason.includes('权限')));
input.local_confirmation.allowed=true;input.local_confirmation.central_request_only=true;
assert.ok(triageRelation(input,{dynamic:true}).reasons.some(reason=>reason.includes('仅请求')));
""")

    def test_full_payload_counts_history_and_preserves_source_objects(self):
        items = [proposal(), proposal("lineage", "derived_from"), proposal("old", status="superseded")]
        data = {"proposals": items, "pending_proposals": items[:1]}
        self.run_js("""
const before=JSON.stringify(input);
function freeze(value){if(value&&typeof value==='object'){Object.values(value).forEach(freeze);Object.freeze(value)}}
freeze(input);const result=triageRelations(input,{dynamic:true});
assert.equal(JSON.stringify(result.counts),JSON.stringify({decide:1,check:1,history:1,total:3}));
assert.equal(result.full,true);assert.equal(JSON.stringify(input),before);
assert.equal(result.entries[0].item,input.proposals[0]);
""", data)

    def test_empty_or_pending_only_payload_does_not_claim_full_history(self):
        self.run_js("""
const empty=triageRelations({proposals:[]},{dynamic:true});assert.equal(empty.counts.total,0);assert.equal(empty.full,true);
const partial=triageRelations({pending_proposals:[input]},{dynamic:true});assert.equal(partial.full,false);assert.equal(partial.counts.total,1);
assert.equal(triageRelations({},{dynamic:true}).counts.total,0);
""")

    def test_dom_groups_counts_search_and_refresh_preserve_expansion(self):
        data = {"proposals": [proposal(), proposal("lineage", "derived_from"), proposal("old", status="superseded")]}
        self.run_js("""
await tick();assert.equal(group('check').open,false);assert.equal(group('history').open,false);
assert.ok(panel.querySelector('[data-ri-count]').textContent.includes('当前待办 1 · 总记录 3'));
assert.equal(requests.filter(r=>r.method==='POST').length,0);
group('check').open=true;await group('check').fire('toggle');
card('lineage').querySelector('details').open=true;await card('lineage').querySelector('details').fire('toggle');
await button('dependency','暂缓，保持 Unknown').fire('click');await tick();
assert.equal(group('check').open,true);assert.equal(card('lineage').querySelector('details').open,true);
assert.equal(group('history').open,false);
const post=requests.find(r=>r.method==='POST');assert.ok(post.path.endsWith('/defer'));
assert.equal(post.body,JSON.stringify({proposal_id:'dependency',expected_revision:3}));
const search=panel.querySelector('[data-ri-search]');search.value='old';await search.fire('input');
assert.equal(group('history').open,true);assert.ok(card('old'));assert.equal(card('dependency'),undefined);
assert.equal(requests.filter(r=>r.method==='POST').length,1);
search.value='';await search.fire('input');assert.equal(group('history').open,false);assert.equal(group('check').open,true);
assert.equal(button('lineage','接受这项决定'),undefined);assert.ok(button('lineage','拒绝这项建议'));
assert.equal(card('old').querySelectorAll('button').length,0);
""", {"data": data}, dom=True)

    def test_dom_selected_record_survives_filter_and_reveals_sources(self):
        self.run_js("""
await tick();assert.equal(group('history').open,true);assert.equal(card('old').querySelector('details').open,true);
assert.ok(card('old').textContent.includes('docs/plan.md'));
const search=panel.querySelector('[data-ri-search]');search.value='no-match';await search.fire('input');
assert.ok(card('old'));assert.equal(group('history').open,true);assert.equal(requests.filter(r=>r.method==='POST').length,0);
""", {"data": {"proposals": [proposal("old", status="superseded")]}, "search": "?proposal_id=old"}, dom=True)

    def test_dom_request_only_has_no_actions_and_zero_current_todos(self):
        self.run_js("""
await tick();assert.equal(panel.querySelectorAll('button').length,0);
assert.ok(panel.querySelector('[data-ri-count]').textContent.includes('当前待办 0'));
assert.ok(card('dependency').textContent.includes('仅请求视图'));
assert.ok(group('decide').textContent.includes('不代表没有'));
assert.equal(requests.filter(r=>r.method==='POST').length,0);
""", {"data": {"proposals": [proposal()]}, "requestOnly": True}, dom=True)

    def test_dom_permission_denial_does_not_remove_the_record(self):
        item = proposal(); item["local_confirmation"]["allowed"] = False
        self.run_js("""
await tick();assert.ok(card('dependency'));assert.equal(group('check').open,false);
assert.equal(card('dependency').querySelectorAll('button').length,0);
assert.ok(card('dependency').textContent.includes('缺少所需决定权限'));
assert.equal(requests.filter(r=>r.method==='POST').length,0);
""", {"data": {"proposals": [item]}}, dom=True)

    def test_dom_gate_change_without_accept_keeps_existing_cas_and_reclassifies(self):
        item = proposal(); item["decision_presentation"]["accept_allowed"] = False
        self.run_js("""
await tick();assert.equal(button('dependency','接受这项决定'),undefined);
assert.ok(button('dependency','更改等待阶段'));
group('history').open=true;await group('history').fire('toggle');
const search=panel.querySelector('[data-ri-search]');search.value='dependency';await search.fire('input');
nextData=JSON.parse(JSON.stringify(input.data));nextData.proposals[0].current.status='deferred-unknown';
nextData.proposals[0].local_confirmation.allowed=false;
card('dependency').querySelector('select').value='validation';
await button('dependency','更改等待阶段').fire('click');await tick();
const post=requests.find(r=>r.method==='POST');assert.ok(post.path.endsWith('/change-gate'));
assert.equal(post.body,JSON.stringify({proposal_id:'dependency',expected_revision:3,required_for:'validation'}));
assert.equal(search.value,'dependency');assert.ok(group('history').textContent.includes('dependency'));
assert.equal(group('history').open,true);assert.equal(card('dependency').querySelectorAll('button').length,0);
assert.ok(panel.querySelector('[data-ri-count]').textContent.includes('当前待办 0 · 总记录 1'));
assert.equal(requests.filter(r=>r.method==='POST').length,1);
""", {"data": {"proposals": [item]}}, dom=True)

    def test_dom_missing_source_fields_remain_visible_without_actions_or_writes(self):
        self.run_js("""
assert.ok(panel.textContent.includes('历史范围未提供'));
assert.ok(panel.textContent.includes('端点身份或精确版本不完整'));
assert.equal(panel.querySelectorAll('button').length,0);assert.equal(requests.length,0);
assert.ok(panel.querySelector('[data-ri-count]').textContent.includes('总记录 1'));
""", {"data": {"pending_proposals": [{"current": {"proposal_id": "partial"}}]}, "dynamic": False}, dom=True)


class PersonalRelationTriageInjectionTests(unittest.TestCase):
    def test_injection_preserves_source_and_escapes_script_text(self):
        page = '<style></style><article id="personal-observatory"></article><article id="team-observatory"></article></body>'
        item = proposal(); item["current"]["rationale"] = "</script><script>bad</script>"
        capture = {"proposals": [item]}; before = copy.deepcopy(capture)
        output = inject_relation_inbox(page, capture, dynamic=True)
        self.assertEqual(capture, before)
        self.assertEqual(output.count('type="search" data-ri-search'), 2)
        self.assertIn('data-request-only="true"', output)
        self.assertIn('\\u003c/script>', output)
        self.assertNotIn('</script><script>bad', output)


if __name__ == "__main__":
    unittest.main()
