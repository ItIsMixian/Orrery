"""Pure coverage rules plus an explicitly named isolated journal upgrade case."""
import copy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'packages/project-orrery-core/src'))
from project_orrery_core import acceptance_responsibility as ar, task_operations as op
from project_orrery_core.operation_context import digest, OperationError, shape


def scenario(responsibility='both'):
    binding = dict(plan_id='plan', package_id='demo', authority_sha='a'*40, plan_path='docs/plan.md',
        anchor='package-demo', registry_revision=1, scope_ref='full', scope_revision=1, purpose='A result', evidence_refs=[])
    requirements = dict(workstream_id='worker', binding=binding, required_scopes=['story'], requires_review=False, input_refs=[])
    policy = dict(policy_id='acceptance', revision=1, plan_id='plan', package_id='demo', plan_sha='a'*40,
        plan_path='docs/plan.md', anchor='package-demo', requirements_sha256=digest(ar.base_requirements(requirements)),
        scopes=[dict(scope_ref='story', responsibility=responsibility, technical=None if responsibility == 'user' else
            dict(assessor_refs=['reviewer'], condition_ids=['animation', 'package'], evidence_modes=['author-verified-input']))])
    policy['sha256'] = digest(policy)
    item = dict(plan_id='plan', package_id='demo', scope_ref='story', delivery_ref='delivery:one', version='b'*40)
    delivery = dict(delivery_ref='delivery:one', head_oid='b'*40, coverage=[item], completeness='complete', remaining_scope=[])
    return dict(binding_ref='binding:one', workstream_id='worker', binding=binding, requirements=requirements,
        acceptance_policy=policy, assessments={}, deliveries={'delivery:one':delivery}, current_delivery='delivery:one',
        reviews={}, acceptance={}, rework=[], closed=False, closed_coverage=[], last_close=None)


def accept_user(state, decision='accepted'):
    item = state['deliveries'][state['current_delivery']]['coverage'][0]
    state['acceptance'][op._coverage_key(item)] = [dict(feedback_id='user-one', revision=1, active=True,
                                                     decision=decision, source='agent-transcribed')]


def assessment(state, identity='assessment-one', decision='passed', supersedes=()):
    value = dict(assessment_id=identity, assessor_ref='reviewer', binding_ref=state['binding_ref'],
        acceptance_policy_sha256=state['acceptance_policy']['sha256'], assertions=[dict(delivery_ref='delivery:one',
        version='b'*40, scope_ref='story', condition_id=condition, decision=decision,
        evidence_mode='author-verified-input', evidence_refs=[dict(ref='proof:'+condition, sha256='c'*64)],
        supersedes=list(supersedes)) for condition in ('animation', 'package')])
    ar.validate_assessment(value, state, 'reviewer')
    state['assessments'][identity] = dict(payload=value, source_ref='source:'+identity, source_sha256=digest(value))
    return state['assessments'][identity]


class ResponsibilityTests(unittest.TestCase):
    def migrated(self, responsibility='technical'):
        state=scenario(responsibility)
        state['requirements']['requires_review']=True
        policy=state['acceptance_policy']
        policy['requirements_sha256']=digest(ar.base_requirements(state['requirements']))
        policy['technical_authority']=dict(authority_id='central',mode='central',assessor_ref='reviewer',
            decision_host_ref='host',decision_session_ref='central-session',approval_ref='docs/decision.md',approval_sha='a'*40)
        policy['task_review_migration']=dict(migration_id='migration',historical_target_sha256='e'*64,
            original_requirements_sha256=policy['requirements_sha256'],original_requires_review=True,
            replaces='generic-native-review-required',replacement='authorized-technical-acceptance',applies_to='completed-task-close',
            coverage=copy.deepcopy(state['deliveries']['delivery:one']['coverage']),approval_ref='docs/decision.md',approval_sha='a'*40)
        policy['sha256']=digest({k:v for k,v in policy.items() if k!='sha256'})
        return state

    def central_assessment(self,state,identity='central-one',mode='central'):
        legacy=copy.deepcopy(state); legacy['acceptance_policy'].pop('technical_authority')
        record=assessment(legacy,identity)
        payload=record['payload']
        payload['decision_provenance']=dict(authority_id='central',mode=mode,decision_host_ref='host',
            decision_session_ref='central-session',decided_at='2026-09-17T00:00:00Z',decision_source=dict(ref='decision',sha256='f'*64))
        ar.validate_assessment(payload,state,'recorder')
        state['assessments'][identity]=record
        return record

    def test_central_decision_and_recorder_are_separate(self):
        state=self.migrated(); record=self.central_assessment(state)
        self.assertTrue(ar.close_eligibility(state)['eligible'])
        self.assertTrue(state['requirements']['requires_review'])
        self.assertFalse(state['reviews'])
        self.assertEqual(ar.task_review_requirement(state)['status'],'explicitly-replaced')
        record['payload']['decision_provenance']['decision_session_ref']='same-member-worker'
        with self.assertRaises(OperationError): ar.validate_assessment(record['payload'],state,'reviewer')

    def test_migration_does_not_remove_user_or_negative_feedback_gate(self):
        state=self.migrated('both'); self.central_assessment(state)
        self.assertFalse(ar.close_eligibility(state)['eligible'])
        accept_user(state); self.assertTrue(ar.close_eligibility(state)['eligible'])
        accept_user(state,'rejected'); self.assertFalse(ar.close_eligibility(state)['eligible'])

    def test_migration_does_not_cover_another_version_or_policy(self):
        state=self.migrated(); self.central_assessment(state)
        state['acceptance_policy']['task_review_migration']['coverage'][0]['version']='c'*40
        self.assertIn('required-native-review-missing',ar.close_eligibility(state)['reasons'])

    def test_authority_cannot_be_inferred_from_assessor_identity(self):
        state=self.migrated()
        legacy=copy.deepcopy(state); legacy['acceptance_policy'].pop('technical_authority')
        record=assessment(legacy)
        with self.assertRaises(OperationError): ar.validate_assessment(record['payload'],state,'reviewer')

    def test_applicability_has_independent_exact_supersession(self):
        state=self.migrated()
        target=dict(plan_id='plan',package_id='demo',workstream_id='worker',registry_path='docs/registry.md',
            registry_revision=2,registry_sha256='a'*64,package_sha256='b'*64,input_requirements_sha256='c'*64,
            producer_mappings_sha256='d'*64,plan=dict(path='docs/plan.md',anchor='package-demo',bound_blob='a'*40,current_blob='a'*40),
            input_evidence=[],reviewed_changes=[])
        state['acceptance_policy']['task_review_migration']['scope_applicability_target']=target
        policy=state['acceptance_policy']; policy['sha256']=digest({k:v for k,v in policy.items() if k!='sha256'})
        first=self.central_assessment(state,'first')
        first['payload']['scope_applicability']=dict(target_sha256=digest(target),decision='not-applicable',reason='Needs correction',
            evidence_refs=[dict(ref='proof',sha256='a'*64)],supersedes=[])
        ar.validate_assessment(first['payload'],state,'recorder')
        second=self.central_assessment(state,'second')
        second['payload']['scope_applicability']={**copy.deepcopy(first['payload']['scope_applicability']),'decision':'applicable'}
        self.assertEqual(ar.applicability_decision(state)['status'],'conflict')
        second['payload']['scope_applicability']['supersedes']=[dict(assessment_id='first',source_sha256=first['source_sha256'])]
        ar.validate_assessment(second['payload'],state,'recorder')
        self.assertEqual(ar.applicability_decision(state)['status'],'matched')
        self.assertEqual(ar.applicability_decision(state,invalid_sources=[second['source_ref']])['status'],'revoked')
        self.assertFalse(second['payload']['assertions'][0]['supersedes'])
        second['payload']['scope_applicability']['supersedes'][0]['source_sha256']='0'*64
        with self.assertRaises(OperationError): ar.validate_assessment(second['payload'],state,'recorder')

    def setUp(self):
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('no processes')))
        self.enterContext(patch('socket.socket', side_effect=AssertionError('no network')))

    def test_technical_result_does_not_forge_user_feedback(self):
        state = scenario('technical'); assessment(state)
        self.assertTrue(ar.close_eligibility(state)['eligible'])
        self.assertEqual(ar.acceptance_state(state)[0]['user']['status'], 'unverified')
        self.assertFalse(state['acceptance'])

    def test_both_requires_two_independent_axes(self):
        state = scenario(); assessment(state)
        self.assertFalse(ar.close_eligibility(state)['eligible'])
        accept_user(state)
        self.assertTrue(ar.close_eligibility(state)['eligible'])

    def test_user_scope_does_not_require_an_invented_technical_product(self):
        state = scenario('user'); accept_user(state)
        self.assertTrue(ar.close_eligibility(state)['eligible'])

    def test_all_conditions_required(self):
        state = scenario('technical'); row = assessment(state)
        row['payload']['assertions'].pop()
        self.assertEqual(ar.acceptance_state(state)[0]['technical']['missing_condition_ids'], ['package'])
        self.assertFalse(ar.close_eligibility(state)['eligible'])

    def test_conflicts_require_exact_supersession(self):
        state = scenario('technical'); old = assessment(state)
        assessment(state, 'assessment-two', 'failed')
        self.assertEqual(ar.acceptance_state(state)[0]['status'], 'conflict')
        bad = state['assessments']['assessment-two']
        assessment(state, 'assessment-three', supersedes=[dict(assessment_id='assessment-one', source_sha256=old['source_sha256']),
                                                         dict(assessment_id='assessment-two', source_sha256=bad['source_sha256'])])
        self.assertTrue(ar.close_eligibility(state)['eligible'])

    def test_revocation_and_negative_feedback_block_technical_close(self):
        state = scenario('technical'); row = assessment(state)
        self.assertFalse(ar.close_eligibility(state, invalid_sources=[row['source_ref']])['eligible'])
        accept_user(state, 'rejected')
        self.assertFalse(ar.close_eligibility(state)['eligible'])

    def test_legacy_is_unconfigured_not_technical_pass(self):
        state = scenario(); state['acceptance_policy'] = None; accept_user(state)
        self.assertEqual(ar.acceptance_state(state)[0]['status'], 'legacy-unconfigured')
        self.assertFalse(ar.close_eligibility(state)['eligible'])

    def test_policy_hash_full_coverage_and_binding(self):
        state = scenario(); ar.validate_policy(state['acceptance_policy'], state['requirements'])
        for field in ('plan_sha', 'requirements_sha256', 'sha256'):
            value = copy.deepcopy(state['acceptance_policy']); value[field] = 'd'*len(value[field])
            with self.assertRaises(OperationError): ar.validate_policy(value, state['requirements'])
        value = copy.deepcopy(state['acceptance_policy']); value['scopes'] *= 2
        value['sha256'] = digest({k:v for k,v in value.items() if k != 'sha256'})
        with self.assertRaises(OperationError): ar.validate_policy(value, state['requirements'])

    def test_exact_version_no_inheritance(self):
        state = scenario(); assessment(state); accept_user(state)
        changed = copy.deepcopy(state['deliveries']['delivery:one'])
        changed['coverage'][0]['version'] = 'e'*40
        state['deliveries']['delivery:one'] = changed
        self.assertFalse(ar.close_eligibility(state)['eligible'])

    def test_close_evidence_later_changes_invalidate_not_erase(self):
        state = scenario(); assessment(state); accept_user(state)
        result = ar.close_eligibility(state)
        state['closed'] = True
        state['last_close'] = dict(schema_version=2, operation_id='close-one', payload=dict(reason='completed',
            acceptance_policy_sha256=result['policy_sha256'], acceptance_evidence_digest=result['evidence_digest']))
        self.assertEqual(ar.closure_current(state)['status'], 'valid')
        accept_user(state, 'changes-requested')
        self.assertEqual(ar.closure_current(state)['status'], 'invalidated')
        self.assertEqual(state['last_close']['operation_id'], 'close-one')

    def test_new_schema_boolean_and_reserved_tokens_enforced(self):
        shape(True, {'type':'boolean'})
        with self.assertRaises(OperationError): shape(1, {'type':'boolean'})
        with self.assertRaises(OperationError): shape('default', {'not':{'enum':['default']}})

    def test_native_review_requirement_is_not_dropped(self):
        state = scenario('technical'); assessment(state); state['requirements']['requires_review'] = True
        self.assertIn('required-native-review-missing', ar.close_eligibility(state)['reasons'])


class PolicyUpgradeJournalTests(unittest.TestCase):
    """Actual isolated journal and CAS, not independent-author trust evidence."""
    def test_legacy_upgrade_preserves_binding_and_requires_original_review(self):
        from tests.test_task_operations import FixtureRun
        from project_orrery_core import operation_context as oc
        run = FixtureRun()  # Existing controlled fixture initializes its own Git root.
        with patch('socket.socket',side_effect=AssertionError('no network')):
            try:
                run.bind()
                original=copy.deepcopy(op.query_operations(run.context)['events'][0])
                run.host.catalog=copy.deepcopy(run.host.catalog)
                run.host.catalog['catalog_version']=2
                for package in run.host.catalog['packages']:
                    binding=package['binding']
                    policy=dict(policy_id='explicit-'+binding['package_id'],revision=1,
                        **{k:binding[k] for k in ('plan_id','package_id','plan_path','anchor')},
                        plan_sha=binding['authority_sha'], requirements_sha256=digest(ar.base_requirements(package)),
                        scopes=[dict(scope_ref=scope,responsibility='user',technical=None) for scope in package['required_scopes']])
                    policy['sha256']=digest(policy)
                    package['acceptance_policy']=policy
                run.prepared=oc.prepare_operation_context(fixture=run.host,actor_ref='agent-one')
                run.context=run.prepared['context']
                policy=run.host.catalog['packages'][0]['acceptance_policy']
                payload=dict(previous_policy_sha256=None,policy_sha256=policy['sha256'],
                    requirements_sha256=policy['requirements_sha256'],reason_ref='fixture:plan')
                result=run.call('acceptance-policy',payload,key='upgrade')
                replay=run.call('acceptance-policy',payload,key='upgrade')
                self.assertEqual(replay['event'],result['event'])
                self.assertEqual(replay['result'],result['result'])
                with self.assertRaises(OperationError): run.call('acceptance-policy',payload,key='stale-policy')
                delivery=run.delivery()
                run.call('feedback',run.feedback_payload(delivery))
                row=op.query_operations(run.context)['packages'][0]
                self.assertIn('required-native-review-missing',row['close_eligibility']['reasons'])
                run.review(delivery)
                row=op.query_operations(run.context)['packages'][0]
                close={**run.close_payload(delivery), 'acceptance_policy_sha256':policy['sha256'],
                       'acceptance_evidence_digest':row['close_eligibility']['evidence_digest']}
                run.call('close',close)
                snapshot=op.query_operations(run.context)
                self.assertEqual(snapshot['events'][0],original)
                self.assertEqual(snapshot['packages'][0]['closure_current']['status'],'valid')
            finally:
                run.host.close()


if __name__ == '__main__': unittest.main()
