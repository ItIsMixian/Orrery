"""Explicitly selected disposable native chain; never targets the live project."""
import copy
import hashlib
import json
import subprocess
import time
import unittest
from unittest.mock import patch

from tests.test_local_operation_adapter import LocalProject
from project_orrery_core import acceptance_responsibility as ar, operation_context as oc
from project_orrery_core import task_operations as op, read_subscription as sub, read_source_collection as collections
from project_orrery_core.operation_source_evidence import record_source


class NativeAcceptanceReadSourceTests(unittest.TestCase):
    def test_legacy_preservation_and_two_independent_package_sources(self):
        from project_orrery_core import local_operation_adapter as local, read_authority_continuation as continuation
        original_popen = subprocess.Popen
        count, started = 0, time.monotonic()
        def bounded(*args, **kwargs):
            nonlocal count
            count += 1
            if count > 750 or time.monotonic()-started > 240:
                raise AssertionError('two-source isolated chain process/time bound')
            return original_popen(*args, **kwargs)
        with patch('subprocess.Popen',side_effect=bounded), patch('socket.socket',side_effect=AssertionError('no network')):
            p=LocalProject()
            try:
                first=p.prepare()
                host=oc.require_context(first['context'])['host']
                binding=host.catalog['packages'][0]['binding']
                result=op.record_operation(first['context'],workstream_id='task-one',kind='bind',payload=binding,
                    binding_ref=None,expected_revision=0,idempotency_key='bind-first')
                first_binding=result['result']['binding_ref']
                first_read=p.prepare(mode='read',history_ref=first['descriptor']['context_id'])
                self.assertEqual(sub.enable_subscription(p.root,context_ref=first_read['descriptor']['context_id'],
                    actor_ref='agent-one',host_ref='host-one',selection=[first_binding],include_future=True)['status'],'enabled')
                default=sub._read(host)
                default_path=sub._paths(p.root)[2]
                preserved_bytes=default_path.read_bytes()
                old_anchor, old_author=local._anchor(host.common)
                new_anchor={**old_anchor,'revision':2,'review_policy_paths':[*old_anchor['review_policy_paths'],'docs/review-b.md']}
                new_raw=json.dumps(new_anchor).encode('utf-8')
                new_path=p.fixture.root/'next-anchor.json'
                new_path.write_bytes(new_raw)
                inspection=continuation.inspect_authority_continuation(p.root,continuation_id='add-b',
                    new_anchor_path=new_path,actor_ref='agent-one',host_ref='host-one',slot_ids=[None])
                self.assertFalse(inspection['writes_performed'])
                approval=inspection['approval']
                self.assertEqual(inspection['material_sha256'],oc.digest(approval))
                p.write(p.plan_path,(p.root/p.plan_path).read_text(encoding='utf-8')+
                    '\n<a id="package-b"></a>\n### Package B\n\nPackage ID: package-b\nPurpose: Independent second result\n')
                p.commit('Temporary independent package B plan')
                second_grant={**copy.deepcopy(p.grant),'grant_id':'grant-two','package_id':'package-b',
                    'plan_sha':p.git('rev-parse','HEAD').strip(),'anchor':'package-b',
                    'review_policy_ref':'docs/review-b.md#review-b','required_scope_refs':['scope-b'],'input_source_refs':[]}
                p.policy.update(schema_version=2,read_authority_continuations=[approval])
                p.policy['grants'].append(second_grant)
                for grant in p.policy['grants']:
                    policy=dict(policy_id='policy-'+grant['package_id'],revision=1,
                        **{k:grant[k] for k in ('plan_id','package_id','plan_sha','plan_path','anchor')},
                        requirements_sha256=oc.digest(dict(required_scopes=grant['required_scope_refs'],
                            requires_review=False,input_refs=grant['input_source_refs'])),
                        scopes=[dict(scope_ref=s,responsibility='user',technical=None) for s in grant['required_scope_refs']])
                    policy['sha256']=oc.digest(policy)
                    grant['acceptance_policy']=policy
                review={**p.review,'policy_id':'review-b',**{k:second_grant[k] for k in ('plan_id','package_id','plan_sha','plan_path','anchor')}}
                p.write('docs/review-b.md','<!-- orrery:task-operation-review-policy:v1 -->\n```json\n'+json.dumps(review)+'\n```\n')
                p.write(p.policy_path,'<!-- orrery:operation-authorizations:v2 -->\n```json\n'+json.dumps(p.policy)+'\n```\n')
                p.commit('Explicit independent author approval of preservation and second grant')
                author_sha=p.git('rev-parse','HEAD').strip()
                p.git('update-ref',p.author_ref,author_sha)
                arguments=dict(continuation_id='add-b',new_anchor_path=new_path,actor_ref='agent-one',host_ref='host-one',
                               author_sha=author_sha,slot_ids=[None],idempotency_key='preserve-one')
                prepared=continuation.prepare_authority_continuation(p.root,**arguments)
                self.assertEqual(prepared['status'],'prepared')
                self.assertEqual(local._anchor(host.common)[0],old_anchor)
                receipt=continuation.prepare_authority_continuation(p.root,**arguments,apply=True)
                self.assertEqual(receipt['status'],'preserved')
                self.assertFalse(continuation.prepare_authority_continuation(p.root,**arguments,apply=True)['writes_performed'])
                apply_args=dict(continuation_id='add-b',receipt_sha256=receipt['receipt_sha256'],author_sha=author_sha,
                    expected_old_anchor_sha256=approval['old_anchor_sha256'],expected_old_anchor_revision=1,
                    new_anchor_path=new_path,new_anchor_sha256=approval['new_anchor_sha256'],
                    actor_ref='agent-one',host_ref='host-one',slot_ids=[None])
                self.assertEqual(continuation.apply_authority_continuation(p.root,**apply_args)['status'],'ready')
                applied=continuation.apply_authority_continuation(p.root,**apply_args,apply=True)
                self.assertEqual(applied['status'],'applied',applied)
                self.assertTrue(applied['writes_performed'])
                self.assertFalse(continuation.apply_authority_continuation(p.root,**apply_args,apply=True)['writes_performed'])
                self.assertEqual(local._anchor(host.common)[0],new_anchor)
                with patch('subprocess.Popen',side_effect=AssertionError('preserved reads spawn no Git')):
                    self.assertEqual(sub.SubscriptionReader(p.root).query()['status'],'ready')
                    self.assertEqual(default_path.read_bytes(),preserved_bytes)
                p.admit()
                second=local.prepare_local_context(p.root,policy_path=p.policy_path,grant_id='grant-two',actor_ref='agent-one',host_ref='host-one')
                second_host=oc.require_context(second['context'])['host']
                result=op.record_operation(second['context'],workstream_id='task-one',kind='bind',
                    payload=second_host.catalog['packages'][0]['binding'],binding_ref=None,expected_revision=1,idempotency_key='bind-second')
                second_binding=result['result']['binding_ref']
                read=local.prepare_local_context(p.root,policy_path=p.policy_path,grant_id='grant-two',actor_ref='agent-one',host_ref='host-one',
                    mode='read',history_ref=second['descriptor']['context_id'])
                self.assertEqual(sub.enable_subscription(p.root,context_ref=read['descriptor']['context_id'],actor_ref='agent-one',host_ref='host-one',
                    selection=[second_binding],include_future=True,slot_id='second')['status'],'enabled')
                second_value=sub._read(host,'second')
                members=[dict(slot_id=slot,subscription_revision=value['revision'],subscription_sha256=oc.digest(value),binding_refs=value['selection'])
                         for slot,value in [('legacy-default',default),('second',second_value)]]
                self.assertEqual(collections.configure_read_collection(p.root,'active',members,0,None,'two-independent')['status'],'configured')
                reader=collections.ReadSourceCollectionReader(p.root)
                with patch('subprocess.Popen',side_effect=AssertionError('collection read spawns no Git')):
                    result=reader.query()
                    self.assertEqual(result['status'],'ready',result)
                    self.assertEqual({x['package_id'] for x in result['snapshot']['packages']},{'package-a','package-b'})
                    self.assertTrue(reader.check_current(snapshot_token=result['snapshot_token'])['fresh'])
                    sub.disable_subscription(p.root,expected_revision=1,slot_id='second')
                    result=reader.query()
                    self.assertEqual(result['status'],'partial',result)
                    self.assertEqual(result['sources'][0]['status'],'ready')
                    self.assertEqual(result['sources'][1]['status'],'disabled')
                    self.assertEqual(default_path.read_bytes(),preserved_bytes)
            finally:
                p.close()
                print(f'isolated two-source preservation: {count} subprocesses, {time.monotonic()-started:.3f}s',flush=True)

    def test_signed_technical_close_named_slot_collection_and_revocation(self):
        count = 0
        started = time.monotonic()
        original = subprocess.Popen
        def bounded(*args, **kwargs):
            nonlocal count
            count += 1
            if count > 650 or time.monotonic() - started > 180:
                raise AssertionError('isolated native test process/time bound')
            return original(*args, **kwargs)
        with patch('subprocess.Popen', side_effect=bounded), patch('socket.socket', side_effect=AssertionError('no network')):
            p = LocalProject(admit=False)
            try:
                binding = {k:p.grant[k] for k in ('plan_id','package_id','registry_revision','plan_path','anchor','scope_ref','scope_revision')}
                binding.update(authority_sha=p.version, purpose='Build the bounded feature', evidence_refs=[p.plan_path])
                binding_ref = op.binding_reference('task-one', binding)
                evidence_path = 'docs/technical-input.json'
                p.grant['input_source_refs'].append(evidence_path)
                policy = dict(policy_id='technical-policy', revision=1,
                    **{k:p.grant[k] for k in ('plan_id','package_id','plan_sha','plan_path','anchor')},
                    requirements_sha256=oc.digest(dict(required_scopes=['scope-a'],requires_review=False,input_refs=p.grant['input_source_refs'])),
                    scopes=[dict(scope_ref='scope-a', responsibility='technical', technical=dict(
                        assessor_refs=['agent-one'], condition_ids=['quality'], evidence_modes=['author-verified-input']))])
                policy['sha256'] = oc.digest(policy)
                p.grant['acceptance_policy'] = policy
                p.grant['permitted_operation_kinds'] += ['technical-acceptance','acceptance-policy']
                p.policy['schema_version'] = 2
                assertion = dict(delivery_ref='delivery:one', version=p.version, scope_ref='scope-a',condition_id='quality',
                    decision='passed', evidence_mode='author-verified-input', supersedes=[])
                frozen = dict(assessment_id='assessment-one', assessor_ref='agent-one', binding_ref=binding_ref,
                              acceptance_policy_sha256=policy['sha256'], assertion=assertion)
                p.write(evidence_path, json.dumps(frozen))
                p.write(p.policy_path, '<!-- orrery:operation-authorizations:v2 -->\n```json\n'+json.dumps(p.policy)+'\n```\n')
                p.commit('Independent explicit technical responsibility and frozen evidence')
                p.git('update-ref',p.author_ref,p.git('rev-parse','HEAD').strip())
                p.admit()
                prepared = p.prepare()
                context = prepared['context']
                self.assertEqual(oc.require_context(context)['host'].catalog['catalog_version'],2)
                revision = 0
                def call(kind,payload,key=None):
                    nonlocal revision
                    result = op.record_operation(context,workstream_id='task-one',kind=kind,payload=payload,
                        binding_ref=None if kind=='bind' else binding_ref,expected_revision=revision,
                        idempotency_key=key or 'native-'+str(revision+1))
                    revision=result['event']['revision']
                    return result
                call('bind',binding)
                record_source(context,source_type='validation',source_ref='validation:one',
                              payload={**p.validation,'evidence_ref':'docs/validation-input.json'})
                call('delivery',dict(delivery_ref='delivery:one',head_oid=p.version,artifact_sha256=None,coverage=p.coverage,
                    remaining_scope=[],validation_refs=['validation:one'],review_refs=[],completeness='complete'))
                self.assertFalse(op.query_operations(context)['packages'][0]['close_eligibility']['eligible'])
                payload = {k:v for k,v in frozen.items() if k!='assertion'}
                payload['assertions']=[{**assertion,'evidence_refs':[dict(ref=evidence_path,sha256=oc.digest(frozen))]}]
                invalid=copy.deepcopy(payload); invalid['assertions'][0]['decision']='failed'
                with self.assertRaises(oc.OperationError):
                    record_source(context,source_type='technical-acceptance',source_ref='assessment:bad',payload=invalid)
                receipt=record_source(context,source_type='technical-acceptance',source_ref='assessment:one',payload=payload)
                call('technical-acceptance',dict(assessment_id='assessment-one',source_ref='assessment:one',
                    source_sha256=receipt['source_sha256'],policy_sha256=policy['sha256'],coverage=p.coverage))
                row=op.query_operations(context)['packages'][0]
                self.assertTrue(row['close_eligibility']['eligible'])
                self.assertEqual(row['acceptance'][0]['decision'],'unverified')
                close = dict(reason='completed',coverage=p.coverage,evidence_refs=['assessment:one'],
                    acceptance_policy_sha256=policy['sha256'],acceptance_evidence_digest=row['close_eligibility']['evidence_digest'])
                call('close',close)
                self.assertEqual(op.query_operations(context)['packages'][0]['closure_current']['status'],'valid')
                read=p.prepare(mode='read',history_ref=prepared['descriptor']['context_id'])
                enabled=sub.enable_subscription(p.root,context_ref=read['descriptor']['context_id'],actor_ref='agent-one',
                    host_ref='host-one',selection=[binding_ref],include_future=True,slot_id='technical')
                self.assertEqual(enabled['status'],'enabled')
                host=oc.require_context(read['context'])['host']
                value=sub._read(host,'technical')
                member=dict(slot_id='technical',subscription_revision=value['revision'],subscription_sha256=oc.digest(value),binding_refs=[binding_ref])
                configured=collections.configure_read_collection(p.root,'active',[member],0,None,'configure-one')
                self.assertEqual(configured['status'],'configured')
                replay=collections.configure_read_collection(p.root,'active',[member],0,None,'configure-one')
                self.assertFalse(replay['writes_performed'])
                with self.assertRaises(oc.NeedsRevalidation):
                    collections.configure_read_collection(p.root,'active',[member],0,None,'stale')
                reader=collections.ReadSourceCollectionReader(p.root)
                with patch('subprocess.Popen',side_effect=AssertionError('read launches no processes')):
                    result=reader.query()
                    self.assertEqual(result['status'],'ready',result)
                    self.assertTrue(reader.check_current()['fresh'])
                    self.assertEqual(result['snapshot']['packages'][0]['closure_current']['status'],'valid')
                    with self.assertRaises(oc.OperationError): oc.require_context(reader)
                    p.write(evidence_path, json.dumps({**frozen,'assessor_ref':'other'}))
                    invalidated=reader.query()['snapshot']['packages'][0]
                    self.assertTrue(invalidated['closed'])  # Historical close is not erased/reopened.
                    self.assertEqual(invalidated['closure_current']['status'],'invalidated')
                    sub.disable_subscription(p.root,expected_revision=1,slot_id='technical')
                    self.assertFalse(reader.check_current()['fresh'])
                    self.assertEqual(reader.query()['sources'][0]['status'],'disabled')
            finally:
                p.close()
                print(f'isolated native chain: {count} subprocesses, {time.monotonic()-started:.3f}s',flush=True)


if __name__=='__main__': unittest.main()
