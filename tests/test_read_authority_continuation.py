"""Pure continuation chain rules; no real grant issuance or anchor mutation."""
import copy
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'packages/project-orrery-core/src'))
from project_orrery_core import read_authority_continuation as continuation
from project_orrery_core import local_operation_adapter as local, read_subscription as sub
from project_orrery_core.operation_context import OperationError, NeedsRevalidation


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


if __name__ == '__main__': unittest.main()
