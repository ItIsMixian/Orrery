"""Bounded pure checks for existing-delivery dependencies, not native proof."""
import copy
import hashlib
import json
import tempfile
from types import SimpleNamespace
import unittest
from pathlib import Path
from unittest.mock import patch

from tests import test_local_operation_adapter  # imports the repository Core path
from project_orrery_core import local_operation_adapter as local
from project_orrery_core.operation_context import OperationError


class CurrentAuthorGrantPreservationTests(unittest.TestCase):
    """Pure policy selection checks; archive verification remains a trust seam."""
    def setUp(self):
        self.enterContext(patch('subprocess.Popen',side_effect=AssertionError('Git0 required')))
        self.enterContext(patch('socket.socket',side_effect=AssertionError('no network')))
        self.root=Path(self.enterContext(tempfile.TemporaryDirectory()))
        common=self.root/'.git'; directory=common/'contexts'; directory.mkdir(parents=True)
        issuer=SimpleNamespace(directory=common/'issuer'); issuer.directory.mkdir()
        self.host=SimpleNamespace(root=self.root,common=common,issuer=issuer,
            archive=SimpleNamespace(directory=directory,load=lambda key:(copy.deepcopy(self.records[key]),{})))
        self.source=dict(anchor_ref='orrery/anchor.json',anchor_id='anchor',anchor_revision=1,
            anchor_sha256='c'*64,author_ref='refs/heads/authors',author_sha='b'*40)
        self.anchor=dict(authorization_path='docs/policy.md')
        self.anch=self.enterContext(patch.object(local,'_anchor',side_effect=lambda common:(self.anchor,copy.deepcopy(self.source))))
        self.water=self.enterContext(patch.object(local,'_highwater',side_effect=lambda *args:{'author_source':copy.deepcopy(self.source)}))
        self.grant=dict(grant_id='original',revision=1,status='active',scope='original')
        self.old_policy=dict(schema_version=2,contract_type='task-operation-authorization',policy_id='policy',
            revision=1,status='active',project_ref='project',decision_ref='docs/decision.md',decision_sha='d'*40,grants=[self.grant])
        self.original=dict(project_ref='project',policy_ref='docs/policy.md',policy_sha256=local.digest(self.old_policy),
            grant_ref='original',grant_revision=1,grant_sha256=local.digest(self.grant),
            author_source={**self.source,'author_sha':'a'*40})
        self.policy=copy.deepcopy(self.old_policy); self.policy['revision']=2
        self.policy['grants'].append(dict(grant_id='unrelated',revision=1,status='active'))
        self.records={}
        self.publish('current',self.policy)

    def publish(self,key,policy):
        snapshot={'policy':copy.deepcopy(policy)}
        ref='orrery/operation-inputs-v1/'+key+'.json'
        path=self.host.common/ref; path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(snapshot),encoding='utf-8')
        record=dict(context_id=key,schema_version=3,adapter='local',project_ref='project',
            author_source=copy.deepcopy(self.source),policy_sha256=local.digest(policy),
            source_fingerprints=[dict(ref='git/'+ref,sha256=local.digest(snapshot))])
        self.records[key]=record
        (self.host.archive.directory/(local.digest(key)+'.json')).write_text(json.dumps(record),encoding='utf-8')

    def check(self):
        return local.current_author_preserves_grant(self.host,self.source,self.original,self.old_policy)

    def test_unrelated_grant_addition_preserves_original(self):
        self.assertTrue(self.check())

    def test_verified_material_reuse_still_checks_supporting_bytes(self):
        with patch.object(self.host.archive,'load',wraps=self.host.archive.load) as verifier:
            self.assertTrue(self.check())
            first=verifier.call_count
            self.assertTrue(self.check())
            self.assertEqual(verifier.call_count,first)
            (self.host.common/'orrery/operation-inputs-v1/current.json').write_text('{}',encoding='utf-8')
            self.assertFalse(self.check())
            self.assertGreater(verifier.call_count,first)

    def test_original_grant_revocation_change_absence_and_duplicate_refused(self):
        for grants in ([],[{**self.grant,'status':'revoked'}],[{**self.grant,'scope':'changed'}],
                       [{**self.grant,'revision':2}],[self.grant,self.grant]):
            with self.subTest(grants=grants):
                self.publish('current',{**self.policy,'grants':grants})
                self.assertFalse(self.check())

    def test_global_policy_identity_and_approval_changes_refused(self):
        for key,value in [('policy_id','other'),('decision_sha','e'*40),('status','revoked'),('revision',0)]:
            with self.subTest(key=key):
                self.publish('current',{**self.policy,key:value})
                self.assertFalse(self.check())

    def test_missing_signature_snapshot_integrity_and_revocation_refused(self):
        with patch.object(self.host.archive,'load',side_effect=OperationError('bad signature')):
            self.assertFalse(self.check())
        snapshot=self.host.common/'orrery/operation-inputs-v1/current.json'
        snapshot.write_text('{}',encoding='utf-8')
        self.assertFalse(self.check())
        self.publish('current',self.policy)
        (self.host.issuer.directory/('revoked-'+local.digest('current'))).write_bytes(b'')
        self.assertFalse(self.check())

    def test_highwater_mismatch_and_conflicting_current_policy_refused(self):
        with patch.object(local,'_highwater',return_value={'author_source':{}}):
            self.assertFalse(self.check())
        self.publish('conflict',{**self.policy,'revision':3})
        self.assertFalse(self.check())

    def test_authority_change_during_observation_refused(self):
        observed=copy.deepcopy(self.source)
        with patch.object(local,'_anchor',side_effect=[(self.anchor,observed),(self.anchor,{**observed,'author_sha':'f'*40})]):
            self.assertFalse(self.check())

    def test_whitelist_addition_requires_exact_backup_and_unchanged_identity(self):
        old=dict(schema_version=1,contract_type='task-operation-authority-anchor',anchor_id='anchor',revision=1,
            status='active',project_ref='project',author_ref='refs/heads/authors',minimum_authority_sha='a'*40,
            authorization_path='docs/policy.md',review_policy_paths=['docs/old.md'])
        raw=json.dumps(old).encode(); old_hash=hashlib.sha256(raw).hexdigest()
        self.original['author_source']['anchor_sha256']=old_hash
        self.source.update(anchor_revision=2,anchor_sha256='f'*64)
        self.anchor={**old,'revision':2,'review_policy_paths':['docs/old.md','docs/new.md']}
        self.publish('current',self.policy)
        self.assertFalse(self.check())
        backup=self.host.common/'orrery/read-authority-anchor-backups-v1'/(old_hash+'.json')
        backup.parent.mkdir(parents=True); backup.write_bytes(raw)
        self.assertTrue(self.check())
        self.anchor['review_policy_paths']=['docs/new.md']
        self.assertFalse(self.check())
        self.anchor['review_policy_paths']=['docs/old.md','docs/new.md']
        self.anchor['minimum_authority_sha']='e'*40
        self.assertFalse(self.check())


class AuthorityMaterialReuseTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch('subprocess.Popen',side_effect=AssertionError('Git0 required')))
        self.enterContext(patch('socket.socket',side_effect=AssertionError('no network')))
        self.common=Path(self.enterContext(tempfile.TemporaryDirectory()))/'.git'
        self.common.mkdir()
        self.issuer=local._LocalIssuer(self.common,create=True)
        self.directory=self.common/'orrery/operation-authority-v1'
        self.directory.mkdir()
        self.value=local._seal(self.issuer,dict(revision=1,author_source={'author_sha':'a'*40},previous_sha256=None),
            schema={'type':'object'},hash_field='record_sha256')
        self.path=self.directory/'0000000001.json'
        self.path.write_text(json.dumps(self.value),encoding='utf-8')

    def test_identical_material_reused_but_changed_bytes_reverified(self):
        with patch.object(local,'_verify_highwater_material',wraps=local._verify_highwater_material) as verify:
            self.assertEqual(local._highwater(self.common,self.issuer),self.value)
            returned=local._highwater(self.common,self.issuer)
            self.assertEqual(verify.call_count,1)
            returned['revision']=99
            self.assertEqual(local._highwater(self.common,self.issuer)['revision'],1)
            self.path.write_text(json.dumps({**self.value,'author_source':{'author_sha':'b'*40}}),encoding='utf-8')
            with self.assertRaises(OperationError): local._highwater(self.common,self.issuer)
            self.assertEqual(verify.call_count,2)

    def test_added_archive_and_bad_membership_cannot_reuse_cache(self):
        local._highwater(self.common,self.issuer)
        directory=local._ContextArchive(self.issuer).directory
        directory.mkdir()
        (directory/'unexpected.json').write_text('{',encoding='utf-8')
        with self.assertRaises(OperationError): local._highwater(self.common,self.issuer)

    def test_current_key_identity_is_checked_on_cache_hit(self):
        from unittest.mock import PropertyMock
        local._highwater(self.common,self.issuer)
        with patch.object(type(self.issuer),'key_id',new_callable=PropertyMock,return_value='issuer-other'):
            with self.assertRaises(OperationError): local._highwater(self.common,self.issuer)

    def test_history_removal_cannot_reuse_cached_observed_issuance(self):
        directory=local._ContextArchive(self.issuer).directory
        directory.mkdir()
        record=dict(schema_version=3,context_id='observed',author_source=self.value['author_source'])
        (directory/'observed.json').write_text(json.dumps(record),encoding='utf-8')
        # Archive authentication is a separate seam; exercise the history gate.
        with patch.object(local._ContextArchive,'load',return_value=(record,{})):
            local._highwater(self.common,self.issuer)
            self.path.unlink()
            with self.assertRaisesRegex(OperationError,'issued authority missing'):
                local._highwater(self.common,self.issuer)


class ExistingDeliveryDependencyTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('pure checks: no processes')))
        self.enterContext(patch('socket.socket', side_effect=AssertionError('no network')))
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.common = self.root / '.git'
        self.common.mkdir()
        self.session = dict(worktree_id='tree', workstream_id='task', member_id='owner', host_id='host',
            active_host_id='host', scope_revision=1, branch='refs/heads/task', head='a'*40,
            expected_writes=['feature.py'], governing_docs=['docs/plan.md'],
            platform_session={'session_id':'one'}, captured_at='2026-09-18T00:00:00Z')

    def test_ordinary_head_dirty_and_observation_updates_do_not_change_identity(self):
        updated = {**self.session, 'head':'b'*40, 'dirty_fingerprint':'c'*64,
                   'captured_at':'2026-09-18T01:00:00Z', 'scope_fingerprint':'d'*64,
                   'integration_oid':'e'*40}
        self.assertEqual(local._recording_identity(self.session), local._recording_identity(updated))

    def test_identity_scope_and_declared_authority_changes_are_not_ignored(self):
        for key, value in [('worktree_id','other'), ('workstream_id','other'), ('member_id','other'),
                           ('host_id','other'), ('active_host_id','other'), ('scope_revision',2),
                           ('branch','refs/heads/other'), ('platform_session',{'session_id':'other'}),
                           ('expected_writes',['other.py']), ('governing_docs',['docs/other.md'])]:
            with self.subTest(key=key):
                self.assertNotEqual(local._recording_identity(self.session),
                                    local._recording_identity({**self.session,key:value}))

    def test_inventory_uses_explicit_sources_not_peer_or_workspace_observations(self):
        grant = dict(input_source_refs=['docs/report.json'], technical_input_sources=[
            {'ref':'git-private/orrery/operation-validation-inputs/decision.json'}],
            acceptance_policy={'technical_authority':{'approval_ref':'docs/approval.md'}})
        with patch.object(local, '_members', return_value=[(self.root,self.common)]), \
             patch.object(local, '_input_hash', return_value='a'*64):
            rows = local._existing_delivery_inputs(self.root,self.common,self.session,grant,
                                                   {'decision_ref':'docs/decision.md'})
        self.assertEqual({row['ref'] for row in rows}, {'project/.project-orrery.json','project/AGENTS.md',
            'git/config','recording-session/orrery/worktree.json','project/docs/decision.md',
            'project/docs/report.json','git/orrery/operation-validation-inputs/decision.json',
            'project/docs/approval.md'})

    def test_recording_session_path_cannot_escape_or_name_arbitrary_file(self):
        for ref in ['recording-session/../worktree.json','recording-session/config',
                    'recording-session/orrery/other.json']:
            with self.subTest(ref=ref), self.assertRaises(OperationError):
                local._input_hash(self.root,self.common,ref)


if __name__ == '__main__':
    unittest.main()
