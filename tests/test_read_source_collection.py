"""Bounded scheduler/currentness rules with a controlled clock, no subprocesses."""
import copy
from pathlib import Path
from types import SimpleNamespace
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'packages/project-orrery-core/src'))
from project_orrery_core import read_source_collection as sources, read_subscription as sub
from project_orrery_core.operation_context import digest, OperationError, NeedsRevalidation


class CollectionRulesTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('no processes')))
        self.enterContext(patch('socket.socket', side_effect=AssertionError('no network')))
        self.clock = 0.0
        self.enterContext(patch.object(sources.time, 'monotonic', side_effect=lambda:self.clock))
        self.cost = 9.0
        self.check_cost = .161
        self.bad = set()
        self.cursors = {}
        self.read_count = {}
        self.config = dict(collection_id='active', revision=1, enabled=True, project_ref='project', members=[
            dict(slot_id=name, subscription_revision=1, subscription_sha256=digest(name), binding_refs=['binding:'+name])
            for name in ('one', 'two', 'three')])
        self.host = SimpleNamespace()
        self.enterContext(patch.object(sources.ReadSourceCollectionReader, '_load', side_effect=lambda:(self.host,copy.deepcopy(self.config))))
        self.enterContext(patch.object(sources, '_read', side_effect=lambda h,c:copy.deepcopy(self.config)))
        self.enterContext(patch.object(sources, '_ledger_stamp', return_value='same-ledger-stamp'))
        def member(host, row):
            if row['slot_id'] in self.bad: raise NeedsRevalidation('source-revoked')
            return ({'identity':{'common':[1,2],'store':[1,3]}}, {'project_ref':'project'}, {}, {})
        self.enterContext(patch.object(sources, '_member', side_effect=member))
        owner = self
        class Reader:
            def __init__(self, root, slot): self.slot=slot
            def _read_context(self): return self.slot
            def query(self):
                owner.clock += owner.cost
                owner.read_count[self.slot] = owner.read_count.get(self.slot,0)+1
                cursor = owner.cursors.get(self.slot, {'revision':7,'event_sha256':'a'*64})
                return dict(status='ready',fresh=True,snapshot=dict(events=[],packages=[{'binding_ref':'binding:'+self.slot}],
                    history=[],relations=[],cursor=cursor,pending_operations=[],intent_revision=7))
            def check_current(self):
                owner.clock += owner.check_cost
                return self.slot not in owner.bad
        self.enterContext(patch.object(sub, 'SubscriptionReader', Reader))
        self.reader = sources.ReadSourceCollectionReader(Path('project'))

    def test_slow_nine_second_sources_and_161ms_currentness_reach_ready(self):
        bundle = self.reader.refresh(prepare_plans=False)
        self.assertGreater(self.clock,27)
        self.assertEqual(bundle['snapshot']['status'],'ready')
        self.assertTrue(bundle['currentness']['fresh'])
        self.assertEqual(bundle['snapshot']['consistency']['status'],'common-prefix')
        self.assertEqual(bundle['snapshot']['snapshot_token'],bundle['currentness']['snapshot_token'])

    def test_budget_exhaustion_retains_members_and_fairly_resumes(self):
        first=self.reader.refresh(budget_ms=10000,prepare_plans=False)
        self.assertEqual(len(first['snapshot']['sources']),3)
        self.assertTrue(first['budget_exhausted'])
        for _ in range(4):
            result=self.reader.refresh(budget_ms=10000,prepare_plans=False)
            if result['currentness']['fresh']: break
        self.assertTrue(result['currentness']['fresh'])
        self.assertEqual(self.read_count,{'one':1,'two':1,'three':1})

    def test_revocation_downgrades_one_source_not_missing_member(self):
        self.reader.refresh(prepare_plans=False); self.bad.add('two')
        self.assertFalse(self.reader.check_current()['fresh'])
        result=self.reader.query()
        self.assertEqual(result['status'],'partial')
        self.assertEqual(len(result['sources']),3)
        self.assertEqual(result['sources'][1]['status'],'revoked')
        self.assertIsNone(result['snapshot'])
        self.assertEqual(result['consumer_completeness'],'unknown')

    def test_different_cursors_are_not_a_global_snapshot(self):
        self.cursors['two']={'revision':6,'event_sha256':'b'*64}
        result=self.reader.query()
        self.assertEqual(result['status'],'ready')
        self.assertEqual(result['consistency']['status'],'independent')
        self.assertIsNone(result['consistency']['common_cursor'])
        self.assertIsNone(result['snapshot'])

    def test_last_currentness_failure_cannot_publish_common_prefix(self):
        original = self.reader._check_candidate
        def changed(candidate, deadline):
            self.bad.add('two')
            return original(candidate, deadline)
        with patch.object(self.reader, '_check_candidate', side_effect=changed):
            bundle = self.reader.refresh(prepare_plans=False)
        self.assertEqual(bundle['snapshot']['status'], 'partial')
        self.assertFalse(bundle['snapshot']['fresh'])
        self.assertIsNone(bundle['snapshot']['snapshot'])
        self.assertEqual(len(bundle['snapshot']['sources']), 3)
        self.assertEqual(bundle['snapshot']['snapshot_token'], bundle['plan_proofs']['snapshot_token'])

    def test_output_failure_invalidates_old_publication_and_keeps_sources(self):
        self.reader.query()
        with patch.object(sources, 'MAX_OUTPUT_BYTES', 1):
            bundle = self.reader.refresh(prepare_plans=False)
        self.assertEqual(bundle['snapshot']['status'], 'unavailable')
        self.assertEqual(len(bundle['snapshot']['sources']), 3)
        self.assertFalse(self.reader.check_current()['fresh'])

    def test_partial_publication_cannot_become_ready_without_refresh(self):
        self.bad.add('two')
        self.reader.query()
        self.bad.clear()
        self.assertFalse(self.reader.check_current()['fresh'])

    def test_prepared_proofs_do_not_accumulate_old_cursors(self):
        self.reader._prepared['obsolete'] = object()
        self.reader.refresh(prepare_plans=False)
        self.assertEqual(self.reader._prepared, {})

    def test_proof_preparation_fairness_and_public_shape(self):
        from project_orrery_core import operation_consumer_sources as consumers
        prepared = []
        def prepare(root, *, read_context):
            self.clock += 12
            prepared.append(read_context)
            return read_context
        def query(value, context):
            return dict(status='ready',bindings={'binding:'+context:{'status':'matched'},'outside':{'status':'matched'}})
        with patch.object(consumers,'prepare_binding_plans',side_effect=prepare), patch.object(
                consumers,'query_binding_plans',side_effect=query), patch.object(consumers,'check_binding_plans_current',return_value=True):
            for _ in range(4):
                bundle=self.reader.refresh()
                if bundle['plan_proofs']['status']=='ready' and bundle['currentness']['fresh']: break
            self.assertEqual(bundle['plan_proofs']['status'],'ready')
            self.assertEqual(set(prepared),{'one','two','three'})
            for row in bundle['plan_proofs']['sources']:
                self.assertIn('subscription_revision',row)
                self.assertIn('subscription_sha256',row)
                self.assertEqual(set(row['bindings']),{'binding:'+row['slot_id']})

    def test_http_does_not_wait_for_refresh_lock_or_requery(self):
        self.reader.query(); before=copy.deepcopy(self.read_count)
        with self.reader._refresh_lock:
            self.assertTrue(self.reader.check_current()['fresh'])
        self.assertEqual(self.read_count,before)

    def _proof_seams(self):
        from project_orrery_core import operation_consumer_sources as consumers
        prepare=self.enterContext(patch.object(consumers,'prepare_binding_plans',side_effect=lambda root,read_context:read_context))
        self.enterContext(patch.object(consumers,'query_binding_plans',side_effect=lambda value,context:dict(
            status='ready',bindings={'binding:'+context:{'status':'matched'}},authority_sha='a'*40,
            source_fingerprint=digest(context),prepared_operation_cursor={'revision':7,'event_sha256':'a'*64},
            evidence_kind='bound-plan-content-consistency',cursor={'revision':7,'event_sha256':'a'*64})))
        check=self.enterContext(patch.object(consumers,'check_binding_plans_current',return_value=True))
        return prepare,check

    def test_partial_source_still_checks_each_healthy_plan_and_preserves_provenance(self):
        _,check=self._proof_seams()
        bundle=self.reader.refresh()
        check.reset_mock()
        self.bad.add('two')
        check.side_effect=lambda prepared:prepared!='one'
        current=self.reader.check_current()
        self.assertEqual([c.args[0] for c in check.call_args_list],['one','three'])
        self.assertEqual([r['current'] for r in current['sources']],[False,False,True])
        proofs=self.reader.query_plan_proofs(snapshot_token=bundle['snapshot']['snapshot_token'])
        self.assertEqual(proofs['status'],'partial')
        self.assertEqual([r['status'] for r in proofs['sources']],['unavailable','unavailable','ready'])
        healthy=proofs['sources'][2]
        self.assertEqual(healthy['authority_sha'],'a'*40)
        self.assertEqual(healthy['source_fingerprint'],digest('three'))
        self.assertEqual(healthy['prepared_operation_cursor']['revision'],7)
        self.assertEqual(healthy['evidence_kind'],'bound-plan-content-consistency')
        self.assertEqual(healthy['proof']['source_fingerprint'],healthy['source_fingerprint'])
        self.assertIsNone(proofs['sources'][0]['proof'])

    def test_revoked_member_keeps_both_other_public_proofs(self):
        self._proof_seams(); self.reader.refresh(); self.bad.add('two')
        proofs=self.reader.query_plan_proofs()
        self.assertEqual(proofs['status'],'partial')
        self.assertEqual([r['slot_id'] for r in proofs['sources']],['one','two','three'])
        self.assertEqual([r['status'] for r in proofs['sources']],['ready','unavailable','ready'])

    def test_plan_check_exception_does_not_leave_current_true(self):
        _,check=self._proof_seams(); self.reader.refresh()
        check.side_effect=lambda prepared: (_ for _ in ()).throw(NeedsRevalidation('changed')) if prepared=='one' else True
        self.assertEqual([r['current'] for r in self.reader.check_current()['sources']],[False,True,True])

    def test_final_ledger_race_revokes_all_rows_even_with_failed_member(self):
        self._proof_seams(); self.reader.refresh(); self.bad.add('two')
        with patch.object(sources,'_ledger_stamp',side_effect=['same-ledger-stamp','changed']) as stamp:
            result=self.reader.check_current()
        self.assertEqual(stamp.call_count,2)
        self.assertFalse(result['collection_current'])
        self.assertTrue(all(not r['current'] for r in result['sources']))

    def test_final_configuration_race_clears_every_public_proof(self):
        self._proof_seams(); self.reader.refresh()
        changed={**self.config,'revision':2}
        with patch.object(sources,'_read',return_value=changed):
            result=self.reader.query_plan_proofs()
        self.assertEqual(result['status'],'unavailable')
        self.assertEqual(len(result['sources']),3)
        self.assertTrue(all(not r['bindings'] and r['proof'] is None for r in result['sources']))

    def test_final_read_exception_revokes_previously_checked_rows(self):
        self._proof_seams(); self.reader.refresh()
        with patch.object(sources,'_read',side_effect=NeedsRevalidation('config changed')):
            result=self.reader.check_current()
        self.assertTrue(all(not r['current'] for r in result['sources']))

    def test_publication_race_revokes_all_rows_and_proofs(self):
        _,check=self._proof_seams(); self.reader.refresh()
        def republish(prepared):
            self.reader._published=tuple(list(self.reader._published))
            return True
        check.side_effect=republish
        result=self.reader.check_current()
        self.assertEqual(result['status'],'stale')
        self.assertTrue(all(not r['current'] for r in result['sources']))
        proof=self.reader.query_plan_proofs()
        self.assertEqual(len(proof['sources']),3)
        self.assertTrue(all(not r['bindings'] for r in proof['sources']))

    def test_slow_failed_proof_yields_to_other_sources_across_refreshes(self):
        prepare,_=self._proof_seams()
        calls=[]
        def slow_failure(root,read_context):
            calls.append(read_context)
            if read_context=='one':
                self.clock+=60
                raise NeedsRevalidation('budget consuming source failure')
            return read_context
        prepare.side_effect=slow_failure
        first=self.reader.refresh()
        self.assertTrue(first['budget_exhausted'])
        self.assertEqual(calls,['one'])
        second=self.reader.refresh()
        self.assertEqual(calls,['one','two','three'])
        self.assertEqual(second['snapshot']['status'],'partial')
        proof=self.reader.query_plan_proofs()
        self.assertEqual([r['status'] for r in proof['sources']],['unavailable','ready','ready'])
        self.reader.refresh()
        self.assertEqual(calls,['one','two','three'])
        self.assertEqual(len(self.reader._proof_retry_at),1)
        self.clock += 60
        self.reader.refresh()
        self.assertEqual(calls,['one','two','three','one'])

    def test_near_deadline_failure_does_not_starve_final_currentness(self):
        self.cost = 0
        self.check_cost = .161
        prepare,_=self._proof_seams()
        calls=[]
        def near_deadline_failure(root,read_context):
            calls.append(read_context)
            if read_context=='one':
                self.clock+=59.4
                raise NeedsRevalidation('failed before deadline')
            return read_context
        prepare.side_effect=near_deadline_failure
        for _ in range(5):
            bundle=self.reader.refresh()
            self.assertFalse(bundle['budget_exhausted'])
            self.assertEqual(bundle['snapshot']['status'],'partial')
            proof=self.reader.query_plan_proofs()
            self.assertEqual([r['status'] for r in proof['sources']],['unavailable','ready','ready'])
        self.assertEqual(calls,['one','two','three'])
        self.assertEqual(len(self.reader._proof_retry_at),1)

    def test_currentness_budget_expiry_revokes_all_rows(self):
        _,check=self._proof_seams()
        self.reader.refresh()
        def slow_check(prepared):
            if prepared=='three': self.clock+=8
            return True
        check.side_effect=slow_check
        current=self.reader.check_current()
        self.assertFalse(current['collection_current'])
        self.assertTrue(all(not row['current'] for row in current['sources']))

    def test_wrong_token_retains_members_but_no_proofs(self):
        self._proof_seams(); self.reader.refresh()
        proof=self.reader.query_plan_proofs(snapshot_token='obsolete')
        self.assertEqual(proof['snapshot_token'],'obsolete')
        self.assertEqual(len(proof['sources']),3)
        self.assertTrue(all(not r['bindings'] and r['proof'] is None for r in proof['sources']))

    def test_no_cross_request_ready_cache(self):
        self.reader.query()
        self.assertTrue(self.reader.check_current()['fresh'])
        self.config['revision']+=1
        self.assertFalse(self.reader.check_current()['fresh'])

    def test_exact_token_does_not_revalidate_another_publication(self):
        result = self.reader.query()
        self.assertTrue(self.reader.check_current(snapshot_token=result['snapshot_token'])['fresh'])
        stale = self.reader.check_current(snapshot_token='obsolete')
        self.assertEqual(stale['status'],'stale')
        self.assertEqual(stale['snapshot_token'],'obsolete')
        self.assertEqual(self.reader.query_plan_proofs(snapshot_token='obsolete')['status'],'unavailable')
        self.assertEqual(self.reader.query_consumer_proof(snapshot_token='obsolete')['completeness'],'unknown')

    def test_duplicate_binding_and_fixed_bounds(self):
        sources._validate_members(self.config['members'])
        bad=copy.deepcopy(self.config['members']); bad[1]['binding_refs']=bad[0]['binding_refs']
        with self.assertRaisesRegex(OperationError,'duplicate-binding'): sources._validate_members(bad)
        with self.assertRaises(OperationError): sources.ReadSourceCollectionReader('project',max_sources=100)
        from project_orrery_core.operation_context import require_context
        empty = sources.ReadCollectionContext()
        with self.assertRaises(OperationError): require_context(empty)
        with self.assertRaises(OperationError): sources._collection_inputs(empty, 'project')

    def test_broken_active_never_falls_back_and_one_shot_wins(self):
        chosen=object()
        self.assertIs(sources.select_read_source('p',one_shot_reader=chosen),chosen)
        with patch.object(sources,'_path',return_value=Path('existing')), patch.object(sources.os.path,'lexists',return_value=True):
            self.assertIsInstance(sources.select_read_source('p'),sources.ReadSourceCollectionReader)

    def test_legacy_reader_currentness_does_not_take_member_lock(self):
        # Exercise the actual legacy method, independent of the fake source seam.
        check = ORIGINAL_READER.check_current
        item=SimpleNamespace(_context=object(),_lock=threading.Lock())
        with item._lock, patch.object(sub,'require_context',return_value={}):
            self.assertTrue(check(item))

    def test_http_revalidates_technical_evidence_without_ledger_event(self):
        from project_orrery_core import task_operations
        context = object()
        item = SimpleNamespace(_context=context, _technical_observation=(context, [], 'old'))
        with patch.object(sub, 'require_context', return_value={}), patch.object(
                task_operations, 'technical_source_currentness', return_value='revoked'):
            self.assertFalse(ORIGINAL_READER.check_current(item))


class CollectionPublicationTests(unittest.TestCase):
    def test_signed_history_idempotency_disable_and_tamper(self):
        from project_orrery_core import local_operation_adapter as local
        from project_orrery_core.operation_context import canonical
        from project_orrery_core.exclusive_resource_platform import replace_fence
        with tempfile.TemporaryDirectory(prefix='orrery-collection-codec-') as temporary, patch(
                'subprocess.Popen',side_effect=AssertionError('codec spawns no Git')):
            root=Path(temporary); common=root/'.git'; common.mkdir()
            issuer=local._LocalIssuer(common,create=True)
            store=common/'store'; store.mkdir()
            host=SimpleNamespace(root=root,common=common,store=store,issuer=issuer)
            members=[dict(slot_id='one',subscription_revision=1,subscription_sha256='a'*64,binding_refs=['binding:one'])]
            # Only the member trust seam is substituted; persistence, signatures,
            # exclusive lock, CAS/history and disable are actual implementations.
            with patch.object(local,'_LocalHost',return_value=host), patch.object(sub,'_paths',return_value=(root,common,root/'unused',root/'unused.lock')), \
                 patch.object(sources,'_member',return_value=({}, {'project_ref':'project'}, {}, {})) as member:
                first=sources.configure_read_collection(root,'active',members,0,None,'one')
                path=sources._path(root,'active'); first_bytes=path.read_bytes()
                second=sources.configure_read_collection(root,'active',members,1,first['sha256'],'two')
                self.assertEqual((path.with_suffix('.history')/'0000000001.json').read_bytes(),first_bytes)
                with self.assertRaises(OperationError):
                    sources.configure_read_collection(root,'active',members,2,second['sha256'],'one')
                member.side_effect=NeedsRevalidation('source revoked')
                stopped=sources.configure_read_collection(root,'active',members,2,second['sha256'],'stop',enabled=False)
                self.assertEqual(stopped['status'],'disabled')
                self.assertEqual(sources.selected_read_collection_id(root),'active')
                self.assertEqual(sources.inspect_read_collection(root)['status'],'disabled')
                forged=sources._read(host,'active'); forged['enabled']=True
                replace_fence(path,canonical(forged))
                self.assertEqual(sources.inspect_read_collection(root)['status'],'unavailable')
                self.assertEqual(sources.selected_read_collection_id(root),'active')


ORIGINAL_READER=sub.SubscriptionReader
if __name__=='__main__': unittest.main()
