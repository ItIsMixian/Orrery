from __future__ import annotations

import contextlib
import datetime as dt
import http.client
from http.server import ThreadingHTTPServer
import io
import json
import logging
from pathlib import Path
import re
import sys
import threading
from types import SimpleNamespace
import unittest

from tests.test_exclusive_resource_ownership import Fixture, ROOT
from project_orrery_observatory.exclusive_resource_panel import ExclusiveResourcePanel, API, PAGE, COOKIE
from project_orrery_cli.exclusive_resources import main as cli_main
from project_orrery_core.exclusive_resource_ownership import new_id

sys.path.insert(0, str(ROOT / "scripts/docsite"))
import serve_orrery


class ExclusiveGatewayTests(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()
        self.panel = ExclusiveResourcePanel(self.fx.gateway, session_seconds=600)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), serve_orrery.UnifiedHandler)
        self.server.state = SimpleNamespace(exclusive_resource_panel=self.panel, logger=logging.getLogger("exclusive-fixture"))
        self.thread = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02})
        self.thread.start()
        self.port = self.server.server_address[1]
        self.cookie = None

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(5)
        self.assertFalse(self.thread.is_alive())

    def call(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=60)
        request_headers = {"Origin": f"http://127.0.0.1:{self.port}", "Content-Type": "application/json"}
        if self.cookie:
            request_headers["Cookie"] = self.cookie
        request_headers.update(headers or {})
        connection.request(method, path, body=None if body is None else json.dumps(body), headers=request_headers)
        response = connection.getresponse()
        payload, result_headers, code = response.read(), dict(response.getheaders()), response.status
        connection.close()
        if "Set-Cookie" in result_headers:
            self.cookie = result_headers["Set-Cookie"].split(";", 1)[0]
        return code, payload, result_headers

    def page_action(self, action):
        code, page, headers = self.call("GET", PAGE)
        self.assertEqual(code, 200)
        match = re.search(r'data-action="' + action + r'" data-subject="([^"]+)" data-challenge="([^"]+)"', page.decode())
        self.assertIsNotNone(match)
        return {"action": action, "subject_id": match[1], "challenge": match[2]}

    def test_full_real_http_fixture_flow(self):
        self.assertEqual(self.call("GET", PAGE)[0], 200)
        request = self.fx.request()
        self.assertEqual(self.call("POST", API + "/request", request)[0], 200)
        approval = self.page_action("approve")
        code, payload, _ = self.call("POST", API + "/confirm", approval)
        self.assertEqual(code, 200, payload)
        grant = json.loads(payload)
        self.assertEqual(self.call("POST", API + "/confirm", approval)[0], 400)
        code, payload, _ = self.call("POST", API + "/acquire", {"grant_id": grant["grant_id"], "lease_seconds": 300})
        self.assertEqual(code, 200, payload)
        claim = json.loads(payload)
        code, payload, _ = self.call("POST", API + "/apply", self.fx.apply_request(claim))
        self.assertEqual(code, 200, payload)
        self.assertTrue(json.loads(payload)["writes_performed"])
        revoke = self.page_action("revoke")
        code, payload, _ = self.call("POST", API + "/confirm", revoke)
        self.assertEqual(code, 200, payload)
        self.assertEqual(json.loads(payload)["status"], "effective")

    def test_cross_origin_host_session_and_forged_actor_refused(self):
        self.assertEqual(self.call("POST", API + "/request", self.fx.request())[0], 400)
        self.call("GET", PAGE)
        for headers in ({"Origin": "http://attacker.invalid"}, {"Host": "attacker.invalid"}, {"Sec-Fetch-Site": "cross-site"}):
            with self.subTest(headers=headers):
                self.assertEqual(self.call("POST", API + "/request", self.fx.request(), headers)[0], 400)
        self.assertEqual(self.call("POST", API + "/confirm", {"actor": "human", "approved": True})[0], 400)
        self.assertFalse(any(v["contract_type"].endswith("-grant") for v in self.fx.gateway.inspect()["entities"]))

    def test_challenge_wrong_session_and_request(self):
        self.fx.gateway.submit_request(self.fx.request())
        approval = self.page_action("approve")
        wrong = {**approval, "subject_id": "different-request"}
        self.assertEqual(self.call("POST", API + "/confirm", wrong)[0], 400)
        self.call("GET", PAGE)  # New session cannot consume another session's challenge.
        self.assertEqual(self.call("POST", API + "/confirm", approval)[0], 400)

    def test_default_off_routes_and_template_parity(self):
        self.server.state.exclusive_resource_panel = None
        for method, path in (("GET", PAGE), ("POST", API + "/request")):
            code, body, _ = self.call(method, path, {} if method == "POST" else None)
            self.assertEqual(code, 404)
            self.assertEqual(json.loads(body)["error"], "default-off")
        root = ROOT / "scripts/docsite/serve_orrery.py"
        template = ROOT / "skills/project-orrery/assets/project-template/scripts/docsite/serve_orrery.py"
        self.assertEqual(root.read_bytes(), template.read_bytes())

    def test_cli_module_request_inspect_and_no_approval_command(self):
        self.call("GET", PAGE)
        session = self.fx.boundary / "fixture-session.txt"
        session.write_text(self.cookie.split("=", 1)[1])
        request_file = self.fx.boundary / "request.json"
        request_file.write_text(json.dumps(self.fx.request()))
        common = ["--url", f"http://127.0.0.1:{self.port}", "--session-file", str(session)]
        with contextlib.redirect_stdout(io.StringIO()) as output:
            result = cli_main(["request", *common, "--input", str(request_file)])
        self.assertEqual(result, 0, output.getvalue())
        with contextlib.redirect_stdout(io.StringIO()) as output:
            result = cli_main(["inspect", *common])
        self.assertEqual(result, 0)
        self.assertNotIn(session.read_text(), output.getvalue())
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            cli_main(["approve", *common])

    def test_http_explicit_transfer_requires_fresh_page_confirmation(self):
        _, _, old = self.fx.ready()
        self.fx.owner["member_id"] = "fixture-successor"
        request = self.fx.request()
        self.fx.gateway.submit_request(request)
        code, body, _ = self.call("POST", API + "/confirm", self.page_action("approve"))
        self.assertEqual(code, 200, body)
        grant = json.loads(body)
        transition = self.fx.transition(old, "transfer")
        transition.update(successor_grant_id=grant["grant_id"], successor_claim_id=new_id("claim"),
                          confirmation_id="pending-local-confirmation",
                          requested_lease_expires_at=(dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=120)).isoformat())
        code, body, _ = self.call("POST", API + "/transition", transition)
        self.assertEqual(code, 200, body)
        self.assertFalse(json.loads(body)["writes_performed"])
        self.fx.release_ready = True
        code, body, _ = self.call("POST", API + "/confirm", self.page_action("transfer"))
        self.assertEqual(code, 200, body)
        self.assertEqual(json.loads(body)["owner_binding"]["member_id"], "fixture-successor")


if __name__ == "__main__":
    unittest.main()
