"""Bounded real HTTP evidence, not browser or production-startup acceptance."""
from __future__ import annotations

from contextlib import ExitStack, contextmanager
import hashlib
import http.client
import json
import logging
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/docsite'))
from tests.test_task_operation_projection import PipelineRun
from project_orrery_observatory.workstream_graph_cache import WorkstreamGraphDelivery
from project_orrery_observatory.workstream_relation_graph import project_core_relation_graph
from build_workstream_relation_graph import core_relation_provider
import serve_orrery as service
from serve_team_observatory import TeamUIState


@contextmanager
def isolated_io():
    """Fail before external I/O; count actual children, including background Git."""
    original_popen, original_run = subprocess.Popen, subprocess.run
    original_connect, original_bind = socket.socket.connect, socket.socket.bind
    original_getaddrinfo = socket.getaddrinfo
    original_handle = service.UnifiedHandler.handle
    request_thread = threading.local()
    lock = threading.Lock()
    audit = {'children': 0, 'request_children': 0, 'violations': [], 'ports': set()}
    children = []
    temporary_root = Path(tempfile.gettempdir()).resolve()

    def refuse(reason):
        audit['violations'].append(reason)
        raise AssertionError(reason)

    def popen(args, *positional, **kwargs):
        with lock:
            if getattr(request_thread, 'active', False):
                audit['request_children'] += 1
                refuse('HTTP request attempted a subprocess')
            if not isinstance(args, (list, tuple)) or not args or Path(str(args[0])).stem.lower() != 'git':
                refuse('only bounded local Git children are permitted')
            if kwargs.get('shell'):
                refuse('shell subprocess is forbidden')
            cwd = kwargs.get('cwd')
            if '-C' in args:
                cwd = args[args.index('-C') + 1]
            if cwd is None or not Path(cwd).resolve().is_relative_to(temporary_root):
                refuse('Git target is outside the disposable project')
            if audit['children'] >= 500:
                refuse('shared two-scenario subprocess ceiling reached')
            audit['children'] += 1
        # No global/system Git hooks, transports, prompts or credentials.
        kwargs['env'] = {**kwargs.get('env', os.environ), 'GIT_CONFIG_NOSYSTEM': '1',
                         'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_ALLOW_PROTOCOL': 'file',
                         'GIT_TERMINAL_PROMPT': '0'}
        if os.name == 'nt':
            kwargs['creationflags'] = kwargs.get('creationflags', 0) | subprocess.CREATE_NO_WINDOW
        child = original_popen(args, *positional, **kwargs)
        children.append(child)
        return child

    def run(*args, **kwargs):
        kwargs.setdefault('timeout', 20)
        return original_run(*args, **kwargs)

    def connect(sock, address):
        if not isinstance(address, tuple) or address[0] != '127.0.0.1' or address[1] not in audit['ports']:
            refuse('connection outside the owned HTTP listener')
        return original_connect(sock, address)

    def bind(sock, address):
        if address != ('127.0.0.1', 0):
            refuse('only an ephemeral loopback listener is permitted')
        return original_bind(sock, address)

    def getaddrinfo(host, *args, **kwargs):
        if host != '127.0.0.1':
            refuse('external DNS is forbidden')
        return original_getaddrinfo(host, *args, **kwargs)

    def handle(handler):
        request_thread.active = True
        try:
            return original_handle(handler)
        finally:
            request_thread.active = False

    with ExitStack() as stack:
        stack.enter_context(patch('subprocess.Popen', side_effect=popen))
        stack.enter_context(patch('subprocess.run', side_effect=run))
        stack.enter_context(patch.object(socket.socket, 'connect', connect))
        stack.enter_context(patch.object(socket.socket, 'connect_ex', lambda *_: refuse('connect_ex forbidden')))
        stack.enter_context(patch.object(socket.socket, 'bind', bind))
        stack.enter_context(patch.object(socket.socket, 'sendto', lambda *_: refuse('datagram forbidden')))
        stack.enter_context(patch('socket.getaddrinfo', side_effect=getaddrinfo))
        stack.enter_context(patch('socket.getfqdn', return_value='127.0.0.1'))
        stack.enter_context(patch.object(service.UnifiedHandler, 'handle', handle))
        try:
            yield audit
        finally:
            # Only handles actually created by this fixture, never discovered PIDs.
            for child in children:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=5)


class GraphOperationHTTPTests(unittest.TestCase):
    def test_real_http_increment_and_rejected_locators(self):
        # Two scenarios share one real Local fixture and one listener; 500 total
        # children is stricter than the approved 500-per-scenario ceiling.
        with isolated_io() as audit, ExitStack() as stack:
            run = PipelineRun(card_sources=True)
            stack.callback(run.close)
            bound = run.bind()
            stack.enter_context(patch.dict(os.environ, {
                'ORRERY_PLANNING_INPUTS': run.registry_path,
                'ORRERY_PLANNING_AUTHORITY_SHA': run.plan_source_sha,
            }))
            stack.enter_context(patch.object(service, 'ROOT', run.project.root))
            # Deliberately exclude the unrelated legacy AI shell: importing it
            # bootstraps a configured broker. This adapter only injects fixture
            # HTML; the HTTP handler/state, Graph provider/reader and receipts
            # below remain real. No claim about normal launch or shell rendering.
            stack.enter_context(patch.object(service, 'legacy_serve', SimpleNamespace(
                inject_qa=lambda page: page, _stop_managed_broker=lambda: None)))
            stack.enter_context(patch.object(service, 'TeamUIState', TeamUIState))
            identity = SimpleNamespace(cleanup=lambda: None)
            state = service.UnifiedState(identity=identity, logger=logging.getLogger('orrery-http-fixture'),
                page='<!doctype html><title>Isolated HTTP fixture</title>', operation_context_ref=run.ref)
            server = service.UnifiedServer(('127.0.0.1', 0), state)
            port = server.server_address[1]
            self.assertNotIn(port, (8765, 43871, 43872))
            audit['ports'].add(port)
            listener = threading.Thread(target=server.serve_forever, kwargs={'poll_interval': .05},
                                        name='orrery-isolated-http')
            listener.start()

            def close_server():
                server.shutdown()
                listener.join(timeout=5)
                try:
                    self.assertFalse(listener.is_alive())
                finally:
                    server.server_close()
                    audit['ports'].discard(port)
                self.assertEqual(server.fileno(), -1)
            stack.callback(close_server)

            def delivery_for(locator):
                delivery = WorkstreamGraphDelivery(run.project.root, operation_context_ref=locator)
                def close_delivery():
                    self.assertTrue(delivery.close(timeout=30), 'owned Graph workers did not terminate')
                stack.callback(close_delivery)
                state.graph_delivery = delivery
                delivery.start(provider=lambda: core_relation_provider(run.project.root),
                               projector=project_core_relation_graph)
                if delivery._worker is not None:
                    delivery._worker.join(timeout=120)
                    self.assertFalse(delivery._worker.is_alive(), 'bounded Graph preparation timed out')
                return delivery

            requests = []
            def get_graph(query=''):
                connection = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
                try:
                    connection.request('GET', '/api/v1/workstreams/graph' + query)
                    response = connection.getresponse()
                    raw = response.read(16 * 1024 * 1024 + 1)
                    self.assertEqual(response.status, 200)
                    self.assertLessEqual(len(raw), 16 * 1024 * 1024)
                    self.assertIn('application/json', response.getheader('Content-Type'))
                    self.assertEqual(response.getheader('Cache-Control'), 'no-store')
                    value = json.loads(raw)
                    self.assertEqual(value['contract_type'], 'workstream-graph-delivery-v1')
                    self.assertTrue(value['read_only'])
                    self.assertFalse(value['execution_capability'])
                    for locator in (run.ref, run.prepared['descriptor']['context_id']):
                        self.assertNotIn(locator, raw.decode('utf-8'))
                    requests.append({'status': response.status, 'bytes': len(raw),
                                     'sha256': hashlib.sha256(raw).hexdigest(),
                                     'reader_status': value['operation_reader_status']})
                    return value
                finally:
                    connection.close()

            with self.subTest(scenario='actual-delivery-increment'):
                delivery = delivery_for(run.ref)
                initial = get_graph()
                self.assertEqual(initial['operation_reader_status'], 'ready')
                initial_operations = initial['projection']['task_operations']
                self.assertEqual(initial_operations['cursor']['revision'], bound['event']['revision'])
                self.assertEqual([event['kind'] for event in initial_operations['events']], ['bind'])
                delivered = run.call('delivery', run.delivery())
                # Let the real five-second reader budget elapse; do not mutate
                # its cursor, timing, proof, provider or ready state.
                deadline = time.monotonic() + 15
                while True:
                    updated = get_graph()
                    operations = updated['projection']['task_operations']
                    if operations['cursor']['revision'] == delivered['event']['revision']:
                        break
                    self.assertLess(time.monotonic(), deadline, 'HTTP delivery increment never appeared')
                    time.sleep(.5)
                self.assertEqual([event['kind'] for event in operations['events']], ['bind', 'delivery'])
                self.assertEqual(operations['events'][-1]['operation_id'], delivered['event']['operation_id'])
                self.assertEqual(operations['packages'][0]['binding_ref'], run.binding_ref)
                self.assertEqual(operations['packages'][0]['delivery']['completeness'], 'complete')
                self.assertEqual(operations['pending_operations'], [])
                self.assertNotEqual(initial['source_fingerprint'], updated['source_fingerprint'])
                self.assertNotEqual(initial['browser_delivery']['projection_hash'],
                                    updated['browser_delivery']['projection_hash'])
                self.assertIn('记录：已交付', updated['browser_delivery']['panel_html'])
                self.assertEqual(updated['provider_runs_since_start'], initial['provider_runs_since_start'])
                self.assertEqual(updated['generation'], initial['generation'])
                cached = json.loads((delivery.cache_root / 'current.json').read_text(encoding='utf-8'))
                self.assertNotIn('task_operations', cached['projection'])
                self.assertTrue(delivery.close(timeout=30))

            with self.subTest(scenario='invalid-and-write-locators'):
                for label, locator in (('missing', 'nonexistent-http-read-context'),
                                       ('write', run.prepared['descriptor']['context_id'])):
                    with self.subTest(locator=label):
                        denied_delivery = delivery_for(locator)
                        # A URL cannot replace the service owner's refused source
                        # with the valid read locator, nor select another root.
                        denied = get_graph('?operation_context_ref=' + run.ref + '&project=outside')
                        self.assertEqual(denied['operation_reader_status'], 'unavailable')
                        operations = denied['projection']['task_operations']
                        self.assertEqual(operations['packages'], [])
                        self.assertEqual(operations['events'], [])
                        self.assertIsNone(operations['cursor'])
                        self.assertFalse(operations['execution_capability'])
                        self.assertTrue(denied_delivery.close(timeout=30))

            self.assertEqual(audit['request_children'], 0)
            self.assertEqual(audit['violations'], [])
            self.assertLessEqual(audit['children'], 500)
            print(json.dumps({'http_evidence': requests, 'git_children': audit['children'],
                              'http_request_children': audit['request_children'],
                              'scenarios': 2, 'external_connections': 0}, sort_keys=True), flush=True)


if __name__ == '__main__':
    unittest.main()
