"""Service-owned, bounded historical operation reads; never issue capabilities."""
from __future__ import annotations

import copy
from contextlib import contextmanager
import hashlib
import json
import re
import posixpath
import threading
import time
from pathlib import Path
from typing import Any


def _fingerprint(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":")).encode()).hexdigest()


class TaskOperationReader:
    """Service-local reads; content proof preparation belongs to the Graph background."""

    RESPONSE_WAIT_SECONDS = 3.0  # Existing browser fetch deadline is 10 seconds.
    RESPONSE_QUEUE_SECONDS = 1.0

    def __init__(self, root: Path, common: Path, context_ref: str | None = None,
                 consumer_domain_path: str | None = None):
        self.root, self.common = Path(root).absolute(), Path(common).absolute()
        self._context_ref = context_ref
        from project_orrery_core.read_subscription import SubscriptionReader
        # An explicit one-shot locator always wins; it is never upgraded.
        self._subscription = SubscriptionReader(self.root) if context_ref is None else None
        self._consumer_domain_path = consumer_domain_path
        self._lock = threading.Lock()
        # Expensive Core checks serialize separately from published state. HTTP
        # waits for at most one bounded verification, never for this gate itself.
        self._read_gate = threading.Lock()
        self._read_revision = 0
        self._response_job = None
        self._response_target = object()
        self._response_epoch = object()
        self._closed = False
        # Observational notification only, never a reusable validation result.
        self._publication_hint = ''
        self._proof_notice_revision = 0
        self._response_pending = False
        self._next_read = 0.0
        self._cursor = None
        self._events: list[dict[str, Any]] = []
        self._last = None
        self._view = self._empty("not-configured" if context_ref is None else "unavailable")
        self._prepared_plans = None
        self._proof_target = None
        self._proof_view = None
        self._proof_attempt = None
        self._proof_attempt_token = None
        self._proof_retry_at = 0.0
        self._prepared_consumer = None
        self._consumer_target = None
        self._consumer_view = None
        self._consumer_attempt = None
        self._consumer_token = None
        self._consumer_retry_at = 0.0

    @staticmethod
    def _empty(status):
        return {"status": status, "packages": [], "history": [], "events": [],
                "pending_operations": [], "cursor": None, "relation_scope": "bounded-grant-only",
                "currentness_scope": "historical-not-revalidated", "source_write_authority": "not-granted",
                "execution_capability": False, "writes_performed": False, "source": "local-controlled-adapter"}

    def _checking(self, reason="operation-validation-in-progress"):
        result = {**self._empty("checking"), "fresh": False, "reason": reason,
                  "consumer_domain": self._unknown_consumers(reason)}
        result['bound_plan_proofs'] = {
            'evidence_kind': 'bound-plan-content-consistency', 'status': 'unknown',
            'bindings': {}, 'reason': reason}
        result['fingerprint'] = _fingerprint(result)
        return result

    @contextmanager
    def _read_slot(self, job):
        if job is None:
            acquired = self._read_gate.acquire()
        else:
            acquired = self._read_gate.acquire(timeout=max(0.0, min(
                self.RESPONSE_QUEUE_SECONDS, job['deadline'] - time.monotonic())))
        try:
            if acquired and job is not None:
                job['started'].set()
            yield acquired
        finally:
            if acquired:
                self._read_gate.release()

    def _run_read(self, method, proof_target=None, *, response_epoch=None, response_job=None):
        """Validate in an isolated candidate, then conditionally publish once.

        Published containers are replaced, not mutated by the read routines.
        Prepared capabilities and the subscription stay opaque Core objects;
        they are never copied into a browser result or treated as cached grants.
        """
        with self._read_slot(response_job) as acquired:
            if not acquired:
                return self._checking('operation-source-busy')
            with self._lock:
                if self._closed or (response_epoch is not None and response_epoch is not self._response_epoch):
                    return self._checking('operation-read-superseded')
                revision = self._read_revision
                source = (self._context_ref, self._subscription)
                candidate = copy.copy(self)
                candidate._lock = threading.Lock()
                previous_next_read = candidate._next_read
            if method == 'snapshot':
                result = candidate._snapshot_unpublished(proof_target)
                # One-shot locators retain their read budget, but an HTTP reply
                # must not reuse its old ready view after expiry/revocation.
                if response_epoch is not None and candidate._context_ref is not None and result['status'] == 'ready':
                    try:
                        from project_orrery_core.operation_context import require_context
                        state = require_context(candidate._proof_context())
                        if (state['record'].get('mode') != 'read'
                                or state['host'].root != self.root or state['host'].common != self.common):
                            raise ValueError('read context identity mismatch')
                    except (OSError, ValueError, KeyError, TypeError):
                        result = self._checking('read-context-or-source-unavailable')
                        candidate._view = {**candidate._view, 'status': 'stale', 'fresh': False}
            else:
                candidate._refresh_subscription_unpublished()
                if candidate._next_read != previous_next_read:
                    # A ten-second query must not exhaust its own five-second
                    # cadence and immediately monopolize the gate again.
                    candidate._next_read = time.monotonic() + 5.0
                result = None
            publication_hint = _fingerprint([candidate._view, candidate._proof_view, candidate._consumer_view])
            with self._lock:
                if (self._closed or revision != self._read_revision
                        or source != (self._context_ref, self._subscription)
                        or (response_epoch is not None and response_epoch is not self._response_epoch)):
                    return self._checking('operation-read-superseded')
                if (response_job is not None and time.monotonic() >= response_job['deadline']
                        and result['status'] == 'ready'):
                    return self._checking('operation-validation-delayed')
                for field in ('_view', '_last', '_cursor', '_events', '_next_read',
                              '_proof_view', '_proof_retry_at', '_consumer_view', '_consumer_retry_at'):
                    setattr(self, field, getattr(candidate, field))
                self._read_revision += 1
                self._publication_hint = publication_hint
                if response_job is not None:
                    response_job['revision'] = self._read_revision
            return result

    def snapshot(self, proof_target=None, *, response=False):
        """HTTP selects a bounded response; internal reads can finish validation."""
        if response:
            return self.response_snapshot(proof_target)
        return self._run_read('snapshot', proof_target)

    def response_snapshot(self, proof_target=None):
        """Bound queueing and verification together; never cache ready replies.

        A busy/slow validation returns no qualified operation records. A finished
        job is never reused by a later request: each response retains the actual
        Core currentness check, including disable/revocation and lease expiry.
        """
        if not self._lock.acquire(blocking=False):
            self._response_pending = True
            return self._checking()
        try:
            if self._closed:
                return self._checking('operation-reader-closed')
            if proof_target != self._response_target:
                self._response_target = proof_target
                self._response_epoch = object()
                self._read_revision += 1
            epoch = self._response_epoch
            job = self._response_job
            if job is None:
                job = {'done': threading.Event(), 'started': threading.Event(), 'epoch': epoch,
                       'result': None, 'deadline': time.monotonic() + self.RESPONSE_WAIT_SECONDS}
                self._response_job = job
                def validate():
                    try:
                        job['result'] = self._run_read('snapshot', proof_target, response_epoch=epoch, response_job=job)
                    except Exception:
                        job['result'] = self._checking('operation-validation-failed')
                    finally:
                        with self._lock:
                            if self._response_job is job:
                                self._response_job = None
                        job['done'].set()
                job['thread'] = threading.Thread(target=validate, name='orrery-operation-response', daemon=True)
                try:
                    job['thread'].start()
                except RuntimeError:
                    self._response_job = None
                    self._response_pending = True
                    return self._checking('operation-validation-worker-unavailable')
        finally:
            self._lock.release()
        if not job['done'].wait(max(0.0, job['deadline'] - time.monotonic())):
            self._response_pending = True
            return self._checking('operation-validation-delayed' if job['started'].is_set()
                                  else 'operation-source-busy')
        with self._lock:
            if (self._closed or job['epoch'] is not self._response_epoch or epoch is not self._response_epoch
                    or (job['result']['status'] != 'checking' and job.get('revision') != self._read_revision)):
                self._response_pending = True
                return self._checking('operation-read-superseded')
        self._response_pending = job['result']['status'] == 'checking'
        return copy.deepcopy(job['result'])

    def close(self):
        with self._lock:
            self._closed = True
            self._response_epoch = object()
            self._read_revision += 1
            self._proof_notice_revision += 1

    def _snapshot_unpublished(self, proof_target=None):
        with self._lock:
            if (self._subscription is not None and self._view['status'] == 'ready'
                    and not self._subscription.check_current()):
                self._view = {**self._view, 'status': 'stale', 'fresh': False,
                              'reason': 'subscription-or-short-lease-unavailable'}
            # Even health/Graph requests share this budget; no per-frame query.
            if self._context_ref is not None and time.monotonic() >= self._next_read:
                self._next_read = time.monotonic() + 5.0
                self._read()
            result = copy.deepcopy(self._view)
            if proof_target is not None and result['status'] == 'ready':
                # A cached exact SHA is not a substitute for a missing/currently
                # invalid proof. Cold or failed preparation remains explicit.
                result['bound_plan_proofs'] = {
                    'evidence_kind': 'bound-plan-content-consistency', 'status': 'unknown',
                    'graph_authority_sha': proof_target[2], 'bindings': {},
                    'reason': 'current-binding-proof-unavailable'}
            if (proof_target is not None and proof_target == self._proof_target
                    and result['status'] == 'ready' and self._proof_view is not None):
                result['bound_plan_proofs'] = copy.deepcopy(self._proof_view)
            result['consumer_domain'] = self._unknown_consumers(
                'not-configured' if self._consumer_domain_path is None else 'source-or-generation-unavailable')
            if (proof_target is not None and proof_target == self._consumer_target
                    and result['status'] == 'ready' and self._consumer_view is not None):
                if self._consumer_view.get('cursor') == result.get('cursor'):
                    result['consumer_domain'] = copy.deepcopy(self._consumer_view)
                else:
                    result['consumer_domain'] = self._unknown_consumers('operation-cursor-mismatch')
            result["fingerprint"] = _fingerprint(result)
            return result

    def refresh_subscription(self):
        return self._run_read('subscription')

    def _refresh_subscription_unpublished(self):
        """Existing Graph worker only; HTTP snapshots never renew a lease."""
        if self._subscription is None:
            return
        with self._lock:
            if time.monotonic() < self._next_read:
                return
            self._next_read = time.monotonic() + 5.0
            result = self._subscription.query()
            if result['fresh'] and result['status'] == 'ready':
                try:
                    context = self._subscription._read_context()
                    from project_orrery_core.operation_context import require_context
                    state = require_context(context)
                    if state['host'].root != self.root or state['host'].common != self.common:
                        raise ValueError('subscription root mismatch')
                except (OSError, ValueError, KeyError, TypeError):
                    self._view = {**(copy.deepcopy(self._last) if self._last else self._empty('unavailable')),
                                  'status': 'stale' if self._last else 'unavailable', 'fresh': False}
                    return
                view = {**result['snapshot'], 'status': 'ready', 'fresh': True}
                self._cursor, self._events = copy.deepcopy(view['cursor']), copy.deepcopy(view['events'])
                self._last = self._view = view
                if self._prepared_plans is not None:
                    from project_orrery_core.operation_consumer_sources import query_binding_plans
                    proof = query_binding_plans(self._prepared_plans, context)
                    self._proof_view = self._plan_proof_view(proof, self._proof_target)
                    if proof['status'] != 'ready':
                        self._proof_retry_at = min(self._proof_retry_at, time.monotonic() + 30.0)
            else:
                self._view = {**(copy.deepcopy(self._last) if self._last else self._empty(result['status'])),
                              'status': 'stale' if self._last else result['status'], 'fresh': False}

    def _proof_context(self):
        if self._subscription is not None:
            return self._subscription._read_context()
        from project_orrery_core.local_operation_adapter import resume_local_context
        return resume_local_context(self.root, self._context_ref)

    def _plan_proof_view(self, proof, target):
        """Keep current Core evidence distinct from its cached Graph target.

        No SHA is rewritten. The projection join must still check the exact
        path/anchor/content and original binding against this current proof.
        """
        value = copy.deepcopy(proof)
        value['graph_authority_sha'] = target[2] if target is not None else None
        if self._subscription is not None:
            selected = {p['binding_ref'] for p in self._view['packages']}
            value['bindings'] = {k: v for k, v in value.get('bindings', {}).items() if k in selected}
        return value

    @staticmethod
    def _unknown_consumers(reason):
        return {'completeness': 'unknown', 'currentness_scope': 'needs-revalidation',
                'packages': [], 'cursor': None, 'reason_codes': [reason],
                'execution_capability': False, 'source_write_authority': 'not-granted',
                'writes_performed': False}

    def prepare_consumer_proof(self, target):
        """Existing Graph background only; neither discover nor issue a capability."""
        if self._context_ref is None or self._consumer_domain_path is None or target is None:
            return
        from project_orrery_core.local_operation_adapter import resume_local_context
        from project_orrery_core.operation_consumer_sources import prepare_consumer_domain, query_consumer_domain

        self.snapshot(target)
        with self._lock:
            if self._view['status'] != 'ready':
                return
            attempt = (target, _fingerprint([e for e in self._events if e['kind'] == 'bind']))
            if attempt == self._consumer_attempt and time.monotonic() < self._consumer_retry_at:
                return
            self._consumer_attempt = attempt
            token = self._consumer_token = object()
            self._consumer_retry_at = float('inf')
        try:
            context = resume_local_context(self.root, self._context_ref)
            prepared = prepare_consumer_domain(self.root, self._consumer_domain_path, read_context=context)
            value = query_consumer_domain(prepared, context)
            if value.get('authority_sha') != target[2] or value.get('currentness_scope') != 'current-consumer-domain':
                raise ValueError('consumer proof does not match this Graph source')
        except (OSError, ValueError, KeyError, TypeError, RecursionError):
            with self._lock:
                if self._consumer_token is token:
                    self._consumer_retry_at = time.monotonic() + 30.0
            return
        with self._lock:
            if self._consumer_token is not token:
                return
            if self._closed or self._view['status'] != 'ready':
                self._consumer_retry_at = 0.0
                return
            self._prepared_consumer, self._consumer_target, self._consumer_view = prepared, target, value
            self._next_read = 0.0
            self._read_revision += 1
            self._proof_notice_revision += 1

    def prepare_plan_proofs(self, target):
        """Called only by the existing Graph background, never snapshot/HTTP.

        New deliveries/feedback reuse the same proof. Only a new graph source or
        completed binding requires Git; failed preparation uses a bounded retry.
        No reader lock is held during Git or capability/source revalidation.
        """
        if target is None:
            return
        from project_orrery_core.local_operation_adapter import resume_local_context
        from project_orrery_core.operation_consumer_sources import prepare_binding_plans, query_binding_plans

        # Reuse the reader's existing five-second budget, including cold cache hits.
        self.snapshot(target)
        with self._lock:
            if self._view['status'] != 'ready':
                return
            bindings = _fingerprint([e for e in self._events if e['kind'] == 'bind'])
            attempt = (target, bindings)
            if attempt == self._proof_attempt and time.monotonic() < self._proof_retry_at:
                return
            self._proof_attempt = attempt
            token = self._proof_attempt_token = object()
            self._proof_retry_at = float('inf')
        try:
            context = self._proof_context()
            prepared = prepare_binding_plans(self.root, read_context=context)
            proof = query_binding_plans(prepared, context)
            if proof['status'] != 'ready' or not proof.get('authority_sha'):
                raise ValueError('current binding proof unavailable')
        except (OSError, ValueError, KeyError, TypeError, RecursionError):
            with self._lock:
                if self._proof_attempt_token is token:
                    self._proof_retry_at = time.monotonic() + 30.0
            return
        with self._lock:
            # Preparation is outside the lock. A superseded attempt must not
            # overwrite either the newer proof or its successful retry budget.
            # Unique tokens also distinguish A -> B -> A from the original A.
            if self._proof_attempt_token is not token:
                return
            if self._closed or self._view['status'] != 'ready':
                self._proof_retry_at = 0.0
                return
            self._prepared_plans, self._proof_target = prepared, target
            self._proof_view = self._plan_proof_view(proof, target)
            self._next_read = 0.0
            self._read_revision += 1
            self._proof_notice_revision += 1

    def _read(self):
        from project_orrery_core.local_operation_adapter import resume_local_context
        from project_orrery_core.operation_context import OperationError, require_context
        from project_orrery_core.task_operations import query_operations

        try:
            context = resume_local_context(self.root, self._context_ref)
            state = require_context(context)
            if (state["record"].get("mode") != "read" or state["record"].get("adapter") != "local"
                    or state["host"].root != self.root or state["host"].common != self.common):
                raise OperationError("read context identity mismatch")
            reset = False
            try:
                result = query_operations(context, cursor=self._cursor)
            except OperationError as error:
                if self._cursor is None or "cursor" not in str(error):
                    raise
                # One same-context full read; a changed/lost accepted prefix is not recovery.
                result = query_operations(context)
                reset = True
            if (result.get("context_mode") != "read" or result.get("source") != "local-controlled-adapter"
                    or result.get("execution_capability") is not False
                    or result.get("source_write_authority") != "not-granted"
                    or result.get("writes_performed") is not False):
                raise OperationError("unexpected read contract")
            completed = result["cursor"]["revision"]
            incoming = [e for e in result["events"] if e["revision"] <= completed]
            if reset:
                if incoming[:len(self._events)] != self._events:
                    raise OperationError("completed prefix changed")
                events = incoming
            else:
                events = self._events + incoming
            if (len(events) != completed or len(events) > 256
                    or any(e["revision"] != i + 1 for i, e in enumerate(events))):
                raise OperationError("incomplete receipt prefix")
            view = copy.deepcopy(result)
            # Locator stays inside the service, not in browser/source disclosures.
            view["events"] = [{k: copy.deepcopy(v) for k, v in e.items() if k != "context_ref"}
                              for e in events]
            view["status"] = "ready"
            if len(json.dumps(view, ensure_ascii=False).encode()) > 2 * 1024 * 1024:
                raise OperationError("operation projection size limit")
            self._cursor, self._events = copy.deepcopy(result["cursor"]), events
            self._last = view
            self._view = view
            if self._prepared_plans is not None:
                from project_orrery_core.operation_consumer_sources import query_binding_plans
                self._proof_view = self._plan_proof_view(query_binding_plans(self._prepared_plans, context), self._proof_target)
                if self._proof_view['status'] != 'ready':
                    self._proof_retry_at = min(self._proof_retry_at, time.monotonic() + 30.0)
            if self._prepared_consumer is not None:
                from project_orrery_core.operation_consumer_sources import query_consumer_domain
                self._consumer_view = query_consumer_domain(self._prepared_consumer, context)
                if self._consumer_view.get('currentness_scope') != 'current-consumer-domain':
                    self._consumer_retry_at = min(self._consumer_retry_at, time.monotonic() + 30.0)
        except (OSError, ValueError, KeyError, TypeError):
            self._view = copy.deepcopy(self._last) if self._last is not None else self._empty("unavailable")
            self._view["status"] = "stale" if self._last is not None else "unavailable"
            self._view["reason"] = "read-context-or-source-unavailable"


def _plan_version_matches(source, record, snapshot):
    if 'bound_plan_proofs' not in snapshot and source.get('sha') == record['authority_sha']:
        return True  # Legacy exact-source projection without a live proof target.
    proofs = snapshot.get('bound_plan_proofs') or {}
    proof = proofs.get('bindings', {}).get(record['binding_ref']) or {}
    cached_version = proofs.get('graph_authority_sha', proofs.get('authority_sha'))
    cross_version = source.get('sha') != proofs.get('authority_sha')
    return bool(proofs.get('evidence_kind') == 'bound-plan-content-consistency'
                and proofs.get('status') == 'ready' and source.get('status') == 'available'
                and proof.get('status') == 'matched'
                and proof.get('authority_sha') == record['authority_sha']
                and proof.get('current_sha') == proofs.get('authority_sha') and proofs.get('authority_sha')
                and source.get('sha') == cached_version and cached_version
                and (not cross_version or proof.get('bound_blob')
                     and proof.get('bound_blob') == proof.get('current_blob'))
                and proof.get('sha256') == source.get('sha256') and source.get('sha256')
                and proof.get('plan_path') == source.get('path')
                and proof.get('anchor') == source.get('anchor'))


def _recorded_progress(record, history):
    """Describe receipt-backed history, never infer runtime or integration."""
    delivery = record.get("delivery")
    coverage = delivery.get("coverage", []) if delivery else []
    acceptance = record.get("acceptance", [])
    # Count exact delivery/version/scope tuples, not just positive feedback rows.
    decisions = []
    for item in coverage:
        matches = [a["decision"] for a in acceptance if a.get("coverage") == item]
        decisions.append(matches[0] if len(matches) == 1 else "unverified")
    accepted = decisions.count("accepted")
    complete = bool(delivery and delivery.get("completeness") == "complete" and coverage
                    and not delivery.get("remaining_scope"))
    full_acceptance = complete and accepted == len(coverage)
    delivery_state = "delivered" if complete else "partial" if delivery else "unknown"
    delivery_label = {"delivered": "已交付", "partial": "部分交付", "unknown": "交付未记录"}[delivery_state]
    acceptance_state, acceptance_label = "unknown", "验收未核实"
    if "conflicted" in decisions:
        acceptance_state, acceptance_label = "conflicted", "验收冲突"
    elif "rejected" in decisions:
        acceptance_state, acceptance_label = "rejected", "验收未通过"
    elif "changes-requested" in decisions:
        acceptance_state, acceptance_label = "rework-requested", "待返工"
    elif full_acceptance:
        acceptance_state, acceptance_label = "accepted", "已验收"
    elif accepted:
        acceptance_state, acceptance_label = "partial", "部分验收"
    reopened = bool(history and history[-1]["kind"] == "reopened" and not record.get("closed"))
    closure = "closed" if record.get("closed") else "reopened" if reopened else "open"
    closure_label = {"closed": "已收尾", "reopened": "已重开", "open": "未收尾"}[closure]
    status = delivery_label + " · " + acceptance_label
    visual = "accepted" if full_acceptance else "ready" if complete else "recorded" if delivery else "unknown"
    if acceptance_state in ("rejected", "rework-requested", "conflicted"):
        visual = "unknown" if acceptance_state == "conflicted" else "rejected"
    if closure != "open":
        status = closure_label
        if reopened:
            visual = "review"
    return {"basis": "completed-operation-receipts", "delivery": delivery_state,
            "acceptance": acceptance_state, "closure": closure,
            "accepted_scope_count": accepted, "delivery_scope_count": len(coverage),
            "axes": {"delivery": delivery_label, "acceptance": acceptance_label, "closure": closure_label},
            "status": "记录：" + status, "visual": visual}


def _explicit_scope_labels(markdown, *, include_ambiguous=False):
    """Only literal token-to-description mappings, never translate an opaque ID."""
    result = {}
    patterns = [r'(?<![A-Za-z0-9._-])(scope-[A-Za-z0-9._-]+)[（(]([^）)\n]{1,100})[）)]',
                r'(?<![A-Za-z0-9._-])(scope-[A-Za-z0-9._-]+)，对应[0-9a-f]{7,64}的([^。\n]{1,100})']
    for pattern in patterns:
        for token, label in re.findall(pattern, markdown):
            if token in result and result[token] != label:
                result[token] = None
            else:
                result[token] = label
    # Merging callers must retain the None tombstone: another document cannot
    # turn an explicitly conflicting name into an unambiguous mapping.
    return result if include_ambiguous else {k: v for k, v in result.items() if v is not None}


def _package_scope_body(markdown, package_id):
    """Only an explicitly identified Package block owns its local scope tokens."""
    if not isinstance(package_id, str) or not re.fullmatch(r'[A-Za-z0-9._-]+', package_id):
        return None
    text = re.sub(r'(?ms)^```[^\n]*\n.*?^```[^\n]*$', '', markdown.replace('\r\n', '\n'))
    escaped = re.escape(package_id)
    if len(re.findall(r'^<a id="package-' + escaped + r'"></a>[ \t]*$', text, re.M)) != 1:
        return None
    blocks = re.findall(r'^<a id="package-' + escaped + r'"></a>[ \t]*\n[ \t]*'
                        r'### Package ' + escaped + r'(?::[^\n]*)?\n(.*?)'
                        r'(?=^<a id="package-|^#{1,3} |\Z)', text, re.M | re.S)
    if len(blocks) != 1 or re.findall(r'^Package ID: ([^\n]+)$', blocks[0], re.M) != [package_id]:
        return None
    return blocks[0]


def prepare_delivery_scope_labels(root, projection):
    """Background-only, exact committed Plan reads using the existing 8-doc budget."""
    from project_orrery_core.planning_context import PlanDocumentReader, normalize_plan_path
    reader = PlanDocumentReader(Path(root))
    context = projection.get('planning_context') or {}
    for source in (context.get('planning') or {}).get('plan_purposes', []):
        source.pop('scope_labels', None)
        if source.get('status') != 'available':
            continue
        try:
            doc = reader.document(source['sha'], source['path'])
            if doc['sha256'] != source.get('sha256'):
                continue
            package_id = source.get('package_id')
            if source.get('anchor') != 'package-' + str(package_id):
                continue
            body = _package_scope_body(doc['markdown'], package_id)
            if body is None:
                continue
            documents = [(doc, body)]
            # One hop, only a local Plan link on a line explicitly naming scopes.
            for line in body.splitlines():
                if not re.search(r'(?<![A-Za-z0-9._-])scope-[A-Za-z0-9._-]+', line):
                    continue
                for path, anchor in re.findall(r'\]\(([^)#]+\.md)(?:#([^)]*))?\)', line):
                    if ':' in path or path.startswith(('/', '\\')):
                        continue
                    if anchor and anchor != source['anchor']:
                        continue
                    target = normalize_plan_path(posixpath.normpath(posixpath.join(posixpath.dirname(source['path']), path)))
                    if target.startswith('docs/implementation/plans/'):
                        try:
                            linked = reader.document(source['sha'], target)
                            linked_body = _package_scope_body(linked['markdown'], package_id)
                            if linked_body is not None:
                                documents.append((linked, linked_body))
                        except (OSError, ValueError):
                            pass
            labels = {}
            ambiguous = set()
            for document, package_body in documents:
                for token, label in _explicit_scope_labels(package_body, include_ambiguous=True).items():
                    if label is None:
                        ambiguous.add(token)
                        continue
                    if token in labels and labels[token]['label'] != label:
                        ambiguous.add(token)
                    labels[token] = {'label': label, 'path': document['path'],
                                     'sha': source['sha'], 'sha256': document['sha256']}
            source['scope_labels'] = {k: v for k, v in labels.items() if k not in ambiguous}
        except (OSError, ValueError, KeyError, TypeError):
            continue


def _delivery_summary(work, record, eligible):
    if not eligible:
        return {'available': False, 'delivered': [], 'remaining': [], 'note': '交付来源待核对，不能判断已交或剩余范围。'}
    delivery = record.get('delivery') or {}
    labels = work.get('plan_source', {}).get('scope_labels', {})
    def describe(token):
        mapped = labels.get(token, {})
        return {'scope_ref': token, 'label': mapped.get('label'), 'source': copy.deepcopy(mapped)}
    return {'available': bool(delivery),
            'delivered': [describe(row['scope_ref']) for row in delivery.get('coverage', [])],
            'remaining': [describe(token) for token in delivery.get('remaining_scope', [])],
            'note': ('范围名称未提供时仅显示数量；精确范围引用保留在技术详情。' if delivery
                     else '尚无正式分范围交付记录；已有观察见技术详情。')}


def _consumer_visibility(work, node, snapshot):
    """A display permission, not a close operation or deletion of graph history."""
    domain = snapshot.get('consumer_domain') or {}
    result = {'can_collapse': False, 'consumer_status': 'unknown',
              'reason': 'consumer-domain-unverified', 'history_preserved': True,
              'domain_id': domain.get('domain_id'), 'domain_revision': domain.get('revision'),
              'source_fingerprint': domain.get('source_fingerprint'),
              'authority_sha': domain.get('authority_sha'), 'cursor': copy.deepcopy(domain.get('cursor'))}
    declaration = work.get('source', {}).get('declaration') or {}
    source = work.get('plan_source') or {}
    versions = domain.get('source_versions') or {}
    if (snapshot.get('status') != 'ready' or domain.get('completeness') != 'complete'
            or domain.get('currentness_scope') != 'current-consumer-domain'
            or domain.get('cursor') is None or domain['cursor'] != snapshot.get('cursor')
            or snapshot.get('pending_operations')
            or source.get('sha') != domain.get('authority_sha')
            or declaration.get('sha') != domain.get('authority_sha')
            or not declaration.get('blob')
            or versions.get(declaration.get('path'), {}).get('blob') != declaration['blob']
            or work.get('source', {}).get('revision') != domain.get('registry_revision')):
        return result
    rows = [p for p in domain.get('packages', [])
            if (p.get('plan_id'), p.get('package_id')) == (work['plan_id'], work['package_id'])]
    if len(rows) != 1:
        return result
    result['consumer_status'] = rows[0]['consumer_status']
    result['reason'] = 'consumer-still-needed' if rows[0]['consumer_status'] == 'present' else 'producer-close-unverified'
    entries = node.get('operation_records') or []
    if len(entries) != 1 or not node.get('operation_progress', {}).get('eligible'):
        return result
    record, binding = entries[0]['record'], entries[0].get('binding') or {}
    proof = (domain.get('binding_plan_versions') or {}).get(record['binding_ref']) or {}
    plan_version = versions.get(binding.get('plan_path')) or {}
    closure = rows[0].get('current_closure') or {}
    # Core's same-cursor closure result is shared with consumer evaluation;
    # Graph must not independently reinterpret acceptance or stop reasons.
    if (rows[0]['consumer_status'] == 'none' and closure.get('status') == 'closed'
            and proof.get('anchor_valid') is True and proof.get('blob')
            and proof['blob'] == plan_version.get('blob')
            and proof.get('authority_sha') == record['authority_sha']
            and proof.get('anchor') == source.get('anchor')
            and proof.get('plan_path') == source.get('path')):
        result.update(can_collapse=True, reason='complete-close-and-no-consumers')
    return result


def retain_uncovered_native_consumers(nodes, work_items, snapshot, projection):
    """Veto local-domain folding when an active native dependency is not covered.

    This cannot establish none or close a consumer. Native edges identify hosts,
    so only unique package mappings and an exact stage/input match cover them.
    """
    domain = snapshot.get('consumer_domain') or {}
    sources = domain.get('source_versions') or {}
    documents = (projection.get('planning_context') or {}).get('planning', {}).get('package_inputs', [])
    by_task = {}
    for work in work_items:
        for task_id in work.get('task_ids', []):
            by_task.setdefault(task_id, []).append(work)
    for edge in projection.get('edges', []):
        # Missing freshness/confirmation does not erase an active demand clue.
        # Conversely, exact current domain coverage need not inherit old native
        # metadata: this guard can only veto, never establish consumer presence.
        if edge.get('relation_type') != 'depends_on' or edge.get('lifecycle') != 'active':
            continue
        producers = by_task.get(edge['target_workstream_id'], [])
        consumers = by_task.get(edge['source_workstream_id'], [])
        for producer in producers:
            visibility = producer.get('operation_visibility') or {}
            if not visibility.get('can_collapse'):
                continue
            covered = False
            if len(producers) == len(consumers) == 1 and producer['plan_id'] == consumers[0]['plan_id']:
                consumer = consumers[0]
                domain_rows = [r for r in domain.get('packages', []) if
                               (r['plan_id'], r['package_id']) == (producer['plan_id'], producer['package_id'])]
                known_inputs = domain_rows[0].get('consumers', []) if len(domain_rows) == 1 else []
                for document in documents:
                    source = document.get('source') or {}
                    if (document.get('plan_id') != producer['plan_id']
                            or document.get('registry_revision') != domain.get('registry_revision')
                            or source.get('sha') != domain.get('authority_sha') or not source.get('blob')
                            or sources.get(source.get('path'), {}).get('blob') != source['blob']):
                        continue
                    covered = covered or any(group['consumer_package_id'] == consumer['package_id']
                        and group['stage'] == edge.get('required_for') and any(
                            item['producer_package_id'] == producer['package_id'] and any(
                                row['input_id'] == item['input_id'] and row['consumer_package_id'] == consumer['package_id']
                                and row['producer_package_id'] == producer['package_id'] for row in known_inputs)
                            for item in group['inputs']) for group in document['groups'])
            if not covered:
                updated = {**visibility, 'can_collapse': False, 'consumer_status': 'unknown',
                           'reason': 'native-consumer-outside-verified-inputs',
                           'uncovered_relation_ids': [edge['relation_id']]}
                producer['operation_visibility'] = copy.deepcopy(updated)
                node = nodes.get(producer['id'])
                if node is not None:
                    node['operation_visibility'] = copy.deepcopy(updated)
                    node['operation_anchor'] = 'unknown'


def _equivalent_delivery(work, record, snapshot):
    """Only consume the live Core proof; no exact-SHA or caller-equality shortcut."""
    proofs = snapshot.get('bound_plan_proofs') or {}
    proof = proofs.get('bindings', {}).get(record['binding_ref']) or {}
    equivalent = proof.get('delivery_equivalence') or {}
    source = work.get('source') or {}
    declaration = source.get('declaration') or {}
    package = source.get('package') or {}
    return bool(record.get('delivery') and _plan_version_matches(work.get('plan_source') or {}, record, snapshot)
        and equivalent.get('status') == 'matched' and equivalent.get('basis') == 'unchanged-package-delivery-only'
        and equivalent.get('bound_registry_revision') == record['registry_revision']
        and equivalent.get('registry_revision') == source.get('revision')
        and equivalent.get('registry_path') == declaration.get('path') and declaration.get('path')
        and equivalent.get('registry_sha256') == declaration.get('sha256') and declaration.get('sha256')
        and declaration.get('sha') == proofs.get('graph_authority_sha', proofs.get('authority_sha'))
        and equivalent.get('package') == package and package
        and package.get('package_id') == record.get('package_id')
        and package.get('task_ids') == work.get('task_ids')
        and package.get('depends_on') == work.get('depends_on')
        and package.get('scope_ref') == work.get('scope_ref'))


def _binding_role(work, record, binding, snapshot):
    """Classify verified receipt bindings, never rank them by time or Scope.

    A lower registry revision retains its historical identity. Only a live Core
    equivalence proof adds delivery-display eligibility, never current authority.
    A current revision still needs the current content check; unknown/future
    records cannot be silently discarded as history.
    """
    if not work or work.get('operation_only') or not binding or snapshot.get('status') != 'ready':
        return 'unverified'
    source = work.get('plan_source') or {}
    revision = work.get('source', {}).get('revision')
    bound_revision = record.get('registry_revision')
    if (type(revision) is not int or revision < 1 or type(bound_revision) is not int or bound_revision < 1
            or source.get('status') != 'available' or not source.get('sha')
            or not source.get('path') or source['path'] != binding.get('plan_path')
            or not source.get('anchor') or source['anchor'] != binding.get('anchor')
            or record.get('workstream_id') not in work.get('task_ids', [])):
        return 'unverified'
    if bound_revision < revision:
        return 'equivalent-delivery' if _equivalent_delivery(work, record, snapshot) else 'historical'
    if bound_revision == revision and _plan_version_matches(source, record, snapshot):
        return 'current'
    return 'unverified'


def attach_operation_records(nodes, work_items, snapshot):
    """Associate exact package bindings, keeping historical and authored axes apart."""
    from project_orrery_core.task_operations import binding_reference

    index = {(w["plan_id"], w["package_id"]): w for w in work_items}
    associations = []
    groups = {}
    for record in snapshot.get("packages", []):
        key = (record["plan_id"], record["package_id"])
        binding = next((e["payload"] for e in snapshot.get("events", [])
                        if e["kind"] == "bind" and e["workstream_id"] == record["workstream_id"]
                        and (e["payload"]["plan_id"], e["payload"]["package_id"]) == key
                        and e["payload"]["authority_sha"] == record["authority_sha"]
                        and e["payload"]["registry_revision"] == record["registry_revision"]
                        and binding_reference(e["workstream_id"], e["payload"]) == record["binding_ref"]), None)
        role = _binding_role(index.get(key), record, binding, snapshot)
        associations.append((record, binding, role))
        groups.setdefault(key, []).append((record, role))
    selected = {}
    for key, group in groups.items():
        current = [record for record, role in group if role == 'current']
        if len(current) == 1 and all(role != 'unverified' for _, role in group):
            selected[key] = current[0]
        elif not current and all(role != 'unverified' for _, role in group):
            equivalent = [record for record, role in group if role == 'equivalent-delivery']
            if len(equivalent) == 1:
                selected[key] = equivalent[0]
    for record, binding, role in associations:
        key = (record["plan_id"], record["package_id"])
        identity = "planned:" + key[0] + ":" + key[1]
        work = index.get(key)
        events = [e for e in snapshot.get("events", []) if e.get("binding_ref") == record["binding_ref"]]
        refs = {e["operation_id"] for e in events}
        history = [h for h in snapshot.get("history", []) if h.get("operation_ref") in refs]
        progress = _recorded_progress(record, history)
        if work is None:
            # Retain packages that left the current registry. Never invent a task mapping.
            work = {"id": identity, "plan_id": key[0], "package_id": key[1], "label": key[1],
                    "display_ids": [identity], "task_ids": [], "depends_on": [],
                    "scope_ref": binding.get("plan_path", "") if binding else "",
                    "purpose": record["purpose"], "purpose_basis": "operation-history",
                    "status": "仅有历史操作记录", "source": {}, "operation_only": True}
            work_items.append(work)
            index[key] = work
            nodes[identity] = {"id": identity, "code": key[1], "title": key[1], "module": "unassigned",
                               "additional": [], "status": work["status"], "visual": "history",
                               "current": False, "historical": True, "auxiliary": False,
                               "planned_work": True, "work_items": [identity], "source": {},
                               "observations": {}, "execution_task_ids": []}
        conflicts = []
        source_differences = []
        if progress["acceptance"] == "conflicted":
            conflicts.append("formal-acceptance-conflict")
        if key not in selected and len(groups[key]) > 1:
            conflicts.append("multiple-operation-bindings")
        if not binding:
            conflicts.append("binding-version-unavailable")
        if role == 'unverified':
            conflicts.append("current-package-binding-version-mismatch")
        if not work.get("operation_only") and role != 'historical':
            if work.get("progress") and work["progress"].get("status") != "recorded":
                conflicts.append("author-progress-source-unresolved")
            observation = work.get("progress", {}).get("observation") or {}
            delivery = record.get("delivery")
            observed_delivery = observation.get("delivery_state")
            if delivery and observed_delivery not in (None, "unknown"):
                formal = "delivered" if delivery["completeness"] == "complete" else "partial"
                if formal != observed_delivery:
                    conflicts.append("author-delivery-observation-differs")
                    source_differences.append({"kind": "author-delivery-observation-differs",
                        "author_progress": copy.deepcopy(work.get("progress")),
                        "formal_binding_ref": record["binding_ref"], "formal_delivery": copy.deepcopy(delivery)})
            authored = observation.get("acceptance_state")
            # No feedback is absence of evidence, not a rejection of an authored
            # observation. Conversely an explicit contradictory decision is a conflict.
            if authored == "accepted" and progress["acceptance"] in ("rejected", "rework-requested", "conflicted"):
                conflicts.append("author-acceptance-observation-differs")
            elif progress["acceptance"] == "accepted" and authored == "rework-requested":
                conflicts.append("author-acceptance-observation-differs")
        # A verified current delivery supersedes the authored delivery observation,
        # not its evidence, nor any acceptance, trust or binding rejection gate.
        current_ready = (selected.get(key) is record and role in ('current', 'equivalent-delivery')
                         and snapshot.get('status') == 'ready' and snapshot.get('fresh') is not False)
        if role == 'equivalent-delivery' and progress['acceptance'] in ('rejected', 'rework-requested', 'conflicted'):
            conflicts.append('historical-delivery-has-negative-feedback')
        blocking_conflicts = [reason for reason in conflicts
                              if not (current_ready and reason == 'author-delivery-observation-differs')]
        entry = {"record": copy.deepcopy(record), "binding": copy.deepcopy(binding),
                 "binding_role": role,
                 "progress": copy.deepcopy(progress),
                 "binding_status": "available" if binding is not None else "unavailable",
                 "events": copy.deepcopy(events), "history": copy.deepcopy(history), "conflicts": conflicts,
                 "blocking_conflicts": blocking_conflicts, "source_differences": source_differences,
                 **{k: snapshot.get(k) for k in ("status", "currentness_scope", "source_write_authority",
                                                "relation_scope", "authority_currentness", "cursor")}}
        node = nodes[identity]
        node.setdefault("operation_records", []).append(entry)
        # History remains attached in either input order, but only the uniquely
        # evidenced current binding can supply the current card summary.
        if key in selected and selected[key] is not record:
            continue
        # Preserve both source dimensions. Never change identity, current,
        # runtime_status, integration axes, or consumer/folding decisions.
        if "authored_display" not in node:
            node["authored_display"] = {k: copy.deepcopy(node.get(k)) for k in
                                       ("status", "visual", "current_note", "axes")}
            work["authored_display"] = {k: copy.deepcopy(work.get(k)) for k in
                                       ("status", "visual", "current_note", "axes")}
        progress["eligible"] = current_ready and not blocking_conflicts and not work.get("operation_only")
        if role == 'equivalent-delivery' and key in selected and selected[key] is record:
            eligible = progress['eligible']
            # Keep original acceptance/close above, solely in the historical entry.
            progress = _recorded_progress({**record, 'acceptance': [], 'closed': False}, [])
            progress.update(eligible=eligible, basis='unchanged-package-delivery-only', closure='unknown',
                            source_registry_revision=record['registry_revision'],
                            current_registry_revision=work['source']['revision'])
            progress['axes']['delivery'] += '（沿用登记 v' + str(record['registry_revision']) + '）'
            progress['axes']['acceptance'] = '当前验收未核实；原版本验收仅保留历史'
            progress['axes']['closure'] = '当前收尾未核实'
            progress['status'] = '记录：' + progress['axes']['delivery'] + ' · 当前验收未核实'
        if key not in selected:
            # An unknown group has no last-record-wins summary, even when every
            # available binding is old. Preserve per-version progress above.
            progress = {"eligible": False, "basis": "current-operation-binding-unavailable",
                        "delivery": "unknown", "acceptance": "unknown", "closure": "unknown",
                        "axes": {"binding": "当前绑定未唯一核实，历史版本保留"},
                        "status": "记录：待核对", "visual": "unknown"}
        node["operation_progress"] = copy.deepcopy(progress)
        work["operation_progress"] = copy.deepcopy(progress)
        node['delivery_summary'] = _delivery_summary(work, record, progress['eligible'])
        work['delivery_summary'] = copy.deepcopy(node['delivery_summary'])
        # A bounded grant cannot prove absence of consumers. Keep all existing anchors.
        node["operation_anchor"] = "unknown"
        if key not in selected:
            node["current_note"] = ("正式操作来源已过期；保留上次可读记录。" if snapshot.get("status") != "ready"
                                    else "当前绑定未唯一核实；详情保留全部历史版本与证据。")
        elif conflicts:
            node["current_note"] = "正式历史记录与当前作者来源存在差异，详情保留双方版本。"
        elif snapshot.get("status") != "ready":
            node["current_note"] = "正式操作来源已过期；保留上次可读记录。"
        elif record["closed"]:
            node["current_note"] = "历史记录已收尾；当前消费者待核对，保留锚点。"
        elif history and history[-1]["kind"] == "reopened":
            node["current_note"] = "历史记录已重开；当前执行状态仍按原来源展示。"
        else:
            node["current_note"] = "已有正式交付或反馈记录，具体版本与范围见详情。"
        if progress["eligible"]:
            node.update(status=progress["status"], visual=progress["visual"],
                        current_note="记录中：" + " · ".join(progress["axes"].values()))
            if source_differences:
                node['current_note'] += "；交付采用正式记录，作者交付观察差异保留在详情。"
        elif not work.get("operation_only"):
            node.update(status="记录：待核对", visual="unknown")
        work.update({k: node[k] for k in ("status", "visual", "current_note")})
    for work in work_items:
        node = nodes.get(work['id'])
        if node is None:
            continue
        visibility = _consumer_visibility(work, node, snapshot)
        node['operation_visibility'] = copy.deepcopy(visibility)
        work['operation_visibility'] = copy.deepcopy(visibility)
        node['operation_anchor'] = visibility['consumer_status']
