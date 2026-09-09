import io
import json
import subprocess
import unittest
import datetime
from pathlib import Path
from contextlib import redirect_stdout
from unittest.mock import patch

from tests.test_task_operations import FixtureRun, CATALOG
from project_orrery_core import operation_context as oc, task_operations as op
from project_orrery_cli.operations import main


class OperationContextTests(unittest.TestCase):
    def test_expiry_and_reparse_boundary_need_revalidation_without_git(self):
        run=FixtureRun()
        self.addCleanup(run.host.close)
        original=datetime.datetime
        class Later(original):
            @classmethod
            def now(cls,tz=None):
                return original.now(tz)+datetime.timedelta(hours=2)
        with patch.object(subprocess,"run",side_effect=AssertionError("must not Git")):
            with patch.object(oc.dt,"datetime",Later):
                with self.assertRaises(oc.NeedsRevalidation):op.query_operations(run.context)
            lstat=Path.lstat
            def reparse(path,*args,**kwargs):
                result=lstat(path,*args,**kwargs)
                if path==run.host.store.parent:
                    from types import SimpleNamespace
                    return SimpleNamespace(st_mode=result.st_mode,st_file_attributes=1024)
                return result
            with patch.object(Path,"lstat",reparse):
                with self.assertRaises(oc.NeedsRevalidation):op.query_operations(run.context)
    def test_prepare_is_separate_and_serialized_or_fake_context_has_no_power(self):
        with oc.IsolatedOperationHost(CATALOG) as host:
            with patch.object(subprocess,"run",wraps=subprocess.run) as calls:
                prepared=oc.prepare_operation_context(fixture=host,actor_ref="agent-one")
            self.assertEqual(calls.call_count,1)
            self.assertEqual(prepared["git_calls"],1)
            oc.shape(prepared["descriptor"],oc.CONTEXT_SCHEMA)
            with patch.object(subprocess,"run",side_effect=AssertionError("ordinary Git")):
                self.assertEqual(op.query_operations(prepared["context"])["events"],[])
                for fake in (prepared["descriptor"],oc.OperationContext(),None):
                    with self.assertRaises(oc.NeedsRevalidation):op.query_operations(fake)
                self.assertEqual(oc.prepare_operation_context(fixture=host,context_ref=prepared["descriptor"]["context_id"])["status"],"needs-revalidation")
        self.assertEqual(oc.prepare_operation_context()["status"],"unsupported")

    def test_revocation_registry_policy_and_descriptor_tamper_invalidate(self):
        for cause in ("revoke","registry","policy","descriptor","locator"):
            with self.subTest(cause=cause):
                run=FixtureRun()
                try:
                    if cause=="revoke":run.host.revoked.add(run.prepared["descriptor"]["context_id"])
                    elif cause=="registry":run.host.catalog["packages"][0]["binding"]["scope_revision"]+=1
                    elif cause=="policy":run.host.catalog["policy"]["agent_transcription"]=False
                    elif cause=="locator":run.host.store=run.host.private
                    else:
                        state=oc._CAPABILITIES[run.context]
                        record=state["record"].copy();record["actor_ref"]="agent-two"
                        state["path"].write_text(json.dumps(record))
                    with patch.object(subprocess,"run",side_effect=AssertionError("invalid context must not Git")):
                        with self.assertRaises(oc.NeedsRevalidation):op.query_operations(run.context)
                finally:run.host.close()

    def test_policy_identity_and_cli_fail_closed_without_host_adapter(self):
        with oc.IsolatedOperationHost(CATALOG) as host:
            with self.assertRaises(oc.OperationError):oc.prepare_operation_context(fixture=host,actor_ref="unknown")
        for action in ("prepare","feedback","close","query"):
            with patch.object(subprocess,"run",side_effect=AssertionError("CLI must not Git")):
                with redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(main([action,"--json"]),2)
            self.assertFalse(json.loads(output.getvalue())["execution_capability"])
