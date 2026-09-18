"""Bounded manual legacy closure; no grants, runtime mutation or production writes."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
for name in ('project-orrery-core', 'project-orrery-observatory'):
    sys.path.insert(0, str(ROOT / 'packages' / name / 'src'))
from project_orrery_core import planning_context as core
from project_orrery_observatory import workstream_experience as ui


class LegacyManualCloseoutTests(unittest.TestCase):
    def apply(self, nodes, works, planning, projection=None):
        ui.apply_legacy_manual_closeouts(nodes, works, planning, {'status': 'ready', **(projection or {})})

    def fixture(self, dependent=False):
        source = {'sha': 'a' * 40, 'path': 'docs/registry.md'}
        packages = [dict(package_id=k, label=k, scope_ref='docs/' + k + '.md', task_ids=[],
            depends_on=[dict(package_id='A', condition='delivery')] if dependent and k == 'B' else []) for k in ('A', 'B')]
        plan = dict(plan_id='plan', revision=1, packages=packages, source=source)
        observations = [dict(plan_id='plan', package_id=p['package_id'], status='recorded', observation={
            'candidate_oid': 'b' * 40, 'acceptance_state': 'accepted', 'delivery_state': 'delivered'}) for p in packages]
        scopes = [dict(plan_id='plan', package_id=p['package_id'], sha256='c' * 64) for p in packages]
        batch = dict(schema_version=1, contract_type='legacy-manual-closeout', batch_id='legacy',
            authority_ref='docs/decision.md', closed_at='2026-09-18T12:00:00Z', reason='explicit-user-legacy-closeout',
            records=[dict(plan_id='plan', package_id=p['package_id'], accepted_version='b' * 40,
                package_sha256=core._manual_digest(p), scope_sha256='c' * 64) for p in packages])
        return plan, observations, scopes, batch

    def parse(self, batch):
        return core._parse_manual_closeout(core.MANUAL_CLOSE_MARKER + '\n```json\n' + json.dumps(batch) + '\n```')

    def model(self, dependent=False, close_b=True):
        plan, observations, scopes, batch = self.fixture(dependent)
        if not close_b:
            batch['records'] = batch['records'][:1]
        bound = core._bind_manual_closeouts([{**batch, 'source': plan['source']}], [plan], observations, scopes)
        planning = dict(status='ready', plans=[plan], package_inputs=[dict(plan_id='plan', registry_revision=1,
            source=plan['source'], groups=[])], manual_closures=bound)
        works = [dict(id=p['package_id'], plan_id='plan', package_id=p['package_id'], task_ids=[],
            operation_visibility={'can_collapse': False}) for p in plan['packages']]
        nodes = {w['id']: dict(w, visual='accepted', runtime_display={'reliable': False}) for w in works}
        return nodes, works, planning

    def test_strict_marker_shape_duplicates_and_explicit_reason(self):
        batch = self.fixture()[3]
        self.assertEqual(self.parse(batch), batch)
        for change in ({'reason': 'accepted-is-enough'}, {'unexpected': True}, {'closed_at': '2026-09-18'},
                       {'records': batch['records'] * 2}, {'authority_ref': '../outside.md'}):
            with self.subTest(change=change), self.assertRaises((ValueError, TypeError)):
                self.parse({**batch, **change})

    def test_acceptance_alone_does_not_create_closure(self):
        n, w, p = self.model()
        p['manual_closures'] = []
        self.apply(n, w, p)
        self.assertTrue(all('manual_closure' not in x for x in w))
        self.assertTrue(all(not x['operation_visibility']['can_collapse'] for x in w))

    def test_closed_plan_without_task_identity_can_collapse(self):
        n, w, p = self.model()
        self.apply(n, w, p)
        self.assertTrue(all(x['manual_closure']['status'] == 'closed' for x in w))
        self.assertTrue(all(x['operation_visibility']['can_collapse'] for x in w))
        self.assertTrue(all(not x['manual_closure']['execution_capability'] for x in w))

    def test_open_consumer_keeps_anchor_but_not_reopens_manual_record(self):
        n, w, p = self.model(dependent=True, close_b=False)
        self.apply(n, w, p)
        self.assertEqual(n['A']['manual_closure']['status'], 'closed')
        self.assertEqual(n['A']['operation_visibility']['consumer_status'], 'present')
        self.assertFalse(n['A']['operation_visibility']['can_collapse'])

    def test_closed_consumer_releases_producer(self):
        n, w, p = self.model(dependent=True)
        self.apply(n, w, p)
        self.assertTrue(n['A']['operation_visibility']['can_collapse'])

    def test_input_group_consumer_is_not_ignored(self):
        n, w, p = self.model(close_b=False)
        p['package_inputs'][0]['groups'] = [dict(consumer_package_id='B', inputs=[dict(producer_package_id='A')])]
        self.apply(n, w, p)
        self.assertFalse(n['A']['operation_visibility']['can_collapse'])

    def test_scope_version_acceptance_or_delivery_changes_invalidate(self):
        for mutation in ('scope', 'package', 'version', 'acceptance', 'delivery', 'source'):
            plan, observations, scopes, batch = self.fixture()
            document = {**batch, 'source': copy.deepcopy(plan['source'])}
            if mutation == 'scope': scopes[0]['sha256'] = 'd' * 64
            if mutation == 'package': plan['packages'][0]['label'] = 'new outcome'
            if mutation == 'version': observations[0]['observation']['candidate_oid'] = 'd' * 40
            if mutation == 'acceptance': observations[0]['observation']['acceptance_state'] = 'rework-requested'
            if mutation == 'delivery': observations[0]['observation']['delivery_state'] = 'partial'
            if mutation == 'source': document['source']['sha'] = 'd' * 40
            rows = core._bind_manual_closeouts([document], [plan], observations, scopes)
            self.assertEqual(rows[0]['status'], 'unknown', mutation)

    def test_conflicting_manual_batches_never_choose_latest(self):
        plan, observations, scopes, batch = self.fixture()
        doc = {**batch, 'source': plan['source']}
        self.assertTrue(all(x['status'] == 'unknown' for x in core._bind_manual_closeouts([doc, doc], [plan], observations, scopes)))

    def test_unknown_or_wrong_generation_dependencies_cannot_collapse(self):
        for mutation in ('missing', 'version', 'status'):
            n, w, p = self.model()
            if mutation == 'missing': p['package_inputs'] = []
            if mutation == 'version': p['package_inputs'][0]['registry_revision'] = 2
            if mutation == 'status': p['status'] = 'degraded'
            self.apply(n, w, p)
            self.assertTrue(all(not x['operation_visibility']['can_collapse'] for x in w))

    def test_native_uncovered_consumer_and_active_runtime_veto(self):
        n, w, p = self.model()
        w[0]['task_ids'] = ['native-a']
        self.apply(n, w, p, {'edges': [dict(relation_type='depends_on', lifecycle='active',
            source_workstream_id='unmapped', target_workstream_id='native-a')]})
        self.assertFalse(n['A']['operation_visibility']['can_collapse'])
        n, w, p = self.model()
        n['A']['runtime_display'] = dict(reliable=True, visual='running')
        self.apply(n, w, p)
        self.assertFalse(n['A']['operation_visibility']['can_collapse'])

    def test_formal_record_is_not_overridden_by_manual_legacy(self):
        n, w, p = self.model()
        w[0]['operation_records'] = [{'binding_role': 'current'}]
        self.apply(n, w, p)
        self.assertEqual(n['A']['manual_closure']['status'], 'unknown')
        self.assertFalse(w[0]['operation_visibility']['can_collapse'])

    def test_execution_hides_closed_only_and_history_search_focus_preserve_it(self):
        script = ui.WORKSTREAM_EXPERIENCE_MODEL_JS + r'''
const assert=require('node:assert/strict');
const n={id:'A',code:'A',title:'Closed A',planned_work:true,current:false,work_items:['A'],visual:'accepted',status:'old axes',manual_closure:{status:'closed'},operation_visibility:{can_collapse:true}};
const model={nodes:[n],edges:[],modules:[],work_items:[{id:'A',display_ids:['A']}]};
const state={tab:'execution',sub:'lineage',query:'',focus:null,selection:null};
assert.equal(experienceView(model,state).nodes.length,0);
assert.equal(experienceView(model,{...state,tab:'history'}).nodes.length,1);
assert.equal(experienceView(model,{...state,query:'Closed'}).nodes.length,1);
assert.equal(experienceView(model,{...state,focus:{kind:'node',id:'A'}}).nodes.length,1);
assert.equal(experienceCardStatus(n),'已关闭');
assert.equal(n.status,'old axes');
'''
        result = subprocess.run(['node', '-'], input=script, text=True, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()
