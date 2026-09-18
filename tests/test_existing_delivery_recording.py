"""Bounded pure checks for existing-delivery dependencies, not native proof."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests import test_local_operation_adapter  # imports the repository Core path
from project_orrery_core import local_operation_adapter as local
from project_orrery_core.operation_context import OperationError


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
