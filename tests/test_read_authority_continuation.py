"""Pure rules and isolated signed-file publication; never the live project."""
import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'packages/project-orrery-core/src'))
from project_orrery_core import read_authority_continuation as continuation
from project_orrery_core import local_operation_adapter as local, read_subscription as sub
from project_orrery_core.operation_context import OperationError, NeedsRevalidation, digest
REAL_LOCAL_HOST = local._LocalHost


class ContinuationRulesTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('no processes')))
        self.enterContext(patch('socket.socket', side_effect=AssertionError('no network')))
        self.old = dict(schema_version=1, contract_type='task-operation-authority-anchor', anchor_id='one',
            revision=1, status='active', project_ref='project', author_ref='refs/heads/author',
            minimum_authority_sha='a'*40, authorization_path='docs/policy.md', review_policy_paths=['docs/review.md'])
        self.new = {**self.old, 'revision': 2, 'review_policy_paths': ['docs/review.md', 'docs/new.md']}

    def test_only_strict_whitelist_addition(self):
        continuation.validate_anchor_addition(self.old, self.new)
        for field, value in [('revision', 3), ('status','revoked'), ('author_ref','refs/heads/other'),
                             ('review_policy_paths', ['docs/new.md']), ('minimum_authority_sha','b'*40)]:
            with self.subTest(field=field), self.assertRaises(OperationError):
                continuation.validate_anchor_addition(self.old, {**self.new, field:value})

    def test_noop_and_revoked_anchor_cannot_be_preserved(self):
        with self.assertRaises(OperationError): continuation.validate_anchor_addition(self.old, self.old)
        with self.assertRaises(OperationError): continuation.validate_anchor_addition({**self.old, 'status':'revoked'}, self.new)

    def chain(self):
        host = SimpleNamespace(common=Path('unused'))
        identity = {'root':[1,2], 'common':[1,3], 'store':[1,4]}
        original = dict(context_id='source', grant_sha256='b'*64, policy_sha256='c'*64,
            project_ref='project', actor_ref='actor', host_ref='host',
            author_source=dict(anchor_sha256='d'*64, anchor_revision=1, anchor_id='one',
                               anchor_ref=local.ANCHOR_REF, author_ref='refs/heads/author'))
        subscription = dict(revision=3, selection=['binding:one'])
        row = dict(old_anchor_sha256='d'*64, old_anchor_revision=1, new_anchor_sha256='e'*64,
            new_anchor_revision=2, identity=identity, project_ref='project', anchor_id='one',
            anchor_ref=local.ANCHOR_REF, author_ref='refs/heads/author', authorization_path='docs/policy.md',
            actor_ref='actor', host_ref='host', old_review_policy_paths=self.old['review_policy_paths'],
            new_review_policy_paths=self.new['review_policy_paths'],
            preserved_sources=[continuation._preserved(subscription, original, {})])
        self.enterContext(patch.object(sub, '_identity', return_value=identity))
        self.enterContext(patch.object(local, '_anchor', return_value=(self.new, {})))
        records = self.enterContext(patch.object(continuation, '_records', return_value=[row]))
        args = (host, subscription, original, {}, dict(anchor_sha256='e'*64, anchor_revision=2))
        return records, row, args

    def test_exact_subscription_is_preserved_without_rewrite(self):
        records, row, args = self.chain()
        before = copy.deepcopy(args[1:])
        continuation.verify_continuation(*args)
        self.assertEqual(args[1:], before)
        args[1]['selection'].append('binding:outside')
        with self.assertRaises(NeedsRevalidation): continuation.verify_continuation(*args)

    def test_missing_duplicate_and_identity_replacement_fail_closed(self):
        records, row, args = self.chain()
        for values in ([], [row,row], [{**row,'host_ref':'other'}], [{**row,'new_anchor_revision':3}]):
            records.return_value = values
            with self.assertRaises(NeedsRevalidation): continuation.verify_continuation(*args)


class ContinuationPublicTests(unittest.TestCase):
    """Real signed receipt/atomic files; source/author trust seams are isolated."""
    def setUp(self):
        self.enterContext(patch('subprocess.Popen',side_effect=AssertionError('no subprocesses')))
        self.enterContext(patch('socket.socket',side_effect=AssertionError('no network')))
        self.root=Path(self.enterContext(tempfile.TemporaryDirectory(prefix='orrery-continuation-')))
        common=self.root/'.git'; common.mkdir()
        issuer=local._LocalIssuer(common,create=True)
        store=common/'store'; store.mkdir()
        self.host=SimpleNamespace(root=self.root,common=common,issuer=issuer,store=store)
        self.enterContext(patch.object(local,'_LocalHost',return_value=self.host))
        self.enterContext(patch.object(local,'_git',return_value=b''))
        self.enterContext(patch.object(local,'_highwater',return_value=None))
        self.enterContext(patch.object(local,'_author_blob',return_value='author fixture'))
        self.old=dict(schema_version=1,contract_type='task-operation-authority-anchor',anchor_id='one',
            revision=1,status='active',project_ref='project',author_ref='refs/heads/author',
            minimum_authority_sha='a'*40,authorization_path='docs/policy.md',review_policy_paths=['docs/review.md'])
        self.new={**self.old,'revision':2,'review_policy_paths':['docs/review.md','docs/new.md']}
        self.old_raw=json.dumps(self.old,indent=2).encode()
        self.anchor=common/local.ANCHOR_REF
        self.anchor.write_bytes(self.old_raw)
        self.ref=common/self.old['author_ref']; self.ref.parent.mkdir(parents=True);self.ref.write_text('a'*40)
        self.next=self.root/'new-anchor.json';self.next.write_text(json.dumps(self.new))
        self.identity={'root':[1,2],'common':[1,3],'store':[1,4]}
        self.enterContext(patch.object(sub,'_identity',return_value=self.identity))
        self.value=dict(revision=3,selection=['binding:one'],source_context_ref='context-one')
        self.original=dict(context_id='context-one',grant_sha256='b'*64,policy_sha256='c'*64,
                           actor_ref='actor',host_ref='host')
        self.catalog={}
        self.read=self.enterContext(patch.object(sub,'_read',side_effect=lambda *a:copy.deepcopy(self.value)))
        self.source=self.enterContext(patch.object(sub,'_source',side_effect=lambda *a:(copy.deepcopy(self.original),self.catalog,{})))
        self.host.archive=SimpleNamespace(load=lambda ref:(copy.deepcopy(self.original),self.catalog))
        self.slot_lock=store/'subscription.lock';self.slot_lock.touch()
        self.enterContext(patch.object(sub,'_paths',return_value=(None,None,store/'subscription.json',self.slot_lock)))
        self.policy=dict(status='active',project_ref='project',read_authority_continuations=[])
        self.annotation=self.enterContext(patch.object(local,'_annotation',side_effect=lambda *a:copy.deepcopy(self.policy)))
        self.inspect_args=dict(continuation_id='one',new_anchor_path=self.next,actor_ref='actor',host_ref='host',slot_ids=[None])

    def files(self):
        return {p.relative_to(self.root).as_posix():p.read_bytes() for p in self.root.rglob('*') if p.is_file()}

    def publish(self):
        inspection=continuation.inspect_authority_continuation(self.root,**self.inspect_args)
        self.policy['read_authority_continuations']=[inspection['approval']]
        receipt=continuation.prepare_authority_continuation(self.root,**self.inspect_args,
            author_sha='a'*40,idempotency_key='one',apply=True)
        self.assertEqual(receipt['status'],'preserved')
        return dict(**self.inspect_args,receipt_sha256=receipt['receipt_sha256'],author_sha='a'*40,
            expected_old_anchor_sha256=hashlib.sha256(self.old_raw).hexdigest(),expected_old_anchor_revision=1,
            new_anchor_sha256=hashlib.sha256(self.next.read_bytes()).hexdigest())

    def test_inspect_before_approval_has_no_writes_or_signing(self):
        before=self.files()
        with patch.object(self.host.issuer,'sign',side_effect=AssertionError('inspection must not sign')):
            result=continuation.inspect_authority_continuation(self.root,**self.inspect_args)
        self.assertEqual(self.files(),before)
        self.assertFalse(result['writes_performed'])
        self.assertEqual(result['material_sha256'],digest(result['approval']))
        self.assertEqual(result['approval']['preserved_sources'][0]['subscription_revision'],3)
        self.annotation.assert_not_called()

    def test_inspect_missing_source_revocation_and_illegal_addition(self):
        before=self.files()
        with patch.object(sub,'_source',side_effect=NeedsRevalidation('revoked')):
            with self.assertRaises(NeedsRevalidation):continuation.inspect_authority_continuation(self.root,**self.inspect_args)
        self.assertEqual(self.files(),before)
        self.next.write_text(json.dumps({**self.new,'author_ref':'refs/heads/other'}))
        with self.assertRaises(OperationError):continuation.inspect_authority_continuation(self.root,**self.inspect_args)

    def test_real_host_inspection_opens_only_existing_issuer(self):
        before=self.files()
        def existing_issuer(common,create=False):
            self.assertFalse(create)
            return self.host.issuer
        with patch.object(local,'_LocalHost',REAL_LOCAL_HOST),patch.object(local,'_layout',return_value=(self.root,self.host.common)),patch.object(local,'_LocalIssuer',side_effect=existing_issuer),patch.object(self.host.issuer,'sign',side_effect=AssertionError('no signing')):
            self.assertFalse(continuation.inspect_authority_continuation(self.root,**self.inspect_args)['writes_performed'])
        self.assertEqual(self.files(),before)

    def test_public_apply_preview_backup_and_readonly_replay(self):
        args=self.publish();before=self.files()
        self.assertEqual(continuation.apply_authority_continuation(self.root,**args)['status'],'ready')
        self.assertEqual(self.files(),before)
        result=continuation.apply_authority_continuation(self.root,**args,apply=True)
        self.assertEqual(result['status'],'applied',result)
        self.assertTrue(result['writes_performed'])
        self.assertEqual(self.anchor.read_bytes(),self.next.read_bytes())
        backup=self.host.common/'orrery/read-authority-anchor-backups-v1'/ (args['expected_old_anchor_sha256']+'.json')
        self.assertEqual(backup.read_bytes(),self.old_raw)
        after=self.files()
        self.assertFalse(continuation.apply_authority_continuation(self.root,**args,apply=True)['writes_performed'])
        self.assertEqual(self.files(),after)

    def test_missing_receipt_and_approval_rejected(self):
        args=self.publish();before=self.files()
        with self.assertRaises(NeedsRevalidation):
            continuation.apply_authority_continuation(self.root,**{**args,'receipt_sha256':'0'*64},apply=True)
        self.policy['read_authority_continuations']=[]
        with self.assertRaises(OperationError):continuation.apply_authority_continuation(self.root,**args,apply=True)
        self.assertEqual(self.files(),before)

    def test_exact_cas_author_and_selection_rejections(self):
        args=self.publish();before=self.files()
        for changes in ({'expected_old_anchor_sha256':'0'*64},{'expected_old_anchor_revision':2},
                        {'new_anchor_sha256':'0'*64},{'author_sha':'b'*40},{'actor_ref':'other'},
                        {'slot_ids':[]},{'apply':'yes'}):
            with self.subTest(changes=changes),self.assertRaises((OperationError,NeedsRevalidation)):
                continuation.apply_authority_continuation(self.root,**{**args,'apply':True,**changes})
        self.assertEqual(self.files(),before)

    def test_source_subscription_and_revocation_changes_rejected(self):
        args=self.publish()
        for target,field,value in ((self.value,'revision',4),(self.original,'grant_sha256','d'*64)):
            original=target[field];target[field]=value
            with self.assertRaises(NeedsRevalidation):continuation.apply_authority_continuation(self.root,**args,apply=True)
            target[field]=original
        revoked=self.host.issuer.directory/('revoked-'+digest(self.original['context_id']))
        revoked.touch()
        with self.assertRaises(NeedsRevalidation):continuation.apply_authority_continuation(self.root,**args,apply=True)
        self.assertEqual(self.anchor.read_bytes(),self.old_raw)

    def test_anchor_author_and_target_drift_rejected_before_write(self):
        args=self.publish()
        for target,replacement in ((self.anchor,json.dumps({**self.old,'revision':3}).encode()),
                                   (self.ref,b'b'*40),(self.next,json.dumps({**self.new,'status':'revoked'}).encode())):
            original=target.read_bytes();target.write_bytes(replacement)
            before=self.files()
            with self.subTest(target=target.name),self.assertRaises((OperationError,NeedsRevalidation)):
                continuation.apply_authority_continuation(self.root,**args,apply=True)
            self.assertEqual(self.files(),before)
            target.write_bytes(original)

    def test_cli_inspect_and_apply_route_to_public_api(self):
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'packages/project-orrery-cli/src'))
        from project_orrery_cli import operations
        import contextlib,io
        request=self.root/'request.json';request.write_text('{}')
        for action,function in [('inspect','inspect_authority_continuation'),('apply','apply_authority_continuation')]:
            with patch.object(continuation,function,return_value={'status':'test','writes_performed':False}) as public,contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(operations.main(['authority-continuation-'+action,'--project',str(self.root),'--request',str(request),'--json']),0)
                public.assert_called_once_with(self.root)

    def test_failure_after_replacement_is_indeterminate_and_readback_is_readonly(self):
        from project_orrery_core import exclusive_resource_platform as platform
        args=self.publish();replace=platform.apply_file
        def interrupted(*a):
            replace(*a)
            raise OSError('lost acknowledgement')
        with patch.object(platform,'apply_file',side_effect=interrupted) as call:
            result=continuation.apply_authority_continuation(self.root,**args,apply=True)
            self.assertEqual(call.call_count,1)
        self.assertEqual(result['status'],'indeterminate')
        self.assertIsNone(result['writes_performed'])
        before=self.files()
        self.assertEqual(continuation.apply_authority_continuation(self.root,**args)['status'],'applied')
        self.assertEqual(self.files(),before)

    def test_failed_backup_does_not_replace_anchor(self):
        from project_orrery_core import exclusive_resource_platform as platform
        args=self.publish()
        with patch.object(platform,'publish_record',side_effect=OSError('backup unavailable')):
            result=continuation.apply_authority_continuation(self.root,**args,apply=True)
        self.assertEqual(result['status'],'indeterminate')
        self.assertEqual(self.anchor.read_bytes(),self.old_raw)


if __name__ == '__main__': unittest.main()
