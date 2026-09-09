"""Bounded tests for the ADR-0046 display owner, not a Core regression rerun."""
from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
for component in ('project-orrery-core', 'project-orrery-observatory', 'project-orrery-cli'):
    sys.path.insert(0, str(ROOT / 'packages' / component / 'src'))
sys.path.insert(0, str(ROOT / 'scripts' / 'docsite'))
from project_orrery_observatory import workstream_experience as wx


def source():
    return {'nodes': [
        {'workstream_id': 'W1-work', 'display_name': '工作一', 'primary_subsystem_id': 'documentation-system',
         'session_state': 'current', 'runtime_condition': 'active'},
        {'workstream_id': 'W2-work', 'display_name': '工作二', 'primary_subsystem_id': 'documentation-system',
         'session_state': 'stale', 'runtime_condition': 'active'},
        {'workstream_id': 'W3-work', 'display_name': '工作三', 'primary_subsystem_id': 'test-coverage',
         'session_state': 'current', 'runtime_condition': 'active', 'origin': 'workstream-history-index'},
        {'workstream_id': 'W4-work', 'display_name': '工作四', 'primary_subsystem_id': 'release-and-toolchain',
         'session_state': 'current', 'runtime_condition': 'paused'},
    ], 'edges': [
        {'relation_id': 'r12', 'source_workstream_id': 'W1-work', 'target_workstream_id': 'W2-work', 'relation_type': 'depends_on'},
        {'relation_id': 'r23', 'source_workstream_id': 'W2-work', 'target_workstream_id': 'W3-work', 'relation_type': 'derived_from'},
        {'relation_id': 'r34', 'source_workstream_id': 'W3-work', 'target_workstream_id': 'W4-work', 'relation_type': 'derived_from'},
    ], 'planning_context': {}}


def registry_source():
    from project_orrery_core.planning_context import _parse_annotation
    raw = (ROOT / 'docs/implementation/plans/2026-09-08-global-execution-registry.md').read_text(encoding='utf-8')
    plan = _parse_annotation(raw)
    ids = sorted({identity for p in plan['packages'] for identity in p['task_ids']})
    return {'nodes': [{'workstream_id': identity, 'display_name': identity.split('-')[0],
                      'primary_subsystem_id': 'documentation-system', 'session_state': 'current',
                      'runtime_condition': 'active'} for identity in ids], 'edges': [],
            'planning_context': {'planning': {'plans': [plan]}}}


class WorkstreamExperienceTests(unittest.TestCase):
    def test_task_deliveries_survive_stale_runtime_without_package_inference(self):
        original = source()
        delivery = dict(event_id="d1", source_class="author-recorded", payload=dict(kind="preview", result="passed"))
        original["planning_context"]["actual_tasks"] = [{"workstream_id": "W2-work", "deliveries": [delivery]}]
        node = wx.build_experience_model(original)["nodes"][1]
        self.assertFalse(node["current"])
        self.assertEqual(node["deliveries"], [delivery])
        self.assertEqual(node["status"], "有交付记录")
        self.assertFalse(node.get("package_axes"))

    def test_central_progress_maps_twelve_packages_and_keeps_shared_native_axes(self):
        from project_orrery_core.planning_context import _parse_progress, _bind_progress
        original = registry_source()
        planning = original["planning_context"]["planning"]
        raw = (ROOT / 'docs/implementation/plans/2026-09-08-package-progress-observations.md').read_text(encoding='utf-8')
        document = dict(_parse_progress(raw), source={"path": "docs/progress.md", "commit": "a" * 40})
        planning["package_progress"] = _bind_progress([document], planning["plans"])
        for n in original["nodes"]:
            n["session_state"] = "stale"
        model = wx.build_experience_model(original)
        items = {w["package_id"]: w for w in model["work_items"]}
        self.assertEqual(len(items), 12)
        for code in ("Q2", "EXCL", "DOC-DEMO"):
            self.assertEqual(items[code]["status"], "已交付 · 待验收")
        self.assertEqual(items["K3"]["status"], "尚未开始")
        self.assertEqual(items["B"]["status"], "部分交付")
        self.assertEqual(items["C"]["status"], "部分交付 · 待返工")
        self.assertEqual(items["Q2"]["axes"]["integration"], "已本地整合")
        demo = next(n for n in model["nodes"] if n["id"] == items["DOC-DEMO"]["id"])
        self.assertEqual(demo["module"], "release-and-toolchain")
        self.assertEqual(demo["additional"], ["documentation-system", "test-coverage"])
        self.assertFalse(demo["current"])
        self.assertEqual(len({items[k]["display_ids"][0] for k in ("B", "C", "K3")}), 1)
        self.assertTrue(all(n["visual"] != "running" for n in model["nodes"]))

    def test_preview_states_are_separate_from_stage_readiness(self):
        for delivery, acceptance, visual in [("not-started", "not-requested", "planned"), ("partial", "pending", "partial-delivery"), ("delivered", "pending", "review"), ("delivered", "accepted", "ready"), ("unknown", "unknown", "unknown")]:
            row = dict(delivery_state=delivery, integration_state="unknown", acceptance_state=acceptance,
                       current_note="隔离状态样例", primary_subsystem_id=None, affected_subsystem_ids=[])
            self.assertEqual(wx._progress_display({"status": "recorded", "observation": row})["visual"], visual)
        model = wx.build_experience_model(source())
        result = self.js("const s=experienceLayoutInput(experienceView(model,{tab:'execution'}));console.log(JSON.stringify({cards:s.cards,boxes:s.graph.children}));", model)
        self.assertTrue(all('工作包 ' not in ''.join(n['lines']) for n in result['cards']))
        for card, box in zip(result['cards'], result['boxes']):
            self.assertGreaterEqual(box['height'], 96+len(card['lines'])*22+len(card['notes'])*18)
        for label in ('这项工作做什么', '目前做到哪里', '还在等什么', '会影响哪些工作', '依据与版本'):
            self.assertIn(label, wx.WORKSTREAM_EXPERIENCE_JS)
        self.assertNotIn('同一身份的过程', wx.WORKSTREAM_EXPERIENCE_JS)
        self.assertIn('--rejected:#cf8c86', wx.WORKSTREAM_EXPERIENCE_CSS)

    def test_six_state_fixture_routes_without_overlap_and_no_false_gates(self):
        model = wx.build_experience_model(source())
        model['nodes'] = [dict(model['nodes'][0], id='fixture-'+state, code='FIX-'+str(i), visual=state,
                               title='隔离视觉状态：'+state, current_note='只验证呈现，不代表真实任务状态。')
                          for i, state in enumerate(['running','partial','waiting','review','ready','planned','rejected','unknown'])]
        model['edges'] = [dict(id='fixture-edge-'+str(i), **{'from':model['nodes'][i]['id'],'to':model['nodes'][i+1]['id']},
                              kind='condition', label='隔离阶段交付', stage='实现前', status=state, readiness=state)
                          for i,state in enumerate(['ready','waiting','unknown','ready','waiting','unknown','ready'])]
        vendor = ROOT / 'packages/project-orrery-observatory/src/project_orrery_observatory/vendor/elk.bundled.js'
        result = self.js("const ELK=require("+json.dumps(str(vendor))+");const view=experienceView(model,{tab:'execution'}),s=experienceLayoutInput(view);new ELK().layout(s.graph).then(r=>console.log(JSON.stringify({count:r.children.length,overlap:r.children.some((a,i,ns)=>ns.some((b,j)=>i!==j&&a.x<b.x+b.width&&a.x+a.width>b.x&&a.y<b.y+b.height&&a.y+a.height>b.y)),gates:experienceInputGates(view,r).map(g=>g.state),styles:view.edges.map(experienceEdgeClass)})));", model)
        self.assertEqual(result['count'], 8)
        self.assertFalse(result['overlap'])
        self.assertEqual(result['gates'].count('ready'), 3)
        self.assertEqual(result['gates'].count('waiting'), 2)
        self.assertEqual(result['styles'].count('unknown'), 2)

    def test_human_dependencies_group_native_identity_but_keep_each_package_condition(self):
        helper = 'function dependencies(' + wx.WORKSTREAM_EXPERIENCE_JS.split('function dependencies(', 1)[1].split('function taskDeliveryDetails(', 1)[0]
        model = wx.build_experience_model(registry_source())
        consumer = next(w for w in model['work_items'] if w['package_id']=='E')['display_ids'][0]
        harness = "const nodes=new Map(model.nodes.map(n=>[n.id,n])),workItems=new Map(model.work_items.map(w=>[w.id,w]));function selectNode(){}function selectEdge(){}function el(tag,cls,text){return{tag,cls,text,children:[],append(...v){this.children.push(...v)}}};const host=el('div');"
        result = self.js(harness+helper+"dependencies(host,"+json.dumps(consumer)+",false);console.log(JSON.stringify(host));", model)
        self.assertEqual(len(result['children']), 1)
        descriptions = result['children'][0]['children']
        self.assertEqual(len(descriptions), 3)  # One native task heading, B and C requirements.
        self.assertIn('持久记录与更新', descriptions[1]['text'])
        self.assertIn('全局工作图与共享读取', descriptions[2]['text'])
        self.assertNotIn('W7.4→', json.dumps(result, ensure_ascii=False))
    def test_retired_lineage_node_is_history_even_if_last_session_was_active(self):
        original = source()
        original['nodes'][0]['origin'] = 'archived-session-lineage-projection'
        node = wx.build_experience_model(original)['nodes'][0]
        self.assertTrue(node['historical'])
        self.assertFalse(node['current'])
        self.assertEqual(node['status'], '历史记录')

    def test_input_gates_require_explicit_stage_evidence_and_keep_and(self):
        for state, expected in [('satisfied','ready'), ('unsatisfied','waiting'), ('unknown','unknown'), ('stale','unknown'), ('conflicting','unknown')]:
            self.assertEqual(wx._condition_readiness({'state':state,'confirmation':{'effective_status':'confirmed'}}), expected)
            self.assertEqual(wx._condition_readiness({'state':state,'confirmation':{'effective_status':'unknown'}}), 'unknown')
        model = wx.build_experience_model(source())
        model['edges'] = [dict(id='gate-'+str(i), **{'from': identity, 'to':'W3-work'}, kind='condition',
                              label='隔离阶段输入', stage='实现前', status=state, readiness=state, group='inputs')
                          for i,(identity,state) in enumerate(zip(['W1-work','W2-work','W4-work'],['ready','waiting','unknown']))]
        vendor = ROOT / 'packages/project-orrery-observatory/src/project_orrery_observatory/vendor/elk.bundled.js'
        result = self.js("const ELK=require("+json.dumps(str(vendor))+");const view=experienceView(model,{tab:'execution'}),spec=experienceLayoutInput(view);new ELK().layout(spec.graph).then(layout=>console.log(JSON.stringify({gates:experienceInputGates(view,layout),operators:spec.operators,boxes:layout.children})));", model)
        self.assertEqual({g['state'] for g in result['gates']}, {'ready','waiting'})
        self.assertEqual(len(result['operators']), 1)
        for gate in result['gates']:
            for box in result['boxes']:
                self.assertFalse(gate['x']+9 > box['x'] and gate['x']-9 < box['x']+box['width']
                                 and gate['y']+10 > box['y'] and gate['y']-10 < box['y']+box['height'])

    def test_unresolved_reference_is_history_only_and_reuses_exact_identity(self):
        from project_orrery_observatory.workstream_relation_graph import _sanitize_parent_references, RelationGraphUnavailable
        original = source()
        reference = {"reference_id": "archive-reference-test", "source_workstream_id": "W1-work",
                     "target_workstream_id": "MISSING", "task_base_oid": "a" * 40, "validated_head": "a" * 40,
                     "source_evidence_id": "retired-session-archive:sha256:" + "b" * 64,
                     "status": "unknown", "reason": "target-archive-missing"}
        original["unresolved_parent_references"] = _sanitize_parent_references([reference], {"W1-work"})
        model = wx.build_experience_model(original)
        result = self.js("console.log(JSON.stringify(['execution','history'].map(tab=>{const v=experienceView(model,{tab});return {ids:v.nodes.map(n=>n.id),edges:v.edges.map(e=>e.kind),operators:experienceLayoutInput(v).operators}})));", model)
        self.assertNotIn("unresolved-reference", result[0]["edges"])
        self.assertNotIn("MISSING", result[0]["ids"])
        self.assertIn("unresolved-reference", result[1]["edges"])
        self.assertIn("MISSING", result[1]["ids"])
        self.assertFalse(result[1]["operators"])
        original["nodes"].append({"workstream_id": "MISSING", "display_name": "真实标题"})
        model = wx.build_experience_model(original)
        self.assertEqual(sum(n["id"] == "MISSING" for n in model["nodes"]), 1)
        self.assertEqual(next(n for n in model["nodes"] if n["id"] == "MISSING")["title"], "真实标题")
        with self.assertRaises(RelationGraphUnavailable):
            _sanitize_parent_references([dict(reference, status="confirmed")], {"W1-work"})
        with self.assertRaises(RelationGraphUnavailable):
            _sanitize_parent_references([reference, reference], {"W1-work"})

    def js(self, code, model=None):
        program = wx.WORKSTREAM_EXPERIENCE_MODEL_JS + '\nconst model=' + json.dumps(model or wx.build_experience_model(source())) + ';\n' + code
        result = subprocess.run(['node', '-'], input=program, text=True, capture_output=True, cwd=ROOT, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_source_preserved_and_currentness_not_inferred(self):
        original = source(); before = copy.deepcopy(original)
        model = wx.build_experience_model(original)
        self.assertEqual(original, before)
        self.assertEqual(len(model['nodes']), 4)
        self.assertEqual(len(model['edges']), 3)
        self.assertEqual([n['current'] for n in model['nodes']], [True, False, False, True])
        self.assertEqual(model['nodes'][1]['status'], '状态待核对')
        self.assertEqual(model['nodes'][2]['status'], '历史记录')
        self.assertEqual(model['edges'][0]['from'], 'W2-work')
        self.assertEqual(model['edges'][0]['source'], original['edges'][0])
        model['nodes'][0]['source']['display_name'] = 'changed'
        self.assertEqual(original, before)

    def test_registry_all_eleven_without_duplicate_workers(self):
        actual = registry_source()
        packages = actual['planning_context']['planning']['plans'][0]['packages']
        model = wx.build_experience_model(actual)
        self.assertEqual([w['package_id'] for w in model['work_items']], [p['package_id'] for p in packages])
        self.assertTrue({'B', 'C', 'D', 'E', 'Q2', 'Q3', 'Q4', 'Q5', 'K3', 'K6', 'EXCL'} <= {w['package_id'] for w in model['work_items']})
        self.assertEqual(sum(not n.get('planned_work') for n in model['nodes']), 3)
        self.assertEqual(sum(bool(n.get('planned_work')) for n in model['nodes']), sum(not p['task_ids'] for p in packages))
        mapped = [w for w in model['work_items'] if w['package_id'] in ('B', 'C', 'K3')]
        self.assertEqual(len({w['display_ids'][0] for w in mapped}), 1)
        self.assertTrue(all(w['status'] == '已关联 · 包进展待核对' for w in mapped))
        self.assertFalse(any(e['from'] == e['to'] for e in model['edges']))
        visible = self.js("const v=experienceView(model,{tab:'execution'});console.log(JSON.stringify(v.nodes.map(n=>n.id)));", model)
        self.assertTrue(all(set(w['display_ids']) <= set(visible) for w in model['work_items']))

    def test_plan_source_changes_rebuild_labels_mapping_and_removal(self):
        original = registry_source()
        before = wx.build_experience_model(original)
        changed = copy.deepcopy(original)
        plan = changed['planning_context']['planning']['plans'][0]
        package = next(p for p in plan['packages'] if p['package_id'] == 'D')
        original_item = next(w for w in before['work_items'] if w['package_id'] == 'D')
        mapped_id = changed['nodes'][0]['workstream_id']
        package['label'] = '更新后的D'; package['task_ids'] = [mapped_id]
        after = wx.build_experience_model(changed)
        item = next(w for w in after['work_items'] if w['package_id'] == 'D')
        self.assertEqual(item['id'], original_item['id'])
        self.assertEqual(item['display_ids'], [mapped_id])
        self.assertEqual(item['label'], '更新后的D')
        self.assertNotIn(original_item['id'], {n['id'] for n in after['nodes']})
        plan['packages'] = [p for p in plan['packages'] if p['package_id'] != 'D']
        for p in plan['packages']:
            p['depends_on'] = [d for d in p['depends_on'] if d['package_id'] != 'D']
        removed = wx.build_experience_model(changed)
        self.assertNotIn(item['id'], {w['id'] for w in removed['work_items']})
        self.assertTrue(all(item['id'] not in e['id'] for e in removed['edges']))

    def test_default_sources_and_strict_plan_are_not_relaxed(self):
        from project_orrery_core.planning_context import planning_input_paths, DEFAULT_PLANNING_INPUTS, _parse_annotation
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(planning_input_paths(), list(DEFAULT_PLANNING_INPUTS))
        self.assertEqual(len(DEFAULT_PLANNING_INPUTS), 3)
        plan = registry_source()['planning_context']['planning']['plans'][0]
        plan['packages'][0]['runtime_condition'] = 'active'
        with self.assertRaises(ValueError):
            _parse_annotation('<!-- orrery:plan-packages:v1 -->\n```json\n' + json.dumps(plan) + '\n```')

    def test_history_isolated_collapses_without_losing_search_or_selection(self):
        model = wx.build_experience_model(source())
        lone = dict(model['nodes'][0], id='LONE', code='LONE', source={})
        model['nodes'].append(lone)
        result = self.js("console.log(JSON.stringify([experienceView(model,{tab:'history'}),experienceView(model,{tab:'history',query:'LONE'}),experienceView(model,{tab:'history',selection:{kind:'node',id:'LONE'}}),experienceView(model,{tab:'history',showIsolated:true})].map(v=>({ids:v.nodes.map(n=>n.id),collapsed:v.collapsed}))));", model)
        self.assertNotIn('LONE', result[0]['ids']); self.assertIn('LONE', result[0]['collapsed'])
        for view in result[1:]:
            self.assertIn('LONE', view['ids'])
        self.assertEqual(len(model['nodes']), 5)

    def test_filtered_edges_do_not_make_historical_orphans(self):
        p = source(); p['edges'].append({'relation_id': 'old', 'source_workstream_id': 'W4-work', 'target_workstream_id': 'W1-work', 'relation_type': 'derived_from', 'lifecycle': 'cancelled'})
        model = wx.build_experience_model(p)
        model['edges'] = []  # Emulate a narrower consumer filter, not absence of evidence.
        result = self.js("console.log(JSON.stringify(experienceView(model,{tab:'history'}).nodes.map(n=>n.id)));", model)
        self.assertEqual(len(result), 4)

    def test_execution_planned_work_never_collapses_as_history_orphan(self):
        model = wx.build_experience_model(registry_source())
        result = self.js("const v=experienceView(model,{tab:'execution'});console.log(JSON.stringify(v.nodes.filter(n=>n.planned_work).map(n=>n.code)));", model)
        self.assertEqual(set(result), {'D', 'E', 'Q3', 'Q4', 'Q5', 'K6', 'DOC-DEMO'})

    def test_conflicted_observation_not_running(self):
        p = source(); p['planning_context']['actual_tasks'] = [{'workstream_id': 'W1-work', 'source_conflicts': ['conflict']}]
        self.assertFalse(wx.build_experience_model(p)['nodes'][0]['current'])

    def test_two_stages_and_auxiliary_identity_preserved(self):
        p = source()
        requirements = []
        for stage in ('phase-a', 'phase-b'):
            requirements.append({'requirement_id': stage, 'requirement': {'producer_workstream_id': 'W1-work',
                'consumer_workstream_id': 'W2-work', 'required_delivery': {'kind': 'preview'},
                'required_for': 'validation', 'checkpoint': stage}, 'historical_delivery_recorded': stage == 'phase-a'})
        p['planning_context']['delivery_conditions'] = {'requirements': requirements, 'auxiliary_endpoints': [
            {'auxiliary_workstream_id': 'W1-G2-help', 'parent_workstream_id': 'W1-work'},
            {'auxiliary_workstream_id': 'W9-G2-missing', 'parent_workstream_id': 'W9-missing'}]}
        m = wx.build_experience_model(p)
        self.assertEqual(len(m['nodes']), 5)
        self.assertTrue(m['nodes'][-1]['auxiliary'])
        self.assertEqual(sum(v['count'] for v in m['modules']), 4)
        edges = [e for e in m['edges'] if e['kind'] == 'condition']
        self.assertEqual(len(edges), 2)
        self.assertNotEqual(edges[0]['stage'], edges[1]['stage'])
        self.assertNotEqual(edges[0]['status'], edges[1]['status'])

    def test_module_one_hop_not_transitive(self):
        result = self.js("const v=experienceView(model,{tab:'history',sub:'module',module:'documentation-system'});console.log(JSON.stringify({ids:v.nodes.map(n=>n.id),outside:v.outside,edges:v.edges.map(e=>e.id)}));")
        self.assertEqual(result['ids'], ['W1-work', 'W2-work', 'W3-work'])
        self.assertEqual(result['outside'], ['W3-work'])
        self.assertEqual(result['edges'], ['r12', 'r23'])

    def test_module_overview_uses_evidence(self):
        result = self.js("const v=experienceView(model,{tab:'history',sub:'module'});console.log(JSON.stringify(v));")
        self.assertEqual(len(result['nodes']), 3)
        self.assertEqual(sorted(e['members'][0] for e in result['edges']), ['r23', 'r34'])

    def test_execution_preserves_inputs_without_all_old_active(self):
        result = self.js("const v=experienceView(model,{tab:'execution'});console.log(JSON.stringify({ids:v.nodes.map(n=>n.id),edges:v.edges.map(e=>e.id)}));")
        self.assertEqual(result['ids'], ['W1-work', 'W2-work', 'W4-work'])
        self.assertEqual(result['edges'], ['r12'])

    def test_known_deliveries_remain_visible_when_no_session_is_current(self):
        m = wx.build_experience_model(source())
        for node in m['nodes']:
            node['current'] = False
        m['edges'] = [dict(id='known', **{'from': 'W1-work', 'to': 'W2-work'}, kind='condition', label='预览交付', stage='实现前', status='当前待核对')]
        result = self.js("const v=experienceView(model,{tab:'execution'});console.log(JSON.stringify({ids:v.nodes.map(n=>n.id),edges:v.edges.map(e=>e.id),current:v.nodes.some(n=>n.current)}));", m)
        self.assertEqual(result, {'ids': ['W1-work', 'W2-work'], 'edges': ['known'], 'current': False})

    def test_search_external_count_only_counts_visible_identities(self):
        result = self.js("const v=experienceView(model,{tab:'history',sub:'module',module:'documentation-system',query:'W1'});console.log(JSON.stringify({ids:v.nodes.map(n=>n.id),outside:v.outside}));")
        self.assertEqual(result, {'ids': ['W1-work', 'W2-work'], 'outside': []})

    def test_layout_real_elk_routes_and_vertical_and(self):
        model = wx.build_experience_model(source())
        model['edges'] = [dict(id='a', **{'from': 'W1-work', 'to': 'W3-work'}, kind='condition', label='预览交付', stage='验证前', status='历史已交付 · 当前待核对', group='and'),
                          dict(id='b', **{'from': 'W2-work', 'to': 'W3-work'}, kind='condition', label='验证结果', stage='验证前', status='尚缺满足依据', group='and')]
        vendor = ROOT / 'packages/project-orrery-observatory/src/project_orrery_observatory/vendor/elk.bundled.js'
        result = self.js("const ELK=require(" + json.dumps(str(vendor)) + ");const spec=experienceLayoutInput(experienceView(model,{tab:'history'}));new ELK().layout(spec.graph).then(result=>console.log(JSON.stringify({result,operators:spec.operators})));", model)
        self.assertEqual(len(result['operators']), 1)
        graph = result['result']; boxes = graph['children']
        op = next(n for n in boxes if n['id'] == '__and__:and')
        self.assertEqual(op['width'], 8)
        self.assertGreaterEqual(op['height'], 64)
        self.assertEqual(len(graph['edges']), 3)
        for i, a in enumerate(boxes):
            for b in boxes[i+1:]:
                self.assertTrue(a['x'] + a['width'] <= b['x'] or b['x'] + b['width'] <= a['x'] or a['y'] + a['height'] <= b['y'] or b['y'] + b['height'] <= a['y'])
        for edge in graph['edges']:
            self.assertTrue(edge['sections'])
            for section in edge['sections']:
                points = [section['startPoint'], *section.get('bendPoints', []), section['endPoint']]
                for a, b in zip(points, points[1:]):
                    self.assertTrue(abs(a['x'] - b['x']) < 1e-7 or abs(a['y'] - b['y']) < 1e-7)
            for label in edge['labels']:
                self.assertGreaterEqual(label['height'], len(label['text'].splitlines()) * 22)

    def test_different_stages_not_and_merged(self):
        result = self.js("const v=experienceView(model,{tab:'history'});v.edges=v.edges.slice(0,2).map((e,i)=>({...e,group:'bad',stage:String(i)}));console.log(JSON.stringify(experienceLayoutInput(v).operators));")
        self.assertEqual(result, [])

    def test_shell_is_new_default_and_escapes_source(self):
        p = source(); p['nodes'][0]['display_name'] = '</script><script>bad()</script>'
        page = wx.render_workgraph_shell(wx.render_workstream_experience(p))
        self.assertNotIn('<script>bad()', page)
        self.assertIn('执行视图', page); self.assertIn('历史脉络', page)
        self.assertNotIn('class="sidebar"', page)
        self.assertNotIn('data-wg-lens', page)
        self.assertIn('data-wx-inspector hidden', page)
        self.assertIn('data-wx-check', page)

    def test_builder_dynamic_and_template_parity(self):
        import build_unified_observatory as builder
        with mock.patch.object(builder, '_render_integrated_unified_site', return_value=('integrated',)) as integrated:
            self.assertEqual(builder.render_unified_site(ROOT, mode='dynamic'), ('integrated',))
            integrated.assert_called_once()
        from project_orrery_observatory.unified_observatory import render_unified_loading_shell
        page = render_unified_loading_shell()
        self.assertIn('项目观测台', page)
        self.assertIn('#dashboard', page)
        self.assertIn('#workspace-maintenance', page)
        self.assertIn('article.__orreryGraphRuntime?.restore', builder._DYNAMIC_GRAPH_HYDRATION_JS)
        self.assertEqual((ROOT / 'scripts/docsite/build_unified_observatory.py').read_bytes(),
                         (ROOT / 'skills/project-orrery/assets/project-template/scripts/docsite/build_unified_observatory.py').read_bytes())

    def test_new_reading_state_restores_fresh_ids_and_missing_exit(self):
        remember = 'function remember(' + wx.WORKSTREAM_EXPERIENCE_JS.split('function remember(', 1)[1].split('async function restore(', 1)[0]
        restore = 'async function restore(' + wx.WORKSTREAM_EXPERIENCE_JS.split('async function restore(', 1)[1].split("all('[data-wx-tab]')", 1)[0]
        harness = r'''
const assert=require('node:assert/strict');
const state={tab:'history',sub:'module',module:'documentation-system',query:'W1',language:'zh',zoom:.8,showCheck:false,focus:{kind:'edge',id:'r12'},selection:{kind:'edge',id:'r12'}};
const nodes=new Map(model.nodes.map(n=>[n.id,n])),edges=new Map(model.edges.map(e=>[e.id,{...e,source:{version:2}}]));
const viewport={scrollLeft:37,scrollTop:85},raw={open:true,dataset:{wxDisclosure:'edge:r12'}};
const controls=new Map(['[data-wx-ledger]','[data-wx-check]','[data-wx-coverage]','[data-wx-reading-status]','[data-wx-chain]'].map(k=>[k,{open:true,value:'',textContent:''}]));
const q=s=>controls.get(s),all=s=>s.endsWith('[open]')?(raw.open?[raw]:[]):[raw];
let selectedObject=null;function close(){state.selection=null;selectedObject=null}
async function render(){}function detail(kind,id){selectedObject=(kind==='node'?nodes:edges).get(id);state.selection={kind,id};return true}
'''
        checks = r'''
(async()=>{
const saved=remember();assert.equal(saved.selection.item,undefined);assert.equal(saved.tab,'history');assert.equal(saved.module,'documentation-system');
raw.open=false;await restore(saved);assert.equal(selectedObject,edges.get('r12'));assert.equal(selectedObject.source.version,2);assert.ok(raw.open);assert.equal(state.language,'zh');assert.equal(viewport.scrollTop,85);
close();state.focus=null;raw.open=false;const cleared=remember();await restore(cleared);assert.equal(selectedObject,null);assert.equal(state.focus,null);assert.equal(raw.open,false);
edges.delete('r12');await restore(saved);assert.equal(state.selection,null);assert.equal(state.focus,null);assert.match(q('[data-wx-reading-status]').textContent,/已退出/);
console.log(JSON.stringify({fresh:true,clear:true,missing:true}));
})().catch(e=>{console.error(e);process.exitCode=1});
'''
        self.assertEqual(self.js(harness + remember + restore + checks), {'fresh': True, 'clear': True, 'missing': True})

    def test_atomic_refresh_honors_late_clear_and_tab_change(self):
        import build_unified_observatory as builder
        activate = 'async function activate(' + builder._DYNAMIC_GRAPH_HYDRATION_JS.split('async function activate(', 1)[1].split('function fail', 1)[0]
        harness = r'''
const assert=require('node:assert/strict');let appliedGeneration=-1,appliedHash='',stopped=false,continuous=false,restores=[];
const runtimeReceipt={delivery_attempts:0,offscreen_layouts:0,atomic_swaps:0,activation_failures:0,generations:[]};
const oldState={tab:'history',sub:'module',module:'documentation-system',focus:{kind:'edge',id:'r12'},selection:{kind:'edge',id:'r12'},disclosures:['edge:r12']};
const current={id:'workstream-relation-graph',__orreryGraphRuntime:{state:oldState},classList:{contains:()=>true},getBoundingClientRect:()=>({width:900}),after(){},replaceWith(){this.swapped=true}};
const article={tagName:'ARTICLE',style:{setProperty(){}},dataset:{wgLayoutReady:'true',wgGeometryPassed:'true'},classList:{add(){},remove(){}},querySelectorAll:()=>[],remove(){this.removed=true},__orreryGraphRuntime:{state:{}}};
const window={__orreryWorkstreamGraph:current.__orreryGraphRuntime},document={hidden:false,createElement:()=>({content:{firstElementChild:article}})};
const slot=()=>current,remember=graph=>JSON.parse(JSON.stringify(graph.state)),sampleVisual=()=>{},installStyle=()=>{},publishReceipt=()=>{};
const run=()=>{window.__orreryWorkstreamGraph=article.__orreryGraphRuntime};class ELK{}
const waitFor=async test=>assert.ok(test());
async function restore(target,saved){restores.push(saved);if(continuous)oldState.tab=oldState.tab==='history'?'execution':'history';else if(restores.length===1){oldState.tab='execution';oldState.module=null;oldState.focus=null;oldState.selection=null;oldState.disclosures=[]}target.__orreryGraphRuntime.state=saved}
const envelope={generation:1,status:'ready',browser_delivery:{contract_type:'workstream-graph-browser-delivery-v1',panel_html:'<article></article>',projection_hash:'new'}};
'''
        checks = r'''
(async()=>{assert.equal(await activate(envelope),true);assert.equal(restores.length,2);assert.equal(window.__orreryWorkstreamGraph.state.selection,null);assert.equal(window.__orreryWorkstreamGraph.state.tab,'execution');assert.deepEqual(window.__orreryWorkstreamGraph.state.disclosures,[]);
continuous=true;restores=[];current.id='workstream-relation-graph';current.swapped=false;article.removed=false;assert.equal(await activate({...envelope,generation:2}),false);assert.equal(restores.length,3);assert.ok(article.removed&&!current.swapped);console.log(JSON.stringify({lateClear:true,bounded:true}));})().catch(e=>{console.error(e);process.exitCode=1});
'''
        self.assertEqual(self.js(harness + activate + checks), {'lateClear': True, 'bounded': True})

    def test_elk_failure_removes_old_geometry_but_keeps_same_facts(self):
        render = 'async function render(' + wx.WORKSTREAM_EXPERIENCE_JS.split('async function render(', 1)[1].split('function remember(', 1)[0]
        harness = r'''
const state={tab:'execution'},page={dataset:{}},viewport={hidden:false},controls=new Map();
const q=s=>{if(!controls.has(s))controls.set(s,{});return controls.get(s)},all=()=>[];
let revision=0,currentView=null,layout={old:true},cleared=false,facts=null;
const svg={replaceChildren(){cleared=true}},refreshChains=()=>{},list=v=>{facts=v};
'''
        checks = r'''
render().then(()=>console.log(JSON.stringify({cleared,layout,hidden:viewport.hidden,ready:page.dataset.wgLayoutReady,geometry:page.dataset.wgGeometryPassed,error:q('[data-wx-error]').textContent,ledger:q('[data-wx-ledger]').open,nodes:facts.nodes.length,edges:facts.edges.length})));
'''
        result = self.js(harness + render + checks)
        self.assertTrue(result['cleared'] and result['hidden'] and result['ledger'])
        self.assertIsNone(result['layout'])
        self.assertEqual(result['ready'], 'false')
        self.assertEqual(result['geometry'], 'false')
        self.assertIn('ELK', result['error'])
        self.assertEqual((result['nodes'], result['edges']), (3, 1))


if __name__ == '__main__':
    unittest.main()
