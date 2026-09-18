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
    def test_existing_delivery_records_survive_unrelated_commits_and_restart(self):
        self._historical_scope_migration('solo', recording_decoupling=True)

    def test_historical_scope_migration_central_proof_and_preservation(self):
        self._historical_scope_migration('central')

    def test_historical_scope_migration_solo_self_review(self):
        self._historical_scope_migration('solo')

    def _historical_scope_migration(self, mode, *, recording_decoupling=False):
        """Real old bind/delivery, advanced Scope, author decision and Core proof."""
        import datetime as dt
        from pathlib import Path
        from tests.test_operation_consumer_sources import DomainProject, annotation
        from project_orrery_core import collaboration as c, local_operation_adapter as local
        from project_orrery_core import operation_consumer_sources as consumer
        original = subprocess.Popen
        count, started = 0, time.monotonic()
        def bounded(*args, **kwargs):
            nonlocal count
            count += 1
            if count > 1000 or time.monotonic() - started > 240:
                raise AssertionError('historical isolated chain bounded at 1000 processes/240s')
            return original(*args, **kwargs)
        with patch('subprocess.Popen', side_effect=bounded), patch('socket.socket', side_effect=AssertionError('no network')):
            p = DomainProject()
            try:
                p.data['inputs']['groups'][0]['inputs'][0]['evidence_refs'] = ['docs/upstream.md']
                p.write('docs/upstream.md', '# Existing upstream\n')
                p.write_sources(); p.commit('Original explicit package inputs')
                old_sha = p.git('rev-parse', 'HEAD').strip()
                p.git('update-ref', p.source_ref, old_sha)
                p.grant['plan_sha'] = p.review['plan_sha'] = old_sha
                p.review['mode'] = 'required'
                p.grant['platform_session_ref'] = 'recorder-session'
                p.author_documents(); p.author_update(); p.admit()
                p.admit(platform_session=dict(adapter='project-orrery-codex',session_id='recorder-session'))
                issued = p.prepare(); p.context = issued['context']
                host = oc.require_context(p.context)['host']
                p.binding = copy.deepcopy(host.catalog['packages'][0]['binding'])
                p.call('bind', p.binding)
                # Distinct signed bind/delivery origins: revoking either must
                # invalidate the later migration, not just the newest context.
                delivered = p.prepare(); p.context = delivered['context']
                record_source(p.context, source_type='validation', source_ref='validation:old', payload={**p.validation, 'evidence_ref':'docs/validation-input.json'})
                p.call('delivery', dict(delivery_ref='delivery:one', head_oid=p.version, artifact_sha256=None, coverage=p.coverage,
                    remaining_scope=[], validation_refs=['validation:old'], review_refs=[], completeness='complete'))
                read = p.prepare(mode='read', history_ref=issued['descriptor']['context_id'])
                sub.enable_subscription(p.root, context_ref=read['descriptor']['context_id'], actor_ref='agent-one', host_ref='host-one', selection=[p.binding_ref], include_future=True)
                subscription_path = sub._paths(p.root)[2]
                original_bytes = subscription_path.read_bytes()
                event_bytes = {x.name:x.read_bytes() for x in (host.store/'events').glob('*.json')}
                old_requirements = copy.deepcopy(host.catalog['packages'][0])
                cursor = op.query_operations(p.context)['cursor']
                inspection = local.inspect_historical_acceptance_target(p.root,binding_ref=p.binding_ref,delivery_refs=['delivery:one'],expected_cursor=cursor)
                target = inspection['historical_binding_target']
                self.assertFalse(inspection['writes_performed'])
                with self.assertRaises(oc.OperationError):
                    local.inspect_historical_acceptance_target(p.root,binding_ref=p.binding_ref,delivery_refs=['delivery:one'],expected_cursor=dict(revision=0,event_sha256=None))
                p.data['registry']['revision'] = p.data['inputs']['registry_revision'] = 2
                p.write(p.data['domain']['registry_path'], annotation('<!-- orrery:plan-packages:v1 -->',p.data['registry']))
                p.write(p.data['domain']['input_groups_path'], annotation(consumer.INPUTS_MARKER,p.data['inputs']))
                p.write('docs/upstream.md', '# Navigation only\n\n# Existing upstream\n')
                p.commit('Current registry and explicit upstream navigation change')
                current_sha = p.git('rev-parse','HEAD').strip()
                p.git('update-ref',p.source_ref,current_sha)
                blob = lambda sha,path:p.git('rev-parse',sha+':'+path).strip()
                groups=p.data['inputs']['groups']
                input_requirements=[{**g,'inputs':[{k:v for k,v in x.items() if k!='observation'} for x in g['inputs']]} for g in groups]
                evidence=[dict(path='docs/upstream.md',bound_blob=blob(old_sha,'docs/upstream.md'),current_blob=blob(current_sha,'docs/upstream.md'))]
                applicability=dict(plan_id='plan-one',package_id='package-a',workstream_id='task-one',
                    registry_path=p.data['domain']['registry_path'],registry_revision=2,registry_sha256=oc.digest(p.data['registry']),
                    package_sha256=oc.digest(p.data['registry']['packages'][0]), input_requirements_sha256=oc.digest(input_requirements),
                    producer_mappings_sha256=oc.digest([p.data['registry']['packages'][1]]),
                    plan=dict(path=p.plan_path,anchor=p.binding['anchor'],bound_blob=blob(old_sha,p.plan_path),current_blob=blob(current_sha,p.plan_path)),
                    input_evidence=evidence,reviewed_changes=evidence)
                assessor='central-agent' if mode=='central' else 'agent-one'
                decision_session='central-session' if mode=='central' else 'recorder-session'
                authority=dict(authority_id='central-approval',mode=mode,assessor_ref=assessor,decision_host_ref='host-one',
                    decision_session_ref=decision_session,approval_ref='docs/decision.md',approval_sha=p.version)
                policy=dict(policy_id='migrated',revision=1,**{k:p.grant[k] for k in ('plan_id','package_id','plan_sha','plan_path','anchor')},
                    requirements_sha256=target['requirements_sha256'],technical_authority=authority,
                    scopes=[dict(scope_ref='scope-a',responsibility='technical',technical=dict(assessor_refs=[assessor],condition_ids=['quality'],evidence_modes=['author-verified-input']))],
                    task_review_migration=dict(migration_id='old-task-only',historical_target_sha256=oc.digest(target),
                        original_requirements_sha256=target['requirements_sha256'],original_requires_review=True,replaces='generic-native-review-required',
                        replacement='authorized-technical-acceptance',applies_to='completed-task-close',coverage=p.coverage,
                        approval_ref='docs/decision.md',approval_sha=p.version,scope_applicability_target=applicability))
                policy['sha256']=oc.digest(policy)
                facts=dict(version=p.version,scope='scope-a',finding='Exact isolated validation and navigation-only input review')
                p.write('docs/technical-facts.json',json.dumps(facts))
                refs=[dict(ref='docs/technical-facts.json',sha256=oc.digest(facts))]
                payload=dict(assessment_id='central-old',assessor_ref=assessor,binding_ref=p.binding_ref,acceptance_policy_sha256=policy['sha256'],
                    decision_provenance=dict(authority_id=authority['authority_id'],mode=mode,decision_host_ref='host-one',decision_session_ref=decision_session,decided_at=dt.datetime.now(dt.timezone.utc).isoformat()),
                    assertions=[dict(delivery_ref='delivery:one',version=p.version,scope_ref='scope-a',condition_id='quality',decision='passed',evidence_mode='author-verified-input',evidence_refs=refs,supersedes=[])],
                    scope_applicability=dict(target_sha256=oc.digest(applicability),decision='applicable',reason='Exact navigation-only change reviewed against original scope.',evidence_refs=refs,supersedes=[]))
                p.write('docs/technical-decision.json',json.dumps(payload))
                decision_ref=dict(ref='docs/technical-decision.json',sha256=oc.digest(payload))
                payload['decision_provenance']['decision_source']=decision_ref
                p.grant.update(scope_revision=2,historical_binding_target=target,technical_input_sources=[decision_ref,*refs],acceptance_policy=policy,
                    permitted_operation_kinds=['acceptance-policy','technical-acceptance','close'])
                p.policy['schema_version']=2
                p.write(p.policy_path,annotation('<!-- orrery:operation-authorizations:v2 -->',p.policy))
                p.commit('Independent author freezes old target and current central decision')
                author_commit=p.git('commit-tree',p.git('rev-parse','HEAD^{tree}').strip(),
                    '-p',p.git('rev-parse',p.author_ref).strip(),'-p',p.git('rev-parse','HEAD').strip(),
                    '-m','Independent monotonic migration approval').strip()
                p.git('update-ref',p.author_ref,author_commit)
                p.admit(scope_revision=2)
                with self.assertRaises(oc.OperationError): op.query_operations(issued['context'])
                if recording_decoupling:
                    # A real new commit makes the source session stale. Neither
                    # that nor an unrelated linked tree is recording authority.
                    p.write('docs/unrelated-handoff.md', '# Unrelated central work\n')
                    p.commit('Unrelated work after delivery and approval')
                    peer = p.fixture.root / 'unrelated-peer'
                    p.git('worktree','add','-b','codex/unrelated-peer',str(peer),'HEAD')
                    (peer/'unrelated-draft.md').write_text('uncommitted unrelated draft',encoding='utf-8')
                    with patch.object(c,'inspect_worktree_overlap',side_effect=AssertionError('record prepare scanned peers')):
                        prepared=p.prepare()
                    self.assertEqual(prepared['currentness_scope'],'existing-delivery-recording-v1')
                    self.assertEqual(prepared['source_write_authority'],'not-granted')
                    p.write('docs/unrelated-handoff.md', '# More unrelated central work\n')
                    p.commit('Ordinary commit must not expire the recording context')
                    with patch('subprocess.Popen',side_effect=AssertionError('ordinary resume must be Git0')):
                        p.context=local.resume_local_context(p.root,prepared['descriptor']['context_id'])
                        op.query_operations(p.context)
                    print('decoupling: repeated product approvals=0; unrelated changes accepted',flush=True)
                else:
                    prepared=p.prepare(); p.context=prepared['context']
                self.assertEqual(oc.require_context(p.context)['record']['scope_revision'],2)
                self.assertEqual(oc.require_context(p.context)['host'].catalog['packages'][0]['binding'],p.binding)
                from contextlib import contextmanager
                @contextmanager
                def changed(path, value):
                    previous = path.read_bytes() if path.exists() else None
                    try:
                        path.write_bytes(value)
                        yield
                    finally:
                        if previous is None:
                            path.unlink()
                        else:
                            path.write_bytes(previous)
                faults = []
                for name, old in [('bind', issued), ('delivery', delivered)]:
                    descriptor = old['descriptor']
                    faults.append((name + '-revoked', host.issuer.directory / ('revoked-' + oc.digest(descriptor['context_id'])), b''))
                    snapshot_path = host.common / descriptor['source_fingerprints'][0]['ref'][4:]
                    faults.append((name + '-snapshot-drift', snapshot_path, b'{}'))
                    faults.append((name + '-signed-context-drift', host.archive._path(descriptor['context_id']), b'{}'))
                    faults.append((name + '-catalog-drift', host.archive._path(descriptor['context_id']).with_suffix('.catalog.json'), b'{}'))
                faults.append(('original-input-drift', p.root / old_requirements['input_refs'][0], b'{}'))
                for name, revision, event_hash in [('bind', target['bind_revision'], target['bind_event_sha256']),
                                                  ('delivery', target['deliveries'][0]['revision'], target['deliveries'][0]['event_sha256'])]:
                    faults.append((name + '-event-drift', host.store / 'events' / f'{revision:010d}.json', b'{}'))
                    faults.append((name + '-receipt-drift', host.store / 'receipts' / (event_hash + '.json'), b'{}'))
                if mode == 'central':
                    for name, path, value in faults:
                        with self.subTest(stage='prepared-write', fault=name), changed(path, value), patch('subprocess.Popen',side_effect=AssertionError('historical validation must be Git0')):
                            with self.assertRaises(oc.OperationError):
                                oc.require_context(p.context)
                            with self.assertRaises(oc.OperationError):
                                op._authorize_write(p.context, {'kind':'acceptance-policy'}, {})
                            with self.assertRaises(oc.OperationError):
                                record_source(p.context,source_type='technical-acceptance',source_ref='rejected:'+name,payload=payload)
                    # Restoring fixture bytes restores evidence, not old scope
                    # authority. The old write context still cannot be used.
                    oc.require_context(p.context)
                    with self.assertRaises(oc.OperationError): oc.require_context(issued['context'])
                p.call('acceptance-policy',dict(previous_policy_sha256=None,policy_sha256=policy['sha256'],requirements_sha256=target['requirements_sha256'],reason_ref=p.policy_path))
                bad=copy.deepcopy(payload); bad['decision_provenance']['decision_session_ref']='worker-self'
                with self.assertRaises(oc.OperationError): record_source(p.context,source_type='technical-acceptance',source_ref='bad',payload=bad)
                receipt=record_source(p.context,source_type='technical-acceptance',source_ref='central:old',payload=payload)
                p.call('technical-acceptance',dict(assessment_id=payload['assessment_id'],source_ref='central:old',source_sha256=receipt['source_sha256'],policy_sha256=policy['sha256'],coverage=p.coverage))
                row=op.query_operations(p.context)['packages'][0]
                self.assertTrue(row['close_eligibility']['eligible'],row)
                self.assertEqual(row['acceptance_state'][0]['technical']['technical_authority']['mode'],mode)
                self.assertEqual(row['acceptance_state'][0]['technical']['decisions'][0]['recorder'],
                    dict(actor_ref='agent-one',host_ref='host-one',session_ref='recorder-session'))
                self.assertEqual(row['task_review_requirement']['status'],'explicitly-replaced')
                p.call('close',dict(reason='completed',coverage=p.coverage,evidence_refs=['central:old'],acceptance_policy_sha256=policy['sha256'],acceptance_evidence_digest=row['close_eligibility']['evidence_digest']))
                if recording_decoupling:
                    import os, sys
                    core = str(Path(local.__file__).resolve().parents[1])
                    script = ('import json,sys; from project_orrery_core.local_operation_adapter import resume_local_context; '
                              'from project_orrery_core.task_operations import query_operations; '
                              'v=query_operations(resume_local_context(sys.argv[1],sys.argv[2])); '
                              'print(json.dumps({"closed":v["packages"][0]["closed"],'
                              '"closure":v["packages"][0]["closure_current"]["status"]}))')
                    process = subprocess.run([sys.executable,'-B','-c',script,str(p.root),prepared['descriptor']['context_id']],
                        capture_output=True,text=True,check=True,timeout=30,env={**os.environ,'PYTHONPATH':core})
                    self.assertEqual(json.loads(process.stdout),{'closed':True,'closure':'valid'})
                reader=sub.SubscriptionReader(p.root)
                view=reader.query()
                self.assertEqual(view['status'],'ready',view)
                self.assertEqual(view['snapshot']['packages'][0]['closure_current']['status'],'valid')
                p.read=reader._context
                paths=[p.data['domain']['registry_path'],p.data['domain']['input_groups_path']]
                with patch.object(consumer,'planning_input_paths',return_value=paths):
                    proof=consumer.prepare_binding_plans(p.root,read_context=p.read)
                    with patch('subprocess.Popen',side_effect=AssertionError('query must be Git0')):
                        result=consumer.query_binding_plans(proof,p.read)['bindings'][p.binding_ref]
                self.assertEqual(result['delivery_equivalence']['status'],'unknown')
                self.assertEqual(result['migration_applicability']['status'],'matched',result)
                self.assertFalse(result['migration_applicability']['acceptance_carried'])
                with patch.object(consumer,'planning_input_paths',return_value=paths):
                    domain=consumer.prepare_consumer_domain(p.root,p.domain_path,read_context=p.read)
                    with patch('subprocess.Popen',side_effect=AssertionError('consumer query must be Git0')):
                        consumer_result=consumer.query_consumer_domain(domain,p.read)
                # An applicable old target does not excuse the independently
                # incomplete current consumer domain or invent other bindings.
                self.assertEqual(consumer_result['completeness'],'unknown')
                self.assertNotEqual(consumer_result['binding_plan_versions'][p.binding_ref]['migration_applicability']['status'],'matched')
                self.assertEqual(subscription_path.read_bytes(),original_bytes)
                for name,raw in event_bytes.items(): self.assertEqual((host.store/'events'/name).read_bytes(),raw)
                _,archive=host.archive.load(issued['descriptor']['context_id'])
                self.assertEqual(archive['packages'][0],old_requirements)
                if mode == 'central':
                    bound = op._states(p.read, op._load(p.read))[p.binding_ref]
                    prepared_snapshot = oc.require_context(p.context)['snapshot']
                    for name, path, value in faults:
                        observed = None
                        with self.subTest(stage='closed-read', fault=name), changed(path, value), patch('subprocess.Popen',side_effect=AssertionError('historical projection must be Git0')):
                            with self.assertRaises(oc.OperationError):
                                local._validate_historical_currentness(host, prepared_snapshot)
                            if name.endswith('catalog-drift'):
                                # high-water rejects malformed signed catalogs
                                # before an opaque read context can be admitted.
                                with self.assertRaises(oc.OperationError):
                                    op._invalid_technical_sources(p.read, bound)
                            else:
                                invalid_sources = op._invalid_technical_sources(p.read, bound)
                                self.assertIn('central:old', invalid_sources)
                                self.assertFalse(ar.close_eligibility(bound, invalid_sources=invalid_sources)['eligible'])
                                self.assertNotEqual(ar.applicability_decision(bound, invalid_sources=invalid_sources)['status'], 'matched')
                            self.assertFalse(reader.check_current())
                            if name.endswith(('revoked', 'snapshot-drift', 'catalog-drift')):
                                observed = reader.query()
                                if name.endswith('catalog-drift'):
                                    self.assertEqual(observed['status'], 'unavailable')
                                    self.assertFalse(observed['fresh'])
                                elif observed['status'] == 'ready':
                                    self.assertEqual(observed['snapshot']['packages'][0]['closure_current']['status'],'invalidated')
                        # Replay representative faults; all thirteen check the
                        # request-side stamp without redundant full replays.
                        if observed is not None:
                            if observed['status'] != 'ready':
                                reader = sub.SubscriptionReader(p.root)  # no wait/retry loop
                            self.assertEqual(reader.query()['snapshot']['packages'][0]['closure_current']['status'],'valid')
                            p.read = reader._context
                        else:
                            self.assertTrue(reader.check_current())
                p.write('docs/technical-facts.json',json.dumps({'tampered':True}))
                invalid=reader.query()['snapshot']['packages'][0]
                self.assertTrue(invalid['closed'])
                self.assertEqual(invalid['closure_current']['status'],'invalidated')
            finally:
                p.close()
                print(f'historical native migration: {count} processes, {time.monotonic()-started:.3f}s',flush=True)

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
