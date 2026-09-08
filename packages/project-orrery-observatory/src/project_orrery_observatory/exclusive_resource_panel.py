"""Independent, default-off loopback fixture confirmation surface.

Same-origin cookies + single-use server challenges bind actions, not human biology.
Another same-user process can imitate a browser; this is not OS isolation.
"""
from __future__ import annotations

import datetime as dt
from html import escape
from http.cookies import SimpleCookie
import json
import secrets
import threading
from urllib.parse import urlsplit

from project_orrery_core.exclusive_resource_ownership import (
    Gateway, GatewayError, MAX_INPUT, decode_json, digest, hash_value, time_value, validate,
)

PAGE = "/exclusive-resources"
API = "/api/v1/exclusive-resources"
COOKIE = "orrery_exclusive_fixture"
REVOKE_REASON = "Explicit local fixture revocation"


class ExclusiveResourcePanel:
    def __init__(self, gateway: Gateway, *, session_seconds: int):
        gateway._enabled()
        if type(session_seconds) is not int or not 0 < session_seconds <= 86400:
            raise GatewayError("invalid-input: explicit session lifetime required")
        self.gateway = gateway
        self.session_seconds = session_seconds
        self.sessions = {}
        self.challenges = {}
        self.transfers = {}
        self.lock = threading.RLock()

    def _prune(self):
        current = time_value(self.gateway._time())
        self.sessions = {k: v for k, v in self.sessions.items() if time_value(v) > current}
        self.challenges = {k: v for k, v in self.challenges.items() if time_value(v["expires_at"]) > current
                           and v["session_hash"] in self.sessions}
        if len(self.sessions) >= 64 or len(self.challenges) >= 256:
            raise GatewayError("invalid-input: confirmation capacity")

    def _session(self, handler):
        cookie = SimpleCookie()
        cookie.load(handler.headers.get("Cookie", ""))
        token = cookie.get(COOKIE)
        key = digest(token.value.encode()) if token else None
        if key not in self.sessions or time_value(self.sessions[key]) <= time_value(self.gateway._time()):
            raise GatewayError("confirmation-invalid: local session required")
        return key

    def _challenge(self, session, action, subject, binding):
        token = secrets.token_urlsafe(32)
        key = digest(token.encode())
        self.challenges[key] = {"session_hash": session, "challenge_hash": key,
                                "expires_at": self.sessions[session], "action": action,
                                "subject_id": subject, "subject_sha256": binding}
        return token

    def _page(self, handler):
        self._prune()
        token = secrets.token_urlsafe(32)
        session = digest(token.encode())
        expiry = time_value(self.gateway._time()) + dt.timedelta(seconds=self.session_seconds)
        self.sessions[session] = expiry.isoformat().replace("+00:00", "Z")
        snapshot = self.gateway.inspect()
        grants = {v["request_id"] for v in snapshot["entities"] if v["contract_type"].endswith("-grant")}
        cards = []
        for item in snapshot["entities"]:
            kind = item["contract_type"]
            if kind == "exclusive-resource-request" and item["request_id"] not in grants:
                action, subject, binding = "approve", item["request_id"], item["request_sha256"]
                label = "批准此隔离请求"
            elif kind == "exclusive-resource-grant" and item["status"] == "active":
                action, subject = "revoke", item["grant_id"]
                binding = hash_value({"grant_id": subject, "revision": item["revision"], "reason": REVOKE_REASON})
                label = "撤销此隔离授权"
            elif kind == "exclusive-resource-operation" and item["status"] in {"prepared", "indeterminate"}:
                action, subject, binding = "recover", item["operation_id"], hash_value(item)
                label = "核对现场并保留结果"
            else:
                continue
            challenge = self._challenge(session, action, subject, binding)
            cards.append("<section><pre>" + escape(json.dumps(item, ensure_ascii=False, indent=2)) + "</pre>"
                         + f'<button data-action="{action}" data-subject="{escape(subject)}" data-challenge="{challenge}">{label}</button></section>')
        for transition in self.transfers.values():
            subject = transition["claim_id"]
            challenge = self._challenge(session, "transfer", subject, hash_value(transition, "confirmation_id"))
            cards.append("<section><h2>显式交还并转移隔离资源</h2><pre>"
                         + escape(json.dumps(transition, ensure_ascii=False, indent=2))
                         + f'</pre><button data-action="transfer" data-subject="{escape(subject)}" data-challenge="{challenge}">确认已保全并转移</button></section>')
        nonce = secrets.token_urlsafe(24)
        body = ("<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content='width=device-width'>"
                "<title>Orrery · 隔离授权验证</title><style>body{max-width:900px;margin:40px auto;padding:20px;font:16px system-ui;background:#f3f5f7;color:#192938}section{background:white;padding:20px;margin:20px 0;border:1px solid #ccd6df;border-radius:10px}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}button{padding:12px;background:#174f6b;color:white;border:0;border-radius:5px;cursor:pointer}</style>"
                "<h1>独占资源 · 隔离验证</h1><p>仅为临时 fixture 数据。此页面不会启用真实项目授权。</p>"
                "<p>批准绑定下面的具体任务、权威版本、文件和期限；不替代审阅或发布门。</p>"
                + ("".join(cards) or "<p>没有待确认项。可通过独立 CLI 提交隔离请求，再刷新此页。</p>")
                + "<p id=result role=status></p>"
                + f'<script nonce="{nonce}">'
                + "document.querySelectorAll('button').forEach(b=>b.onclick=async()=>{b.disabled=true;try{let r=await fetch('"
                + API + "/confirm',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:b.dataset.action,subject_id:b.dataset.subject,challenge:b.dataset.challenge})});let v=await r.json();document.getElementById('result').textContent=r.ok?'操作已记录，请刷新查看当前状态。':v.error;}catch(e){document.getElementById('result').textContent='连接失败；请检查当前状态，不要假定操作成功。';}});</script></html>").encode()
        handler.send_response(200)
        handler.send_header("Content-Type", "text/html; charset=utf-8")
        handler.send_header("Content-Length", str(len(body)))
        handler.send_header("Cache-Control", "no-store")
        handler.send_header("X-Content-Type-Options", "nosniff")
        handler.send_header("Content-Security-Policy", f"default-src 'none'; style-src 'unsafe-inline'; script-src 'nonce-{nonce}'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        handler.send_header("Set-Cookie", f"{COOKIE}={token}; HttpOnly; SameSite=Strict; Path=/")
        handler.end_headers()
        handler.wfile.write(body)

    def handle(self, handler, path):
        with self.lock:
            host = f"127.0.0.1:{handler.server.server_address[1]}"
            if handler.client_address[0] not in {"127.0.0.1", "::1"} or handler.headers.get("Host") != host:
                raise GatewayError("confirmation-invalid: exact loopback Host required")
            if handler.command == "GET" and path == PAGE:
                # No permissive CORS or embedding. Cross-site navigation is also rejected.
                if handler.headers.get("Sec-Fetch-Site", "none") not in {"none", "same-origin"}:
                    raise GatewayError("confirmation-invalid: cross-site navigation")
                self._page(handler)
                return
            self._session(handler)
            if handler.command == "GET" and path == API + "/inspect":
                send_json(handler, 200, self.gateway.inspect())
                return
            if handler.command != "POST" or handler.headers.get("Origin") != "http://" + host:
                raise GatewayError("confirmation-invalid: exact Origin required")
            if handler.headers.get("Sec-Fetch-Site", "same-origin") != "same-origin":
                raise GatewayError("confirmation-invalid: cross-site request")
            if handler.headers.get("Transfer-Encoding") or handler.headers.get_content_type() != "application/json":
                raise GatewayError("invalid-input: JSON body required")
            length = int(handler.headers.get("Content-Length", "-1"))
            if not 0 <= length <= MAX_INPUT:
                raise GatewayError("invalid-input: body ceiling")
            body = decode_json(handler.rfile.read(length))
            action = path.removeprefix(API + "/")
            if action == "confirm":
                if not isinstance(body, dict) or set(body) != {"action", "subject_id", "challenge"}:
                    raise GatewayError("invalid-input: exact confirmation fields")
                session = self._session(handler)
                key = digest(str(body["challenge"]).encode())
                context = self.challenges.get(key)
                if not context or context["session_hash"] != session or context["action"] != body["action"] or context["subject_id"] != body["subject_id"]:
                    raise GatewayError("confirmation-invalid: wrong challenge binding")
                if time_value(context["expires_at"]) <= time_value(self.gateway._time()):
                    raise GatewayError("confirmation-invalid: expired challenge")
                del self.challenges[key]  # Failed actions require a fresh review, never replay.
                context = {**context, "capability": self.gateway._confirm_capability}
                if body["action"] == "approve":
                    result = self.gateway.approve(body["subject_id"], context=context)
                elif body["action"] == "revoke":
                    result = self.gateway.revoke(body["subject_id"], context=context, reason=REVOKE_REASON)
                elif body["action"] == "recover":
                    current = next((v for v in self.gateway.inspect()["entities"] if v.get("operation_id") == body["subject_id"]), None)
                    if not current or hash_value(current) != context["subject_sha256"]:
                        raise GatewayError("confirmation-invalid: recovery observation changed")
                    result = self.gateway.recover(body["subject_id"])
                elif body["action"] == "transfer":
                    transition = self.transfers.get(body["subject_id"])
                    if not transition or hash_value(transition, "confirmation_id") != context["subject_sha256"]:
                        raise GatewayError("confirmation-invalid: transfer changed")
                    result = self.gateway.transition(transition, context=context)
                    del self.transfers[body["subject_id"]]
                else:
                    raise GatewayError("invalid-input: confirmation action")
            elif action == "request":
                result = self.gateway.submit_request(body)
            elif action == "acquire":
                if not isinstance(body, dict) or set(body) != {"grant_id", "lease_seconds"}:
                    raise GatewayError("invalid-input: acquire fields")
                result = self.gateway.acquire(body["grant_id"], lease_seconds=body["lease_seconds"])
            elif action == "apply":
                result = self.gateway.apply(body)
            elif action == "transition":
                validate(body, "claim-transition")
                if body["action"] == "transfer":
                    if len(self.transfers) >= 64:
                        raise GatewayError("invalid-input: transfer request ceiling")
                    if body["claim_id"] in self.transfers and self.transfers[body["claim_id"]] != body:
                        raise GatewayError("confirmation-invalid: pending transfer already exists")
                    self.transfers[body["claim_id"]] = body
                    result = {"pending_local_confirmation": body["transition_id"], "writes_performed": False}
                else:
                    result = self.gateway.transition(body)
            else:
                send_json(handler, 404, {"error": "not-found"})
                return
            send_json(handler, 200, result)


def send_json(handler, code, value):
    payload = json.dumps(value, ensure_ascii=True).encode()
    handler.send_response(code)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(payload)))
    handler.send_header("Cache-Control", "no-store")
    handler.send_header("X-Content-Type-Options", "nosniff")
    handler.end_headers()
    handler.wfile.write(payload)


def handle_exclusive_route(handler) -> bool:
    path = urlsplit(handler.path).path
    if path != PAGE and path != API and not path.startswith(API + "/"):
        return False
    panel = getattr(handler.server.state, "exclusive_resource_panel", None)
    if panel is None:
        send_json(handler, 404, {"error": "default-off", "actual_project_enabled": False})
        return True
    try:
        panel.handle(handler, path)
    except (ValueError, OSError) as exc:
        send_json(handler, 400, {"error": str(exc)[:200]})
    return True
