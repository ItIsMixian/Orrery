"""Preview-aligned, read-only workgraph. No source writers or execution controls."""
from __future__ import annotations

import copy
import json
import re
from typing import Any, Mapping
from .unified_observatory import render_source_notice

MODULES = {
    "authority-meta-model": ("AUTH", "权威与契约"),
    "documentation-system": ("DOC", "文档与观测台"),
    "multi-worktree-collaboration": ("COL", "协作"),
    "project-structure": ("PRJ", "项目结构"),
    "release-and-toolchain": ("REL", "发布与工具链"),
    "test-coverage": ("VAL", "验证与测试"),
    "context-routing-research": ("CTX", "上下文研究"),
}
DELIVERY_LABELS = {"not-started": "尚未开始", "partial": "部分交付", "delivered": "已交付", "unknown": "交付待核对"}
INTEGRATION_LABELS = {"not-integrated": "尚未整合", "partial": "部分本地整合", "integrated": "已本地整合", "not-applicable": "无需代码整合", "unknown": "整合待核对"}
ACCEPTANCE_LABELS = {"not-requested": "尚未提请验收", "pending": "验收安排待核对", "rework-requested": "体验未通过 · 待返工", "accepted": "已有接受记录", "unknown": "验收待核对"}


def _progress_display(progress: Mapping[str, Any]) -> dict[str, Any]:
    row = progress.get("observation")
    if progress.get("status") != "recorded" or not row:
        return {"status": "进度来源待核对", "visual": "unknown", "current_note": "存在版本不符或冲突；已知观察保留在详情中。"}
    delivery, acceptance = row["delivery_state"], row["acceptance_state"]
    status = DELIVERY_LABELS[delivery]
    visual = {"not-started": "planned", "partial": "recorded", "delivered": "ready", "unknown": "unknown"}[delivery]
    if acceptance == "rework-requested":
        status += " · 待返工"  # Rejected scope is not a failed task or a withdrawn delivery.
        visual = "rejected"
    elif acceptance == "accepted" and delivery == "delivered":
        status = "已验收"
        visual = "accepted"
    elif delivery == "delivered" and acceptance == "pending":
        status += " · 验收安排待核对"
        visual = "delivered"
    return {"status": status, "visual": visual, "current_note": row["current_note"], "purpose": row.get("purpose"),
            "axes": {"delivery": DELIVERY_LABELS[delivery], "integration": INTEGRATION_LABELS[row["integration_state"]],
                     "acceptance": ACCEPTANCE_LABELS[acceptance]},
            "module": row["primary_subsystem_id"] or "unassigned", "additional": list(row["affected_subsystem_ids"])}


def _condition_readiness(item: Mapping[str, Any]) -> str:
    """Stage observation, never an execution grant; unknown is not waiting."""
    if item.get("confirmation", {}).get("effective_status") != "confirmed":
        return "unknown"
    return {"satisfied": "ready", "unsatisfied": "waiting"}.get(item.get("state"), "unknown")


def _runtime_observation(node):
    raw = node.get('source', {})
    unknown = {'reliable': False, 'label': '运行待核对', 'visual': 'unknown',
               'reason': '缺少当前执行观察，不能据交付记录判断正在执行。'}
    if (node.get('historical') or not node.get('current') or raw.get('session_state') != 'current'
            or raw.get('evidence_freshness') != 'current' or raw.get('scope_status') != 'current'
            or node.get('observations', {}).get('source_conflicts')):
        reasons = []
        if node.get('observations', {}).get('source_conflicts'):
            reasons.append('执行观察存在冲突')
        for field, label in (('session_state', '会话'), ('evidence_freshness', '证据'), ('scope_status', '范围')):
            if raw.get(field) != 'current':
                reasons.append(label + '未核实为当前')
        return {**unknown, 'reason': '；'.join(reasons) or unknown['reason']}
    phase, runtime = raw.get('lifecycle_phase'), raw.get('runtime_condition')
    labels = {'paused': ('已暂停', 'paused'), 'blocked-by-conflict': ('受阻', 'waiting'),
              'waiting-for-user': ('等待人工输入', 'waiting'), 'failed': ('执行异常', 'waiting'),
              'offline': ('当前离线', 'paused'), 'idle': ('当前未在执行', 'paused')}
    if runtime == 'active':
        labels['active'] = {'implementing': ('正在实现', 'running'),
                            'investigating': ('正在调查', 'running'),
                            'validating': ('正在验证', 'running'),
                            'review-ready': ('等待技术审阅', 'review-wait'),
                            'created': ('尚未开始', 'planned')}.get(phase, ('运行待核对', 'unknown'))
    if runtime not in labels or labels[runtime][1] == 'unknown':
        return unknown
    label, visual = labels[runtime]
    reasons = {'blocked-by-conflict': '当前执行记录明确受冲突阻塞。',
               'waiting-for-user': '当前执行记录明确等待人工输入，不等于已提请验收。',
               'failed': '当前执行记录为异常，需处理后继续。',
               'paused': '执行者已暂停当前工作。', 'idle': '执行者当前空闲，不能视为持续执行。',
               'offline': '执行者当前离线。'}
    return {'reliable': True, 'label': label, 'visual': visual,
            'reason': reasons.get(runtime, '当前执行阶段：' + label + '。')}


def _acceptance_display(node, work):
    """Use current receipt decisions, or explicit version-bound author observations.

    Delivery and technical review are never acceptance requests. In particular,
    an equivalent old delivery cannot carry its old acceptance into this version.
    """
    formal = node.get('operation_progress')
    if formal is not None:
        if not formal.get('eligible'):
            return {'state': 'unknown', 'label': '当前验收来源未核实'}
        if formal.get('closure') == 'reopened':
            return {'state': 'unknown', 'label': '已重开；先前验收不代表本轮工作已验收'}
        state = formal.get('acceptance', 'unknown')
        if formal.get('responsibility_display') and formal.get('basis') != 'unchanged-package-delivery-only':
            return copy.deepcopy(formal['responsibility_display'])
        if state != 'unknown' or formal.get('basis') == 'unchanged-package-delivery-only':
            return {'state': state, 'label': formal.get('axes', {}).get('acceptance', '验收待核对')}
    progress = (work or {}).get('progress') or {}
    row = progress.get('observation') or {}
    if progress.get('status') == 'recorded' and row:
        if formal is not None:
            # An author observation must refer to the same current receipt version.
            matches = [e for e in node.get('operation_records', []) if e.get('binding_role') == 'current']
            if len(matches) != 1 or not row.get('candidate_oid') or row['candidate_oid'] != (
                    (matches[0].get('record', {}).get('delivery') or {}).get('head_oid')):
                return {'state': 'unknown', 'label': '作者验收观察与当前交付版本尚未对应'}
        state = row.get('acceptance_state', 'unknown')
        if state == 'pending':
            # v1 has no requester, responsible party, request or coverage binding.
            # Neither its candidate hash nor its free-form note supplies these.
            return {'state': 'arrangement-unknown', 'label': '验收安排待核对',
                    'basis': 'author-recorded', 'candidate_oid': row.get('candidate_oid'),
                    'reason': '作者记录仅标记 pending；缺少当前验收请求、责任与范围依据，不代表等待你验收。'}
        if state == 'accepted' and not row.get('candidate_oid'):
            return {'state': 'unknown', 'label': '接受观察缺少对应候选版本'}
        if state == 'accepted' and row.get('delivery_state') != 'delivered':
            return {'state': 'partial', 'label': '已有范围接受记录，非整包验收'}
        return {'state': state, 'label': ACCEPTANCE_LABELS.get(state, '验收待核对'),
                'basis': 'author-recorded', 'candidate_oid': row.get('candidate_oid')}
    return {'state': 'unknown', 'label': '验收待核对'}


def apply_runtime_display(nodes, work_items):
    """Compose independent display axes without changing runtime or delivery facts."""
    observations = {key: _runtime_observation(node) for key, node in nodes.items() if not node.get('planned_work')}
    work_by_id = {work['id']: work for work in work_items}
    for key, node in nodes.items():
        if node.get('historical'):
            continue
        runtime = observations.get(key, {'reliable': False, 'label': '运行待核对', 'visual': 'unknown',
                                        'reason': '尚无可核实的包级执行观察。'})
        if node.get('planned_work'):
            hosts = node.get('execution_task_ids', [])
            # Shared actor activity alone cannot identify which package it is doing.
            if len(hosts) == 1 and len(nodes[hosts[0]].get('hosted_work_items', [])) == 1:
                runtime = observations[hosts[0]]
            elif hosts:
                runtime = {**runtime, 'reason': '关联执行者承接多个工作包，当前包运行状态待核对。'}
        node['runtime_display'] = copy.deepcopy(runtime)
        delivery = node.get('operation_progress')
        delivery_label = (delivery['axes'].get('delivery', '交付待核对') if delivery.get('eligible') else '交付待核对') if delivery else node.get('axes', {}).get('delivery')
        node['delivery_display'] = {'label': delivery_label, 'visual': node.get('visual')}
        node['status'] = runtime['label'] + (' · ' + delivery_label if delivery_label else '')
        acceptance = _acceptance_display(node, work_by_id.get(key))
        node['acceptance_display'] = acceptance
        if acceptance['state'] != 'unknown':
            node['status'] += ' · ' + acceptance['label']
        # Actual running/blocking remains primary; acceptance is a separate axis.
        # A quiet or unknown runtime never erases current acceptance evidence.
        if runtime['reliable'] and runtime['visual'] in {'running', 'waiting'}:
            node['visual'] = runtime['visual']
        # No current source contract exposes a verified request awaiting the user.
        # Do not add an invented request field just to make a purple positive case.
        elif acceptance['state'] == 'accepted':
            node['visual'] = 'accepted'
        elif acceptance['state'] in {'rejected', 'rework-requested'}:
            node['visual'] = 'rejected'
        else:
            node['visual'] = runtime['visual'] if runtime['reliable'] else 'unknown'
            work = work_by_id.get(key) or {}
            authored = work.get('progress') or {}
            delivered = (delivery.get('eligible') and delivery.get('delivery') == 'delivered') if delivery else (
                authored.get('status') == 'recorded'
                and (authored.get('observation') or {}).get('delivery_state') == 'delivered')
            if delivered and not runtime['reliable']:
                node['visual'] = 'delivered'
                node['status'] = ' · '.join(filter(None, [delivery_label, runtime['label'],
                    acceptance['label'] if acceptance['state'] != 'unknown' else None]))
        node['delivery_display']['visual'] = 'recorded' if delivery_label else 'unknown'
        if node.get('planned_work'):
            summary = node.get('delivery_summary') or {}
            if summary.get('available'):
                node['current_note'] = '已交 ' + str(len(summary['delivered'])) + ' 项；仍未交 ' + str(len(summary['remaining'])) + ' 项。'
        if node['visual'] in {'unknown', 'paused', 'planned'}:
            node['current_note'] = runtime.get('reason', '尚无当前运行依据。')
    for work in work_items:
        node = nodes.get(work['id'])
        if node and node.get('runtime_display'):
            work.update({k: copy.deepcopy(node.get(k)) for k in ('status', 'visual', 'runtime_display', 'delivery_display', 'acceptance_display')})


def apply_legacy_manual_closeouts(nodes, work_items, planning, projection):
    """Explicit legacy records, not acceptance-to-close inference or write authority."""
    works = {(w['plan_id'], w['package_id']): w for w in work_items}
    closed = set()
    for key, work in works.items():
        progress = work.get('operation_progress') or {}
        if (progress.get('eligible') and progress.get('closure') == 'closed'
                and progress.get('closure_current', {}).get('status') == 'valid'):
            closed.add(key)
    manual = {}
    for entry in planning.get('manual_closures', []):
        key = (entry['plan_id'], entry['package_id'])
        work = works.get(key)
        if not work:
            continue
        value = copy.deepcopy(entry)
        if work.get('operation_records'):
            value.update(status='unknown', reasons=['formal-record-takes-precedence'])
        work['manual_closure'] = copy.deepcopy(value)
        nodes[work['id']]['manual_closure'] = copy.deepcopy(value)
        if value['status'] == 'closed':
            closed.add(key)
            manual[key] = work
    for key, work in manual.items():
        plan_id, package_id = key
        plans = [p for p in planning.get('plans', []) if p['plan_id'] == plan_id]
        inputs = [d for d in planning.get('package_inputs', []) if d['plan_id'] == plan_id]
        reason, consumers = None, set()
        if (projection.get('status') != 'ready' or planning.get('status') != 'ready' or planning.get('manual_closeout_diagnostics')
                or planning.get('package_input_diagnostics') or len(plans) != 1 or len(inputs) != 1):
            reason = 'manual-closeout-dependency-source-unverified'
        else:
            plan, document = plans[0], inputs[0]
            if (document.get('registry_revision') != plan['revision']
                    or document.get('source', {}).get('sha') != plan.get('source', {}).get('sha')):
                reason = 'manual-closeout-dependency-version-mismatch'
            for package in plan['packages']:
                if any(d['package_id'] == package_id for d in package['depends_on']):
                    consumers.add((plan_id, package['package_id']))
            for group in document['groups']:
                if any(i['producer_package_id'] == package_id for i in group['inputs']):
                    consumers.add((plan_id, group['consumer_package_id']))
        if consumers - closed:
            reason = reason or 'manual-closeout-open-consumers'
        # Native references outside or ambiguous within the complete package
        # mapping veto removal. They never prove absence or close another item.
        for edge in projection.get('edges', []):
            if (edge.get('relation_type') != 'depends_on' or edge.get('lifecycle') != 'active'
                    or edge.get('target_workstream_id') not in work.get('task_ids', [])):
                continue
            targets = [k for k, other in works.items()
                       if edge.get('source_workstream_id') in other.get('task_ids', [])]
            if len(targets) != 1 or targets[0] not in closed:
                reason = reason or 'manual-closeout-uncovered-native-consumer'
        node = nodes[work['id']]
        runtime = node.get('runtime_display') or {}
        if runtime.get('reliable') and runtime.get('visual') in {'running', 'waiting'}:
            reason = reason or 'manual-closeout-active-execution'
        visibility = {'can_collapse': reason is None,
            'consumer_status': 'none' if reason is None else 'present' if reason == 'manual-closeout-open-consumers' else 'unknown',
            'reason': reason or 'manual-closeout-no-open-consumers',
            'basis': 'explicit-user-legacy-manual-closeout', 'history_preserved': True,
            'execution_capability': False, 'consumers': [list(k) for k in sorted(consumers)]}
        node['operation_visibility'] = copy.deepcopy(visibility)
        work['operation_visibility'] = copy.deepcopy(visibility)


def build_experience_model(projection: Mapping[str, Any]) -> dict[str, Any]:
    """Preserve exact source objects while deriving display-only classifications."""
    context = projection.get("planning_context") or {}
    conditions = context.get("delivery_conditions") or {}
    actual = {v["workstream_id"]: v for v in context.get("actual_tasks", [])}
    nodes: dict[str, dict[str, Any]] = {}
    for raw in projection.get("nodes", []):
        identity = raw["workstream_id"]
        observed = actual.get(identity, {})
        historical = (raw.get("origin") in {"workstream-history-index", "archived-session-lineage-projection"} or bool(raw.get("history_record_kind"))
                      or raw.get("lifecycle_phase") in {"closed", "historical", "integrated"})
        current = (not historical and raw.get("session_state") == "current"
                   and observed.get("task_observation_present", True)
                   and not observed.get("source_conflicts"))
        runtime = raw.get("runtime_condition", "unknown")
        phase = raw.get("lifecycle_phase", "unknown")
        status = "历史记录" if historical else "状态待核对"
        visual = "history" if historical else "unknown"
        if current:
            status, visual = {"active": ("正在执行", "running"), "paused": ("已暂停", "paused"),
                              "waiting-for-user": ("等待反馈", "review"), "blocked-by-conflict": ("有待处理冲突", "waiting"),
                              "failed": ("执行异常", "waiting")}.get(runtime, ("状态待核对", "unknown"))
            if phase in {"created", "planning"}:
                status, visual = "后续安排", "planned"
        prefix = raw.get("task_code") or raw.get("display_prefix")
        if prefix in {"任务", "TASK", "Task"}:
            prefix = None
        if not prefix:
            match = re.match(r"^([A-Za-z]+[0-9]+(?:\.[0-9]+)*(?:-[A-Z][0-9]+)?)(?:-|$)", identity)
            prefix = match.group(1) if match else identity.split('-')[0]
        nodes[identity] = {"id": identity, "code": prefix, "title": raw.get("display_name") or identity,
                           "module": raw.get("primary_subsystem_id") or "unknown",
                           "additional": raw.get("affected_subsystem_ids", []),
                           "status": status, "visual": visual, "current": current, "historical": historical,
                           "auxiliary": False, "source": copy.deepcopy(raw), "observations": copy.deepcopy(observed),
                           "runtime_status": status, "current_note": "当前有执行观察；交付与验收见详情。" if current else "保留已有记录，暂无当前执行观察。",
                           "deliveries": copy.deepcopy(observed.get("deliveries", []))}
        if observed.get("deliveries"):
            nodes[identity]["current_note"] = "已有任务交付记录；具体范围与结果见详情。"
            if not current and not historical:
                nodes[identity].update(status="有交付记录", visual="recorded")
    for raw in conditions.get("auxiliary_endpoints", []):
        identity = raw["auxiliary_workstream_id"]
        parent = nodes.get(raw.get("parent_workstream_id"))
        if identity in nodes or not parent:
            continue
        match = re.match(r"^([A-Za-z]+[0-9]+(?:\.[0-9]+)*(?:-[A-Z][0-9]+)?)(?:-|$)", identity)
        nodes[identity] = {"id": identity, "code": match.group(1) if match else identity,
                           "title": "辅助交付来源", "module": parent["module"], "additional": [],
                           "status": "辅助历史交付", "visual": "history", "current": False,
                           "historical": True, "auxiliary": True, "source": copy.deepcopy(raw), "observations": {}}
    edges = []
    histories: dict[str, list[dict[str, Any]]] = {}
    for event in projection.get("historical_relation_events", []):
        histories.setdefault(event["relation_id"], []).append(copy.deepcopy(event))
    for events in histories.values():
        events.sort(key=lambda event: event["revision"])
    for raw in projection.get("edges", []):
        source, target = raw.get("target_workstream_id"), raw.get("source_workstream_id")
        if source not in nodes or target not in nodes or raw.get("lifecycle") == "cancelled":
            continue
        kind = raw.get("relation_type")
        history = histories.get(raw["relation_id"], [])
        verified = any(event.get("evidence_status", event.get("evidence", {}).get("status")) == "confirmed" for event in history)
        status = ("当时已核实 · 当前" + ("另核对" if raw.get("effective_active_succession") else "不适用／待核对") if verified
                  else "归档谱系机械核验 · 非人工批准" if raw.get("origin") == "archived-session-lineage-projection" and raw.get("evidence_status") == "confirmed"
                  else "未有持久核实记录 · 当前待核对")
        edges.append({"id": raw["relation_id"], "from": source, "to": target, "kind": kind,
                      "label": {"depends_on": "阶段输入记录", "derived_from": "来源接续", "absorbs": "吸收来源"}.get(kind, "关系记录"),
                      "stage": {"implementation": "实现前", "integration": "整合前", "validation": "验证前"}.get(raw.get("required_for"), "阶段待核对"),
                      "status": status, "source": copy.deepcopy(raw), "history": history})
    for identity, history in histories.items():
        if any(edge["id"] == identity for edge in edges):
            continue
        latest = history[-1]
        parent, child = latest["target_workstream_id"], latest["source_workstream_id"]
        for endpoint in (parent, child):
            if endpoint not in nodes:
                nodes[endpoint] = {"id": endpoint, "code": "历史端点", "title": endpoint,
                                   "module": "unknown", "additional": [], "status": "当前身份状态未知",
                                   "visual": "history", "current": False, "historical": True,
                                   "auxiliary": False, "reference_only": True, "source": {}, "observations": {}}
        verified = any(e.get("evidence_status", e.get("evidence", {}).get("status")) == "confirmed" for e in history)
        edges.append({"id": "history:" + identity, "from": parent, "to": child, "kind": "historical-record",
                      "label": "关系历史（非当前有效）", "stage": "最新记录：" + latest["lifecycle"],
                      "status": ("当时已核实" if verified else "未有核实记录") + " · 当前不适用／待核对",
                      "source": copy.deepcopy(latest), "history": history})
    for raw in projection.get("unresolved_parent_references", []):
        child, parent = raw["source_workstream_id"], raw["target_workstream_id"]
        if child not in nodes:
            continue
        if parent not in nodes:
            nodes[parent] = {"id": parent, "code": "未核实端点", "title": parent,
                             "module": "unknown", "additional": [], "status": "仅历史引用端点 · 身份未核实",
                             "visual": "unknown", "current": False, "historical": True,
                             "auxiliary": False, "reference_only": True, "source": {}, "observations": {}}
        edges.append({"id": raw["reference_id"], "from": parent, "to": child,
                      "kind": "unresolved-reference", "label": "未核实父引用",
                      "stage": "父归档缺失", "status": "源记录声明 · 非已验证关系", "source": copy.deepcopy(raw)})
    groups = {member: group for group in conditions.get("groups", []) for member in group.get("members", [])}
    missing = []
    for item in conditions.get("requirements", []):
        r = item["requirement"]
        source, target = r["producer_workstream_id"], r["consumer_workstream_id"]
        if source not in nodes or target not in nodes or item.get("missing_endpoint_ids"):
            missing.append(item["requirement_id"])
            continue
        kind = r["required_delivery"]["kind"]
        checkpoint = r.get("checkpoint", "")
        label = {"preview": "预览交付", "validation": "验证结果", "integration": "整合交付", "implementation": "实现交付"}.get(kind, "所需交付")
        stage = {"implementation": "实现前", "integration": "整合前", "validation": "验证前"}.get(r.get("required_for"), "消费前")
        if checkpoint in {"phase-a", "phase-b"}:
            stage = ("第一阶段" if checkpoint == "phase-a" else "第二阶段") + " · " + stage
        group = groups.get(item["requirement_id"])
        readiness = _condition_readiness(item)
        edges.append({"id": "condition:" + item["requirement_id"], "from": source, "to": target,
                      "kind": "condition", "label": label, "stage": stage,
                      "readiness": readiness,
                      "status": ("✓ 已就绪" if readiness == "ready" else "○ 未就绪" if readiness == "waiting"
                                 else "待核对 · 历史有交付" if item.get("historical_delivery_recorded") else "待核对 · 缺少当前依据"),
                      "group": group.get("group_id") if group else None,
                      "source": copy.deepcopy(item)})
    work_items = []
    progress_by_package = {(p["plan_id"], p["package_id"]): p for p in context.get("planning", {}).get("package_progress", [])}
    purposes = {(p["plan_id"], p["package_id"]): p for p in context.get("planning", {}).get("plan_purposes", [])}
    for plan in context.get("planning", {}).get("plans", []):
        entries = {}
        for package in plan["packages"]:
            key = "planned:" + plan["plan_id"] + ":" + package["package_id"]
            mapped = [identity for identity in package["task_ids"] if identity in nodes]
            item = {"id": key, "plan_id": plan["plan_id"], "package_id": package["package_id"],
                    "label": package["label"], "task_ids": list(package["task_ids"]),
                    "display_ids": [key], "scope_ref": package["scope_ref"], "line": package.get("line"),
                    "depends_on": copy.deepcopy(package["depends_on"]),
                    "status": "已关联 · 包进展待核对" if mapped else "待安排" if not package["task_ids"] else "映射身份待核对",
                    "source": {"plan_id": plan["plan_id"], "revision": plan["revision"], "declaration": copy.deepcopy(plan.get("source")),
                               "package": copy.deepcopy(package)}}
            work_items.append(item); entries[package["package_id"]] = item
            progress = progress_by_package.get((plan["plan_id"], package["package_id"]))
            if progress:
                item.update(_progress_display(progress))
                item["progress"] = copy.deepcopy(progress)
            item["plan_source"] = copy.deepcopy(purposes.get((plan["plan_id"], package["package_id"]),
                {"path": package["scope_ref"], "sha": plan["source"]["sha"], "status": "purpose-block-missing"}))
            if item["plan_source"].get("purpose"):
                item["purpose"] = item["plan_source"]["purpose"]
                item["purpose_basis"] = "plan"
            elif item.get("purpose"):
                item["purpose_basis"] = "progress-compatibility"
            # Work packages and their execution hosts are different identities.
            # Keep the host in history; never collapse distinct deliverables into it.
            nodes[key] = {"id": key, "code": package["package_id"], "title": package["label"],
                              "module": "unassigned", "additional": [], "status": item["status"],
                              "visual": "planned", "current": False, "historical": False,
                              "auxiliary": False, "planned_work": True, "source": item["source"], "observations": {},
                              "execution_task_ids": mapped}
            if progress:
                nodes[key].update(_progress_display(progress))
            for identity in mapped:
                nodes[identity].setdefault("hosted_work_items", []).append(key)
            for identity in item["display_ids"]:
                nodes[identity].setdefault("work_items", []).append(key)
        for item in entries.values():
            for dependency in item["depends_on"]:
                parent = entries[dependency["package_id"]]
                for producer in parent["display_ids"]:
                    for consumer in item["display_ids"]:
                        if producer == consumer:
                            continue  # Package stages on one task are not self-dependencies.
                        edges.append({"id": "planned-edge:" + parent["id"] + ":" + item["id"] + ":" + producer + ":" + consumer,
                                      "from": producer, "to": consumer, "kind": "planned-condition",
                                      "label": parent["label"] + (" · 交付" if dependency["condition"] == "delivery" else " · 接口"),
                                      "stage": "安排条件", "status": "非运行放行依据",
                                      "readiness": "unknown",
                                      "group": None,
                                      "source": {"producer_package": parent["id"], "consumer_package": item["id"],
                                                 "condition": dependency["condition"], "scope_ref": item["scope_ref"]}})
    package_lookup = {(w["plan_id"], w["package_id"]): w for w in work_items}
    for document in context.get("planning", {}).get("package_inputs", []):
        for group in document["groups"]:
            consumer = package_lookup.get((document["plan_id"], group["consumer_package_id"]))
            if not consumer:
                continue
            for entry in group["inputs"]:
                producer = package_lookup.get((document["plan_id"], entry["producer_package_id"]))
                if not producer:
                    continue
                edges = [e for e in edges if not (e["kind"] == "planned-condition" and not e.get("authored_input")
                         and e["source"].get("producer_package") == producer["id"]
                         and e["source"].get("consumer_package") == consumer["id"])]
                edges.append({"id": "package-input:" + document["plan_id"] + ":" + entry["input_id"],
                              "from": producer["id"], "to": consumer["id"], "kind": "planned-condition",
                              "authored_input": True, "label": entry["label"], "stage": group["stage"],
                              "readiness": {"recorded-unavailable": "waiting", "recorded-rejected": "rejected"}.get(entry["observation"], entry["observation"]),
                              "status": {"recorded-available": "已有可用记录", "recorded-unavailable": "等待交付", "recorded-rejected": "体验未通过"}.get(entry["observation"], "输入待核对"),
                              "group": "package-group:" + document["plan_id"] + ":" + group["group_id"],
                              "source": {"producer_package": producer["id"], "consumer_package": consumer["id"],
                                         "declaration": document["source"], "input": copy.deepcopy(entry),
                                         "group": copy.deepcopy(group), "execution_capability": False}})
    for node in nodes.values():
        if node.get("planned_work"):
            hosts = [nodes[i] for i in node.get("execution_task_ids", [])]
            # A host running several packages does not prove which package is active.
            if len(hosts) == 1 and len(hosts[0].get("hosted_work_items", [])) == 1 and hosts[0]["current"]:
                node["runtime_status"] = hosts[0]["runtime_status"]
                if hosts[0]["visual"] in {"running", "waiting", "partial"}:
                    node.update(visual=hosts[0]["visual"], status=hosts[0]["runtime_status"] + " · " + node["status"])
        packages = [w for w in work_items if w["id"] in node.get("work_items", [])]
        known = [w for w in packages if w.get("progress")]
        if not node.get("planned_work") and known:
            # A shared native task keeps its own runtime, never copies one package to siblings.
            node["current_note"] = "；".join(w["package_id"] + "：" + w["status"] for w in known)
            if len(packages) == 1:
                item = known[0]
                node["title"] = item["label"]
                node["display_basis"] = "single-bound-work-package"
                if item.get("module"):
                    node["module"], node["additional"] = item["module"], item["additional"]
                node["package_axes"] = item.get("axes", {})
                node["current_note"] = item["current_note"]
                if not node["current"]:
                    node.update(status=item["status"], visual=item["visual"])
            elif not node["current"]:
                node.update(status="各包进度见详情", visual="recorded")
        if node.get("current") and node["visual"] == "running" and any(e["to"] == node["id"] and e.get("readiness") == "waiting" for e in edges):
            node.update(status="部分受阻", visual="partial", current_note="独立工作仍在执行；黄色输入门所示阶段尚未就绪。")
    from .task_operation_projection import attach_operation_records, retain_uncovered_native_consumers
    operation_snapshot = projection.get("task_operations") or {"status": "not-configured"}
    attach_operation_records(nodes, work_items, operation_snapshot)
    retain_uncovered_native_consumers(nodes, work_items, operation_snapshot, projection)
    apply_runtime_display(nodes, work_items)
    apply_legacy_manual_closeouts(nodes, work_items, context.get('planning', {}), projection)
    modules = [{"id": key, "code": MODULES.get(key, ("UNMAPPED", "未知模块"))[0],
                "title": MODULES.get(key, ("UNMAPPED", "未映射模块"))[1],
                "count": sum(n["module"] == key and not n["auxiliary"] for n in nodes.values())}
               for key in sorted({n["module"] for n in nodes.values()} | {m for n in nodes.values() for m in n.get("additional", [])})]
    historical_incident = {identity for edge in projection.get("edges", [])
                           for identity in (edge.get("source_workstream_id"), edge.get("target_workstream_id")) if identity}
    historical_incident.update(identity for edge in edges if edge["kind"] != "planned-condition"
                               for identity in (edge["from"], edge["to"]))
    # One visible connection per directed task pair. Conditions remain individual
    # source facts inside the connection; bundling cannot establish readiness.
    pairs: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for edge in edges:
        pairs.setdefault((edge["from"], edge["to"]), []).append(edge)
    displayed = []
    for members in pairs.values():
        if len(members) == 1:
            displayed.append(members[0])
            continue
        bundle = dict(members[0])
        kinds = {e["kind"] for e in members}
        bundle.update(members=members, label=" / ".join(dict.fromkeys(e["label"] for e in members)),
                      stage="", status="展开查看", group=None, readiness="unknown",
                      kind="condition" if "condition" in kinds else "planned-condition" if kinds == {"planned-condition"} else members[0]["kind"])
        states = {e.get("readiness", "unknown") for e in members}
        bundle["readiness"] = next(iter(states)) if len(states) == 1 else "mixed"
        condition_members = [e for e in members if e["kind"] in {"condition", "planned-condition"}]
        condition_groups = {e.get("group") for e in condition_members}
        condition_stages = {e.get("stage") for e in condition_members}
        if len(condition_groups) == 1 and len(condition_stages) == 1:
            bundle["group"] = next(iter(condition_groups))
            bundle["stage"] = next(iter(condition_stages))
        displayed.append(bundle)
    edges = displayed
    work_lines = []
    for plan_id, line in dict.fromkeys((w["plan_id"], w["line"]) for w in work_items if isinstance(w.get("line"), str) and w["line"].strip()):
        members = [w for w in work_items if w["plan_id"] == plan_id and w["line"] == line]
        ids = {identity for w in members for identity in w["display_ids"]}
        inputs = {e["from"] for e in edges if e["to"] in ids}
        work_lines.append({"plan_id": plan_id, "label": line,
                           "package_ids": [w["package_id"] for w in members],
                           "ids": sorted(ids | inputs)})
    return {"nodes": list(nodes.values()), "edges": edges, "modules": modules, "work_items": work_items,
            "work_lines": work_lines, "session_associations": copy.deepcopy(projection.get("session_associations", {})),
            "task_operations": {k: copy.deepcopy(operation_snapshot.get(k)) for k in
                                ("status", "currentness_scope", "source_write_authority", "relation_scope",
                                 "cursor", "pending_operations", "reason", "consumer_domain", "collection",
                                 "consistency", "kind", "snapshot_token")}
            | {"sources": [{k: copy.deepcopy(row.get(k)) for k in
                            ('slot_id', 'status', 'fresh', 'reasons', 'subscription', 'selection', 'ledger_id', 'cursor')}
                           for row in operation_snapshot.get('sources', [])]},
            "historical_incident_ids": sorted(historical_incident),
            "groups": copy.deepcopy(conditions.get("groups", [])), "missing_conditions": missing,
            "planning": copy.deepcopy(context.get("planning", {})), "coverage": copy.deepcopy(context.get("coverage", {})),
            "source_version": context.get("source_version"), "source_mode": context.get("source_mode"), "status": projection.get("status"),
            "read_only": True, "execution_capability": False}


def render_workstream_experience(projection: Mapping[str, Any]) -> str:
    source = json.dumps(build_experience_model(projection), ensure_ascii=False).replace("<", "\\u003c")
    return '''<article class="page wide on wx-page" id="workstream-relation-graph" data-wg-layout-ready="false">
<script type="application/json" data-wx-source>''' + source + '</script>' + render_source_notice(projection.get("planning_context") or {}) + '''
<div class="wx-heading"><h1>工作图</h1><button data-wx-nav-toggle aria-label="展开项目导航">☰ 项目导航</button></div>
<nav class="wx-tabs" aria-label="工作图视图"><button data-wx-tab="execution" aria-pressed="true">执行视图</button><button data-wx-tab="history" aria-pressed="false">历史脉络</button></nav>
<details class="wx-work-index" data-wx-work-index aria-label="全局执行安排"><summary><strong data-wx-work-count></strong></summary><div data-wx-work-list></div></details>
<section class="wx-workspace" aria-label="工作图画布">
<p class="wx-history-note" data-wx-operation-status role="status"></p>
<div class="wx-toolbar" data-wx-history hidden><div class="wx-subtabs"><button data-wx-sub="lineage" aria-pressed="true">任务演化</button><button data-wx-sub="module" aria-pressed="false">模块结构</button></div><button data-wx-back hidden>返回模块全景</button><label>查找任务 <input data-wx-search type="search" placeholder="编号或名称"></label></div>
<p class="wx-history-note" data-wx-history-note hidden>任务演化保留已有工作与关系。出现在这里不等于已收尾；没有收尾记录的工作仍保留在执行视图。</p>
<p class="wx-history-note" data-wx-module-scope hidden role="status"></p>
<div class="wx-toolbar" data-wx-isolated-control hidden><button data-wx-isolated></button><span>仅折叠完整来源中无已知关系的身份；搜索、选中及必要上下文仍保留。</span></div>
<div class="wx-toolbar" data-wx-lines aria-label="计划工作线"></div>
<div class="wx-toolbar"><label data-wx-chain-label>聚焦链路 <select data-wx-chain aria-label="聚焦链路"><option value="">全局工作</option></select></label><button data-wx-global>返回全局</button><span class="wx-spacer"></span><label><select data-wx-language aria-label="模块标签语言"><option value="en">模块：English</option><option value="zh">模块：中文</option></select></label><button data-wx-zoom="out" aria-label="缩小画布">−</button><span data-wx-zoom-label>100%</span><button data-wx-zoom="in" aria-label="放大画布">＋</button><button data-wx-fit>适合宽度</button></div>
<div class="wx-summary"><strong data-wx-title>当前工作与交付</strong><p data-wx-summary></p></div>
<div class="wx-canvas" data-wg-viewport tabindex="0" aria-label="可滚动工作图画布"><svg data-wx-svg role="group" aria-label="任务与交付关系"></svg></div>
<div class="wx-error" data-wg-layout-failure hidden><b>ELK 布局未完成</b><p data-wx-error></p><button data-wx-retry>重试 ELK</button><span>同事实清单仍可阅读。</span></div>
<div class="wx-legend"><span><i style="background:var(--running)"></i>正在实施 / 调查 / 验证</span><span><i style="background:var(--waiting)"></i>明确受阻 / 等待人工输入</span><span><i style="background:var(--review)"></i>待用户验收（仅明确请求；当前来源未提供）</span><span><i style="background:var(--accepted)"></i>对应版本与范围已验收</span><span>技术审阅不等于验收；安排待核对不代表用户待办。灰框原因见卡片详情；灰点线不阻止并行。</span></div>
<aside class="wx-inspector" data-wx-inspector hidden aria-label="选中项说明"><button class="wx-close" data-wx-close aria-label="关闭说明">×</button><div data-wx-detail></div></aside>
<dialog class="wx-source-reader" data-wx-source-reader aria-label="来源文档"><header><button data-wx-source-back>返回上一份</button><button data-wx-source-latest>查看最新版本</button><button data-wx-source-close aria-label="关闭文档">关闭</button></header><p data-wx-source-version></p><h2 data-wx-source-title></h2><div data-wx-source-links></div><div data-wx-source-body></div></dialog>
<details class="wx-ledger" data-wx-ledger><summary>同事实可读清单</summary><div data-wx-list></div></details>
</section>
<details class="wx-check" data-wx-check><summary data-wx-check-title>待核对的工作</summary><p>保留身份与原观察，不据旧状态推断正在执行。</p><div data-wx-check-list></div></details>
<details class="wx-coverage" data-wx-coverage><summary>已知安排与来源覆盖</summary><div data-wx-plans></div></details>
<p class="wx-footer">只读来源投影 · 交付记录不等于当前就绪。<span data-wx-reading-status role="status"></span></p>
</article>'''


WORKSTREAM_EXPERIENCE_CSS = r'''
main{padding-top:18px!important}.wx-heading{display:flex;align-items:baseline;gap:16px;flex-wrap:wrap}.wx-heading h1{font-size:24px!important}.wx-heading p{font-size:13px}.wx-tabs{margin:12px 0!important}.wx-canvas{background-image:linear-gradient(#35474c24 1px,transparent 1px),linear-gradient(90deg,#35474c24 1px,transparent 1px);background-size:32px 32px}
body:has(.wx-header) #qa-fab,body:has(.wx-header) #qa-panel,body:has(.wx-header) #ai-settings-backdrop{display:none!important}
.wg-hydration-offscreen{position:fixed!important;left:-100000px!important;top:0!important;width:min(1620px,calc(100vw - 60px));visibility:hidden!important;pointer-events:none!important}@media(max-width:640px){.wg-hydration-offscreen{width:calc(100vw - 28px)}}
:root{color-scheme:dark;--bg:#101619;--surface:#172125;--fg:#e5eeeb;--mut:#a5b6b9;--line:#35474c;--accent:#a4ddc8;--amber:#eac081}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.65 "Segoe UI","Microsoft YaHei",sans-serif}button,input,select,summary{font:inherit}button,input,select{color:inherit;background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:8px 13px}button{cursor:pointer}button:hover{background:#29413d}button:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible{outline:2px solid var(--accent);outline-offset:3px}[hidden]{display:none!important}.wx-header{padding:15px 30px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;gap:18px}.wx-brand{font:600 25px Georgia,serif}.wx-brand small{font:13px "Segoe UI","Microsoft YaHei",sans-serif;color:var(--mut);margin-left:15px}.wx-help{position:relative;font-size:12px;color:var(--mut)}.wx-help>div{position:absolute;right:0;top:30px;background:var(--surface);border:1px solid var(--line);padding:16px;width:280px;z-index:50}.wx-help a{color:var(--accent)}main{max-width:1680px;margin:auto;padding:26px 30px}.wx-heading h1{font-size:29px;font-weight:550;margin:0}.wx-heading p{color:var(--mut);margin:6px 0}.wx-tabs{display:flex;gap:8px;margin:20px 0}.wx-tabs button{background:transparent;border-color:transparent;padding:9px 22px}.wx-tabs button[aria-pressed=true]{border-bottom-color:var(--accent);border-radius:0;color:var(--accent)}.wx-workspace{position:relative;border:1px solid var(--line);border-radius:10px;background:var(--surface)}.wx-toolbar{padding:12px 18px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:10px;flex-wrap:wrap}.wx-toolbar label{display:flex;align-items:center;gap:8px;color:var(--mut);font-size:13px;min-width:0}.wx-toolbar select{max-width:290px}.wx-subtabs{display:flex;gap:6px}.wx-subtabs [aria-pressed=true]{border-color:var(--accent);color:var(--accent)}.wx-spacer{flex:1}.wx-summary{padding:14px 20px;border-bottom:1px solid var(--line)}.wx-summary strong{font-weight:500;font-size:16px}.wx-summary p{font-size:13px;color:var(--mut);margin:4px 0}.wx-canvas{padding:16px;overflow:auto;min-height:390px;max-height:70vh;touch-action:pan-x pan-y;cursor:grab}.wx-canvas svg{display:block;max-width:none;overflow:visible}.wx-node{cursor:pointer;transition:opacity .12s}.wx-node>rect{fill:#1d2c31;stroke:#53696e;stroke-width:1.5;rx:8}.wx-node text{fill:var(--fg);font:16px "Segoe UI","Microsoft YaHei",sans-serif;pointer-events:none}.wx-node .wx-code{font-size:13px;fill:var(--accent)}.wx-node .wx-meta{font-size:12px;fill:var(--mut)}.wx-node .wx-status{font-size:13px}.wx-node.running>rect{fill:#1c3441;stroke:#89bad9}.wx-node.review>rect{fill:#302c40;stroke:#c2addf}.wx-node.waiting>rect,.wx-node.unknown>rect{stroke:#d7ae6d}.wx-node.planned>rect,.wx-node.history>rect,.wx-node.outside>rect{stroke-dasharray:5 5}.wx-node.history>rect{fill:#162326}.wx-node.outside>rect{stroke:#89a2bb;fill:#1c2730}.wx-node.is-selected>rect,.wx-node:focus>rect{stroke:#fff;stroke-width:2.5}.wx-node:focus{outline:none}.is-muted{opacity:.2}.wx-edge{fill:none;stroke:#86aa9d;stroke-width:2}.wx-edge.pending{stroke:var(--amber);stroke-dasharray:6 5}.wx-edge-hit{fill:none;stroke:transparent;stroke-width:16;cursor:pointer}.wx-edge-label{font:14px "Segoe UI","Microsoft YaHei",sans-serif;fill:var(--fg);paint-order:stroke;stroke:var(--surface);stroke-width:5;stroke-linejoin:round;cursor:pointer}.wx-edge-label.wx-condition{fill:#c7bda5;font-size:12px}.wx-edge-group.is-selected .wx-edge{stroke:#fff;stroke-width:3}.wx-and{stroke:var(--amber);stroke-width:6}.wx-and-label{font:12px "Segoe UI","Microsoft YaHei",sans-serif;fill:var(--amber)}.wx-port{fill:var(--surface);stroke:var(--accent);stroke-width:1.5}.wx-legend{display:flex;flex-wrap:wrap;gap:18px;padding:12px 20px;font-size:12px;color:var(--mut)}.wx-inspector{position:absolute;right:14px;top:100px;width:355px;max-width:calc(100% - 28px);max-height:calc(100% - 120px);overflow:auto;background:#101a1ef7;border:1px solid #607c76;border-radius:9px;padding:23px;box-shadow:0 14px 40px #0006;z-index:4}.wx-inspector h2{font-size:22px;line-height:1.4;padding-right:25px;margin:9px 0 20px;overflow-wrap:anywhere}.wx-inspector h3{font-size:12px;color:var(--mut);font-weight:500;margin:14px 0 5px;border-top:1px solid var(--line);padding-top:12px}.wx-inspector p{font-size:14px;margin:5px 0;overflow-wrap:anywhere}.wx-inspector small{color:var(--mut);font-size:12px}.wx-inspector pre{font-size:12px;white-space:pre-wrap;overflow-wrap:anywhere}.wx-close{position:absolute;right:12px;top:12px;font-size:20px;padding:2px 11px}.wx-ledger{border-top:1px solid var(--line);padding:12px 20px}.wx-ledger summary,.wx-check summary,.wx-coverage summary{cursor:pointer;color:var(--accent);font-size:13px}.wx-list-button{display:block;width:100%;margin:7px 0;text-align:left;overflow-wrap:anywhere}.wx-check,.wx-coverage{padding:14px 0;border-bottom:1px solid var(--line)}.wx-check p,.wx-coverage p{font-size:13px;color:var(--mut);overflow-wrap:anywhere}.wx-footer{font-size:12px;color:var(--mut)}.wx-error{padding:24px;color:var(--amber)}[data-wg-live-status]{font-size:12px;color:var(--mut);margin:0 0 12px}.wx-loading{min-height:390px;display:grid;place-items:center;color:var(--mut)}.wx-coverage details{margin:12px 0}.wx-coverage pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px}
@media(max-width:640px){.wx-header{padding:14px 18px}.wx-brand small{display:none}main{padding:22px 14px}.wx-heading h1{font-size:24px}.wx-tabs button{padding:8px 18px}.wx-toolbar{padding:12px}.wx-toolbar label{max-width:100%;flex-wrap:wrap}.wx-toolbar select,.wx-toolbar input{max-width:100%;min-width:0}.wx-canvas{padding:8px;min-height:350px;max-height:60vh}.wx-summary{padding:14px}.wx-inspector{position:fixed;left:12px;right:12px;top:18vh;bottom:8vh;max-width:none;width:auto;max-height:74vh}.wx-spacer{display:none}.wx-legend{gap:8px;padding:12px 14px}.wx-header .wx-help{max-width:130px}.wx-check-list{display:block}.wx-toolbar button{min-height:40px}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}
'''


def _scope_workgraph_css(css: str) -> str:
    """Keep Graph tokens and controls from restyling the Observatory or its tools."""
    def selectors(match: re.Match[str]) -> str:
        text = match.group(1).strip()
        if text.startswith('@'):
            return text + '{'
        result = []
        for selector in text.split(','):
            selector = selector.strip()
            if selector in {':root', 'body'}:
                result.append('.wx-page')
            elif selector == 'main' or '.wx-header' in selector or '.wx-brand' in selector or '.wx-help' in selector:
                result.append('.wx-unused-standalone-shell')
            elif selector.startswith('.wg-hydration-offscreen'):
                result.append(selector)
            else:
                result.append('.wx-page ' + selector)
        return ','.join(result) + '{'
    return re.sub(r'([^{}]+)\{', selectors, css)


WORKSTREAM_EXPERIENCE_CSS = _scope_workgraph_css(WORKSTREAM_EXPERIENCE_CSS) + r'''
.wx-page [data-wg-edge-id^="archive-reference-"]{stroke:#a5b6b9;stroke-dasharray:3 7;opacity:.7}
.wx-page [data-wg-edge-id^="history:"]{stroke:#a5b6b9;stroke-dasharray:6 5;opacity:.65}
.wx-page .wx-input-gate{cursor:pointer}.wx-page .wx-input-gate:focus{outline:2px solid var(--fg);outline-offset:3px}.wx-page .wx-input-gate rect{fill:#302719;stroke:#efbd70;stroke-width:1.5}.wx-page .wx-input-gate line{stroke:#efbd70;stroke-width:2}.wx-page .wx-open-gate{fill:#182c23;stroke:#a4ddc8;stroke-width:1.5}
.wx-page{padding:20px!important;min-width:0}.wx-page .wx-work-index{border-bottom:1px solid var(--line);padding:8px 0 14px;margin-bottom:12px}.wx-page .wx-work-index>div{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}.wx-page .wx-work-index button{font-size:12px;padding:6px 10px}.wx-page .wx-work-index p{font-size:12px;color:var(--mut);margin:8px 0 0}.wx-page .wx-work-index [aria-pressed=true]{border-color:var(--accent)}.wx-page .wx-package-detail{border-left:2px solid var(--accent);padding:8px 12px;margin:10px 0}.wg-hydration-offscreen{width:var(--orrery-graph-staging-width,900px)!important}@media(max-width:640px){.wx-page{padding:12px!important}}
.wx-page{--running:#89bad9;--ready:#73b29a;--review:#c2addf;--accepted:#bbd3a6;--waiting:#d7ae6d;--rejected:#cf8c86;--quiet:#74838a}
.wx-page .wx-node.running>rect,.wx-page .wx-node.partial>rect{fill:#1c3441;stroke:var(--running);stroke-width:2}
.wx-page .wx-node.review>rect{fill:#302c40;stroke:var(--review);stroke-width:2}
.wx-page .wx-node.ready>rect{fill:#1a3029;stroke:var(--ready);stroke-width:2}
.wx-page .wx-node.waiting>rect{fill:#30291f;stroke:var(--waiting)}
.wx-page .wx-node.unknown>rect,.wx-page .wx-node.planned>rect{fill:#182124;fill-opacity:.35;stroke:var(--quiet);stroke-dasharray:5 5}
.wx-page .wx-node.partial-delivery>rect,.wx-page .wx-node.recorded>rect{fill:#1c2b2b;stroke:#7aa79a}
.wx-page .wx-node.rejected>rect{fill:#2e2527;stroke:var(--rejected);stroke-dasharray:5 5}
.wx-page .wx-node .wx-status{font-size:12px;fill:#cad8d9}.wx-page .wx-node .wx-code{font-size:12px;font-weight:600}
.wx-page .wx-node .wx-note{font-size:12px;fill:#b5c5c8}.wx-page .wx-module-chip rect{fill:#20363c;stroke:#53717a;rx:3}.wx-page .wx-node .wx-module-chip text{font-size:11px;fill:#d2e4df}
.wx-page .wx-node.is-selected>rect{stroke:#fff;stroke-width:3}.wx-page .wx-dependency{margin:10px 0;padding:9px 0;border-bottom:1px solid var(--line)}
.wx-page .wx-dependency button{font-size:13px;text-align:left;white-space:normal}.wx-page .wx-dependency p{margin:6px 0;font-size:13px}
.wx-page .wx-package-detail.rework{border-left-color:var(--rejected);border-left-style:dashed}.wx-page .wx-source-caption{font-size:12px;color:var(--mut)}
.wx-page .wx-inspector h3{margin-top:20px}.wx-page .wx-inspector p{overflow-wrap:anywhere}.wx-page .wx-edge.ready{stroke:var(--ready);stroke-dasharray:none}
.wx-page .wx-edge.unknown{stroke:#829497;stroke-dasharray:3 7}.wx-page .wx-edge.rejected{stroke:var(--rejected);stroke-dasharray:5 5}
/* Graph-first workspace, matching the supplied dynamic demonstration. */
body:has(.wx-page.on):not(.wx-navigation-open) .sidebar,body:has(.wx-page.on) .sidebar-resizer{display:none!important}
body:has(.wx-page.on) .content{padding:0 14px!important;width:100%;max-width:none}
body:has(.wx-page.on) .toc{display:none!important}
#workstream-relation-graph.wx-page.page.wide{width:100%;max-width:none;margin:0;box-sizing:border-box}
#workstream-relation-graph.wx-page .wx-workspace{width:100%;min-width:0;box-sizing:border-box}
body:has(.wx-page.on).wx-navigation-open .sidebar{display:block!important;position:fixed;left:0;top:var(--hh,54px);bottom:0;z-index:180;width:280px;box-shadow:15px 0 40px #0008}
body:has(.wx-page.on).wx-navigation-open [data-wx-nav-toggle]{position:fixed;left:290px;top:calc(var(--hh,54px) + 10px);z-index:181;background:#172125}.wx-page .wx-legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px}
.wx-page{padding:10px 0!important}.wx-page .wx-heading{display:inline-flex;align-items:center;gap:18px;margin-right:24px}.wx-page .wx-heading h1{font-size:22px}.wx-page .wx-heading button{font-size:12px;padding:5px 9px}
.wx-page .wx-tabs{display:inline-flex;margin:0;gap:4px;vertical-align:middle}.wx-page .wx-tabs button{padding:7px 14px;font-size:13px}
.wx-page .wx-work-index{display:block;position:relative;float:right;margin:0;padding:7px 0;border:0;font-size:12px;max-width:270px}.wx-page .wx-work-index summary{cursor:pointer;color:var(--mut)}.wx-page .wx-work-index[open]>div{position:absolute;right:0;top:35px;width:320px;padding:12px;background:#172125;border:1px solid var(--line);z-index:8;box-shadow:0 12px 30px #0006;display:flex}.wx-page .wx-work-index button{width:100%;text-align:left}
.wx-page .wx-workspace{clear:both;margin-top:10px;overflow:hidden;background:#1a2428}.wx-page .wx-toolbar{padding:7px 14px;gap:7px}.wx-page .wx-toolbar button,.wx-page .wx-toolbar select{font-size:12px;padding:5px 9px}.wx-page .wx-summary{display:none}
.wx-page .wx-canvas{height:calc(100dvh - 205px);max-height:none;min-height:420px;padding:10px 14px;background:#1a2428;scrollbar-color:#54756c #172125}
.wx-page .wx-node>rect{stroke-width:1.3;rx:8}.wx-page .wx-node text{font-size:20px}.wx-page .wx-node .wx-code{font-size:13px;font-weight:400;fill:#a4ddc8}.wx-page .wx-node.running .wx-code,.wx-page .wx-node.partial .wx-code{fill:#89bad9}.wx-page .wx-node.review .wx-code{fill:#c2addf}.wx-page .wx-node.planned .wx-code,.wx-page .wx-node.unknown .wx-code{fill:#a5b6b9}.wx-page .wx-node.waiting .wx-code{fill:#d7ae6d}
.wx-page .wx-node.running>rect,.wx-page .wx-node.partial>rect,.wx-page .wx-node.review>rect,.wx-page .wx-node.ready>rect{stroke-width:1.3}.wx-page .wx-node.planned>rect{fill:none}.wx-page .wx-module-chip rect{fill:#1b3932;stroke:#42695c}.wx-page .wx-module-chip.secondary rect{fill:none;stroke:#455e68;stroke-dasharray:3 3}.wx-page .wx-node .wx-module-chip text{font-size:10px;fill:#a4ddc8}.wx-page .wx-node .wx-note{font-size:12px;fill:#a5b6b9}
.wx-page .wx-edge-label{font-size:14px;stroke:#1a2428;stroke-width:4}.wx-page .wx-edge-label.wx-condition{font-size:12px}.wx-page .wx-legend{padding:8px 14px;gap:14px;font-size:12px}.wx-page .wx-inspector{top:52px;max-height:calc(100% - 65px);width:340px;padding:18px}.wx-page .wx-inspector h2{font-size:20px;margin-bottom:10px}.wx-page .wx-inspector h3{font-size:13px;margin-top:15px}.wx-page .wx-package-detail{padding:5px 10px;margin:8px 0}.wx-page .wx-source-caption{font-size:12px}.wx-page .wx-dependency button{border:0;padding:0;color:var(--accent)}.wx-page .wx-dependency{padding:5px 0;margin:6px 0}.wx-page .wx-dependency p{font-size:12px}.wx-page .wx-footer{font-size:11px;margin:5px 0}
@media(max-width:640px){.wx-page .wx-heading{margin-right:6px;gap:8px}.wx-page .wx-heading h1{font-size:19px}.wx-page .wx-tabs button{padding:6px 8px}.wx-page .wx-work-index{float:none;padding:3px 0}.wx-page .wx-work-index[open]>div{left:0;right:auto;width:min(320px,90vw)}.wx-page .wx-canvas{height:calc(100dvh - 240px);min-height:350px}.wx-page .wx-inspector{position:fixed;top:15vh;bottom:5vh;max-height:80vh;width:auto}.wx-page .wx-toolbar [data-wx-chain-label]{max-width:180px}}
'''


WORKSTREAM_EXPERIENCE_CSS += r'''
.wx-page .wx-history-note{margin:0;padding:7px 14px;color:var(--mut);font-size:12px;border-bottom:1px solid var(--line)}
.wx-page .wx-edge.package-history-reference{stroke:#8c999b;stroke-dasharray:none}
.wx-page .wx-node>rect{pointer-events:all}
.wx-page svg .wx-node.is-selected>rect,.wx-page svg .wx-node:focus-visible>rect{stroke:var(--accent);stroke-width:2.5}
.wx-page .wx-edge-hit:focus,.wx-page .wx-edge-label-button:focus{outline:none}
.wx-page .wx-edge-group.is-selected .wx-edge,.wx-page .wx-edge-group:focus-within .wx-edge{stroke:var(--accent);stroke-width:3}
.wx-page .wx-edge-group:has(:focus-visible) .wx-edge{stroke-width:4}
.wx-page .wx-edge-label-button:focus-visible{outline:2px solid var(--accent);outline-offset:4px}
.wx-page .wx-node.running>rect{fill:#203440;stroke:#94bdd5}
.wx-page .wx-node.waiting>rect,.wx-page .wx-node.partial>rect{fill:#322f23;stroke:#d7b779}
.wx-page .wx-node.partial .wx-code{fill:#d7b779}
.wx-page .wx-node.review>rect{fill:#302b40;stroke:#c5b3dc}
.wx-page .wx-node.ready>rect{fill:#1d3029;stroke:#80af9d}
.wx-page .wx-node.accepted>rect{fill:#29382a;stroke:#bbd3a6}
.wx-page .wx-node.accepted .wx-code{fill:#bbd3a6}
.wx-page .wx-node.paused>rect{fill:#20282c;stroke:var(--quiet);stroke-dasharray:10 4}
.wx-page .wx-node.unknown>rect{stroke-dasharray:2 5}
.wx-page .wx-node.review-wait>rect{fill:#242b30;stroke:#c0cbd1;stroke-dasharray:none}
.wx-page .wx-node.review>rect{stroke:var(--review)}
.wx-page .wx-node.accepted>rect{stroke:var(--accepted)}
.wx-page .wx-node.delivered>rect{stroke-dasharray:none;fill-opacity:1}
.wx-page .wx-node.recorded>rect,.wx-page .wx-node.unknown>rect,.wx-page .wx-node.delivered>rect{fill:#202b2e;stroke:#8c999b}
.wx-page .wx-node.recorded .wx-code{fill:#b7c3c5}
.wx-page .wx-edge.unknown{stroke:#8c999b;stroke-dasharray:none}
.wx-page .wx-edge.problem-source{stroke:#8c999b;stroke-dasharray:2 7}
.wx-page .wx-edge.pending{stroke:#d7b779;stroke-dasharray:none}
.wx-page .wx-input-gate.unknown rect,.wx-page .wx-input-gate.mixed rect{stroke:#8c999b;fill:#1a2428}
.wx-page .wx-input-gate text{fill:#c6d1d1;font:13px "Segoe UI",sans-serif;stroke:none}
.wx-page .wx-input-gate.rejected rect{stroke:#cf8c86;fill:#2e2527}.wx-page .wx-input-gate.rejected text{fill:#cf8c86}
.wx-page .wx-and{stroke:#8c999b}.wx-page .wx-and-label{fill:#b7c3c5}
.wx-page .wx-source-reader{width:min(900px,90vw);height:80vh;max-height:85vh;padding:22px;background:#172125;color:#e5eeeb;border:1px solid #607c76;border-radius:10px;overflow:auto}.wx-page .wx-source-reader::backdrop{background:#0009}.wx-page .wx-source-reader header{display:flex;gap:8px;position:sticky;top:-22px;padding:12px 0;background:#172125}.wx-page .wx-source-reader p{overflow-wrap:anywhere}.wx-page .wx-source-reader pre{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.7 "Segoe UI","Microsoft YaHei",sans-serif}.wx-page .wx-source-reader h2{font-size:22px}.wx-page .wx-source-reader mark{background:#36574a;color:inherit}.wx-page .wx-source-actions{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0}.wx-page .wx-source-actions button{font-size:12px}
'''

WORKSTREAM_EXPERIENCE_MODEL_JS = r'''
function experienceCardStatus(n){
 if(n.overview)return n.status;
 if(n.manual_closure?.status==='closed'&&!['running','waiting','partial'].includes(n.visual))return '已关闭';
 // The card has one primary status; full independent axes remain in details.
 if(n.visual==='paused'&&n.runtime_display?.reliable)return n.runtime_display.label;
 if(n.visual==='unknown'&&['尚未开始','部分交付'].includes(n.delivery_display?.label))return n.delivery_display.label;
 return {running:'进行中',partial:'部分受阻',waiting:'受阻',review:'待验收','review-wait':'待审阅',accepted:'已验收',ready:'已交付',delivered:'已交付',recorded:'部分交付','partial-delivery':'部分交付',planned:'尚未开始',rejected:'待返工',paused:'未在执行',history:'历史记录',unknown:'待核对'}[n.visual]||'待核对';
}
function experienceInputStatus(e){return {ready:'✓ 已就绪','recorded-available':'✓ 已有可用记录',waiting:'Ⅱ 等待交付',rejected:'× 体验未通过',unknown:'? 输入待核对',mixed:'◐ 各项状态不同'}[e.readiness]||'? 输入待核对'}
function experienceEdgeLabel(e){if(e.kind==='module')return e.members.length+' 条跨模块记录';if(e.historical_view)return [...new Set((e.members||[e]).map(m=>m.label))].join(' / ')+'\n来源版本中的输入关系';return (e.members||[e]).map(m=>m.label+'\n'+(['condition','planned-condition','depends_on'].includes(m.kind)?experienceInputStatus(m):(m.status||'来源记录'))).join('\n')}
function connected(ids,edges,seeds){const allowed=new Set(ids),seen=new Set(seeds.filter(id=>allowed.has(id))),queue=[...seen];while(queue.length){const id=queue.shift();for(const e of edges){const other=e.from===id?e.to:e.to===id?e.from:null;if(other&&allowed.has(other)&&!seen.has(other)){seen.add(other);queue.push(other)}}}return seen}
function experienceView(model,state){
 const lookup=new Map(model.nodes.map(n=>[n.id,n])),allEdges=model.edges,history=state.tab==='history';
 const incident=new Set(model.historical_incident_ids||allEdges.filter(e=>e.kind!=='planned-condition').flatMap(e=>[e.from,e.to]));
 const isolated=new Set(model.nodes.filter(n=>!n.planned_work&&!incident.has(n.id)&&!(n.source?.history_relation_count>0)).map(n=>n.id));
 if(history&&state.sub==='module'&&!state.module&&!state.query){const modules=model.modules.map(m=>({...m,module:m.id,code:m.code,status:m.count+' 个图中条目',visual:'module',overview:true}));const byPair=new Map();for(const e of allEdges.filter(e=>e.kind!=='unresolved-reference')){const a=lookup.get(e.from)?.module,b=lookup.get(e.to)?.module;if(a&&b&&a!==b){const key=JSON.stringify([a,b]);if(!byPair.has(key))byPair.set(key,{id:'module:'+key,from:a,to:b,kind:'module',label:'跨模块记录',stage:'',status:'',members:[]});byPair.get(key).members.push(e.id)}}return{nodes:modules,edges:[...byPair.values()],outside:[],overview:true}}
 let ids=new Set(history?model.nodes.map(n=>n.id):model.nodes.filter(n=>n.current&&!n.historical&&!n.hosted_work_items?.length||n.work_items?.length).map(n=>n.id));
 let edges=history?allEdges.map(e=>e.kind==='planned-condition'?{...e,kind:'package-history-reference',historical_view:true,group:null}:e):allEdges.filter(e=>['condition','depends_on','planned-condition'].includes(e.kind));
 const moduleFocused=history&&state.sub==='module'&&Boolean(state.module);
 if(moduleFocused){
  // Only primary-module identities seed the default view. Context never seeds another hop.
  const seeds=new Set(model.nodes.filter(n=>n.module===state.module).map(n=>n.id)),baseEdges=edges.filter(e=>seeds.has(e.from)||seeds.has(e.to)),baseIds=new Set([...seeds,...baseEdges.flatMap(e=>[e.from,e.to])]);
  const extraSeeds=new Set(),query=state.query.toLowerCase();
  if(query)for(const n of model.nodes)if((n.id+' '+n.code+' '+n.title).toLowerCase().includes(query))extraSeeds.add(n.id);
  if(state.selection?.kind==='node'&&lookup.has(state.selection.id))extraSeeds.add(state.selection.id);
  const visibleEdges=edges.filter(e=>seeds.has(e.from)||seeds.has(e.to)||extraSeeds.has(e.from)||extraSeeds.has(e.to)||state.selection?.kind==='edge'&&state.selection.id===e.id);
  ids=new Set([...baseIds,...extraSeeds,...visibleEdges.flatMap(e=>[e.from,e.to])]);
  const visibleNodes=model.nodes.filter(n=>ids.has(n.id));
  return{nodes:visibleNodes,edges:visibleEdges.filter(e=>lookup.has(e.from)&&lookup.has(e.to)),outside:visibleNodes.filter(n=>!seeds.has(n.id)).map(n=>n.id),overview:false,moduleFocused:true,moduleCount:seeds.size,extraCount:visibleNodes.filter(n=>!baseIds.has(n.id)).length,extraEdgeCount:visibleEdges.filter(e=>!seeds.has(e.from)&&!seeds.has(e.to)).length,isolatedIds:[],collapsed:[]};
 }
 if(state.query){const q=state.query.toLowerCase(),hits=model.nodes.filter(n=>(n.id+' '+n.code+' '+n.title).toLowerCase().includes(q)).map(n=>n.id);ids=new Set(hits);for(const e of edges)if(hits.includes(e.from)||hits.includes(e.to)){ids.add(e.from);ids.add(e.to)}}
 if(!history){const consumers=new Set(ids);for(const e of edges)if(consumers.has(e.to))ids.add(e.from);if(state.showCheck)for(const n of model.nodes)if(!n.current&&!n.historical)ids.add(n.id)}
 if(state.focus?.kind==='chain')for(const id of state.focus.ids||[])if(lookup.has(id))ids.add(id);
 if(state.selection?.kind==='node'&&lookup.has(state.selection.id))ids.add(state.selection.id);
 if(state.selection?.kind==='edge'){const edge=allEdges.find(e=>e.id===state.selection.id);if(edge){ids.add(edge.from);ids.add(edge.to)}}
 const isolatedIds=[...ids].filter(id=>isolated.has(id)),collapsed=[];
 if(!history){
  // Evidence controls visibility only. Never remove identities or history from model.
  const reading=new Set(state.query?[...ids]:[]);
  if(state.focus?.kind==='chain')for(const id of state.focus.ids||[])reading.add(id);
  if(state.focus?.kind==='node')reading.add(state.focus.id);
  if(state.selection?.kind==='node')reading.add(state.selection.id);
  if(state.workSelection)for(const id of model.work_items.find(w=>w.id===state.workSelection)?.display_ids||[])reading.add(id);
  const selectedEdge=state.selection?.kind==='edge'?allEdges.find(e=>e.id===state.selection.id):null;
  if(selectedEdge){reading.add(selectedEdge.from);reading.add(selectedEdge.to)}
  for(const id of ids)if(lookup.get(id)?.operation_visibility?.can_collapse&&!reading.has(id)){ids.delete(id);collapsed.push(id)}
 }
 if(history&&!state.showIsolated&&!state.query){const preserve=new Set(state.focus?.kind==='chain'?state.focus.ids:state.focus?.kind==='node'?[state.focus.id]:[]);if(state.selection?.kind==='node')preserve.add(state.selection.id);for(const id of isolatedIds)if(!preserve.has(id)){ids.delete(id);collapsed.push(id)}}
 const visibleNodes=model.nodes.filter(n=>ids.has(n.id));
 return{nodes:visibleNodes,edges:edges.filter(e=>ids.has(e.from)&&ids.has(e.to)),outside:[],overview:false,isolatedIds,collapsed};
}
function experienceLayoutInput(view){
 const wrap=(text,max)=>{const result=[];let line='',width=0;for(const c of String(text)){const w=c.charCodeAt(0)>255?2:1;if(width+w>max){result.push(line);line='';width=0}line+=c;width+=w}if(line)result.push(line);return result};
 const cards=view.nodes.map(n=>{const note=wrap((view.outside.includes(n.id)?'外部上下文 · ':'')+(n.current_note||(n.overview?'点击展开任务与关系':'已有记录；当前进度见详情。')),34);return{...n,lines:wrap(n.title,view.overview?20:22),notes:note.length>1?[note[0].slice(0,-1)+'…']:note}});const children=cards.map(n=>({id:n.id,width:view.overview?220:248,height:96+n.lines.length*24,ports:[],layoutOptions:{'elk.portConstraints':'FIXED_SIDE'}}));
 const operators=[],groups=new Map();for(const e of view.edges)if(e.group){if(!groups.has(e.group))groups.set(e.group,[]);groups.get(e.group).push(e)}
 for(const [key,edges]of groups){if(edges.length<2||edges.some(e=>e.to!==edges[0].to||e.stage!==edges[0].stage))continue;const id='__and__:'+key;operators.push({id,group:key,to:edges[0].to});children.push({id,width:8,height:Math.max(64,edges.length*28),ports:[],layoutOptions:{'elk.portConstraints':'FIXED_SIDE'}})}
 const lookup=new Map(children.map(n=>[n.id,n])),edges=[];
 function add(id,from,to,relation,label){const a=lookup.get(from),b=lookup.get(to);if(!a||!b)throw Error('缺少关系端点');const out=id+'::out',into=id+'::in';a.ports.push({id:out,width:4,height:4,layoutOptions:{'elk.port.side':'EAST'}});b.ports.push({id:into,width:4,height:4,layoutOptions:{'elk.port.side':'WEST'}});const lines=label?label.split('\n').flatMap(s=>wrap(s,22)):[];edges.push({id,sources:[out],targets:[into],relation,labels:lines.length?[{id:id+'::label',text:lines.join('\n'),width:160,height:14+lines.length*22}]:[]})}
 for(const e of view.edges){const op=operators.find(o=>o.group===e.group);add(e.id,e.from,op?op.id:e.to,e.id,experienceEdgeLabel(e))}
 for(const op of operators)add(op.id,op.id,op.to,null,'');
 return{cards,operators,graph:{id:'workgraph',layoutOptions:{'elk.algorithm':'layered','elk.direction':'RIGHT','elk.edgeRouting':'ORTHOGONAL','elk.padding':'[top=40,left=28,bottom=28,right=28]','elk.spacing.nodeNode':'40','elk.layered.spacing.nodeNodeBetweenLayers':'56','elk.layered.spacing.edgeEdgeBetweenLayers':'28','elk.separateConnectedComponents':view.overview?'false':'true'},children,edges}};
}
function experienceInputGates(view,result){return (result.edges||[]).flatMap(line=>{const e=view.edges.find(e=>e.id===line.relation),p=line.sections?.at(-1)?.endPoint;return e&&['condition','planned-condition','depends_on'].includes(e.kind)&&p?[{id:e.id,state:e.readiness||'unknown',x:p.x-16,y:p.y}]:[]})}
function experienceEdgeClass(e){return !e?'':e.historical_view?'package-history-reference':e.kind==='unresolved-reference'?'problem-source':['condition','planned-condition','depends_on'].includes(e.kind)?({ready:'ready','recorded-available':'ready',waiting:'pending',rejected:'rejected',mixed:'mixed'}[e.readiness]||'unknown'):''}
'''


WORKSTREAM_EXPERIENCE_JS = WORKSTREAM_EXPERIENCE_MODEL_JS + r'''
(()=>{'use strict';const page=document.getElementById('workstream-relation-graph');if(!page||page.dataset.wxInitialized)return;page.dataset.wxInitialized='true';
const model=JSON.parse(page.querySelector('[data-wx-source]').textContent),q=s=>page.querySelector(s),all=s=>[...page.querySelectorAll(s)],nodes=new Map(model.nodes.map(n=>[n.id,n])),edges=new Map(model.edges.map(e=>[e.id,e]));
// The shared loader owns delivery status; keep its successful label honest about this source mode.
let liveSourceNode=null;
function labelLiveSource(){const node=q('[data-wg-live-status]');if(!node)return;const prefix=model.source_mode==='fixed-authority'?'固定版本预览 · 快照已载入':model.source_mode==='committed-integration-ref'?'最新已发布来源':'来源待核对 · 快照已载入';if(node.textContent.startsWith('当前已发布快照'))node.textContent=prefix+node.textContent.slice('当前已发布快照'.length);else if(page.dataset.wgDeliveryState==='refreshing'&&node.textContent.startsWith('上次快照，尚未核实更新'))node.textContent='正在更新，当前保留上次快照'+node.textContent.slice('上次快照，尚未核实更新'.length)}
const liveSourceText=new MutationObserver(labelLiveSource);
function bindLiveSource(){const node=q('[data-wg-live-status]');if(node!==liveSourceNode){liveSourceText.disconnect();liveSourceNode=node;if(node)liveSourceText.observe(node,{childList:true,characterData:true,subtree:true})}labelLiveSource()}
const liveSourceMount=new MutationObserver(bindLiveSource);liveSourceMount.observe(page,{childList:true,attributes:true,attributeFilter:['data-wg-delivery-state','data-wg-cache-state']});bindLiveSource();
const state={tab:'execution',sub:'lineage',module:null,query:'',language:'en',focus:null,selection:null,workSelection:null,showCheck:false,showIsolated:false,zoom:1},viewport=q('[data-wg-viewport]'),svg=q('[data-wx-svg]'),inspector=q('[data-wx-inspector]');let revision=0,layout=null,currentView=null,drag=null;const viewPositions=new Map();
const el=(tag,cls,text)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e},se=(tag,attrs={},text)=>{const e=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const[k,v]of Object.entries(attrs))e.setAttribute(k,String(v));if(text!==undefined)e.textContent=text;return e};
const activate=(e,fn)=>{e.addEventListener('click',fn);e.addEventListener('keydown',k=>{if(k.key==='Enter'||k.key===' '){k.preventDefault();fn()}})};
// Presentation only: never infer package activity from a shared executor.
const motionMedia=window.matchMedia('(prefers-reduced-motion: reduce)'),motionAbort=new AbortController();
let motionPaused=false,motionVisible=false,motionLeaving=false,motionCount=0;
// Structural drawing is not evidence of activity. Only a finite transition owns RAF.
let structure=null,structureFrame=null,structureRaf=null,structureLast=null,structureFallback=false;
const inheritedEntry=document.getElementById('workstream-relation-graph-previous')?.__orreryGraphRuntime?.captureStructure?.();
const entryViewKey=()=>JSON.stringify([state.tab,state.tab==='history'?state.sub:null,state.tab==='history'&&state.sub==='module'?state.module:null]);
let entrySeen=Boolean(inheritedEntry?.entered),entryPending=entrySeen?Boolean(inheritedEntry?.pendingEntry):true,entryPageVisible=Boolean(inheritedEntry?.shown),entryView=inheritedEntry?.view||entryViewKey();
const clamp=t=>Math.max(0,Math.min(1,t)),smooth=t=>{t=clamp(t);return t*t*(3-2*t)},mix=(a,b,t)=>a+(b-a)*t;
const sceneKey=()=>JSON.stringify([state.tab,state.sub,state.module,state.query,state.language,state.showCheck]);
function scene(result){
 const ns={},es={},owners=new Map();
 for(const n of result.children||[]){ns[n.id]={x:n.x,y:n.y,w:n.width,h:n.height,opacity:1};for(const p of n.ports||[])owners.set(p.id,n.id)}
 for(const e of result.edges||[]){const s=e.sections?.length===1?e.sections[0]:null,from=owners.get(e.sources?.[0]),to=owners.get(e.targets?.[0]);es[e.id]={id:e.id,relation:e.relation,from,to,points:s?[s.startPoint,...s.bendPoints||[],s.endPoint].map(p=>({...p})):null,label:e.labels?.[0]?{x:e.labels[0].x,y:e.labels[0].y}:null,reveal:1};}
 return{key:sceneKey(),width:result.width,height:result.height,nodes:ns,edges:es,modelIds:model.nodes.map(n=>n.id),modelEdges:model.edges.map(e=>e.id)};
}
function routeShape(points){if(!points||points.length<2)return null;const axes=[];for(let i=1;i<points.length;i++){const a=points[i-1],b=points[i];if(a.y===b.y)axes.push('H');else if(a.x===b.x)axes.push('V');else return null}return axes.join('')}
function stopStructure(){if(structureRaf!==null)cancelAnimationFrame(structureRaf);structureRaf=null;structureLast=null}
function structureSample(t){
 const {from:a,to:b,morph}=structure,u=smooth(t),ns={},es={};
 for(const [id,n]of Object.entries(b.nodes)){const old=a?.nodes[id],v=old?u:smooth((t-.12)/.88);ns[id]={...n,x:morph?mix(old?.x??n.x-24,n.x,v):n.x,y:morph?mix(old?.y??n.y,n.y,v):n.y,opacity:old?mix(old.opacity??1,1,u):v};}
 for(const [id,e]of Object.entries(b.edges)){
  const old=a?.edges[id];let points=e.points?.map(p=>({...p}));
  if(points&&morph){if(old?.points)points=points.map((p,i)=>({x:mix(old.points[i].x,p.x,u),y:mix(old.points[i].y,p.y,u)}));
   const source=ns[e.from],target=ns[e.to],finalSource=b.nodes[e.from],finalTarget=b.nodes[e.to];
   if(source&&target){for(const [index,n,final]of [[0,source,finalSource],[points.length-1,target,finalTarget]]){const local={x:e.points[index].x-final.x,y:e.points[index].y-final.y};const oldNode=a?.nodes[index===0?e.from:e.to],oldPoint=old?.points?.[index];points[index]={x:n.x+(oldNode&&oldPoint?mix(oldPoint.x-oldNode.x,local.x,u):local.x),y:n.y+(oldNode&&oldPoint?mix(oldPoint.y-oldNode.y,local.y,u):local.y)}}
    if(points.length>2){points[1].y=points[0].y;points[points.length-2].y=points.at(-1).y}
   }
  }
  es[id]={...e,points,reveal:old?mix(old.reveal??1,1,u):smooth((t-.18)/.82),label:old?.label&&e.label?{x:mix(old.label.x,e.label.x,u),y:mix(old.label.y,e.label.y,u)}:e.label};
 }
 return{...b,nodes:ns,edges:es};
}
function drawStructure(frame,final=false){
 structureFrame=frame;const target=structure?.to||frame;
 for(const g of svg.querySelectorAll('[data-wx-layout-node],[data-wx-port-owner]')){const id=g.dataset.wxLayoutNode||g.dataset.wxPortOwner,n=frame.nodes[id],end=target.nodes[id];if(!n||!end)continue;g.setAttribute('transform',`translate(${n.x-end.x} ${n.y-end.y})`);g.style.opacity=String(n.opacity*(g.classList.contains('is-muted')?.16:1));if(final){g.removeAttribute('transform');g.style.removeProperty('opacity')}}
 for(const g of svg.querySelectorAll('[data-wx-layout-edge]')){
  const e=frame.edges[g.dataset.wxLayoutEdge],end=target.edges[g.dataset.wxLayoutEdge];if(!e||!end)continue;
  if(e.points){const d=e.points.map((p,i)=>(i?'L':'M')+p.x+','+p.y).join(' ');for(const path of g.querySelectorAll('path.wx-edge,path.wx-edge-hit,path.wx-flow-segment'))path.setAttribute('d',d);const mask=svg.querySelector('[data-wx-reveal-path="'+CSS.escape(e.id)+'"]');if(mask){mask.setAttribute('d',d);mask.setAttribute('stroke-dashoffset',1000*(1-e.reveal))}}
  for(const path of g.querySelectorAll('path.wx-edge')){path.style.markerEnd=e.reveal<.985?'none':'';if(final)path.removeAttribute('mask')}
  for(const label of g.querySelectorAll('.wx-edge-label-button')){label.style.opacity=String(e.reveal);if(e.label&&end.label)label.setAttribute('transform',`translate(${e.label.x-end.label.x} ${e.label.y-end.label.y})`);if(final){label.style.removeProperty('opacity');label.removeAttribute('transform')}}
 }
 for(const gate of svg.querySelectorAll('[data-wx-input-gate]')){const e=Object.values(frame.edges).find(e=>e.relation===gate.dataset.wxInputGate),end=e&&target.edges[e.id];if(!e?.points||!end?.points)continue;const p=e.points.at(-1),q=end.points.at(-1);gate.setAttribute('transform',`translate(${p.x-q.x} ${p.y-q.y})`);gate.style.opacity=String(clamp((e.reveal-.8)/.2));if(final){gate.removeAttribute('transform');gate.style.removeProperty('opacity')}}
 if(final)svg.querySelectorAll('[data-wx-reveal-mask]').forEach(m=>m.remove());
}
function finishStructure(){if(!structure)return;stopStructure();drawStructure(structure.to,true);structure=null;}
function syncStructure(){
 if(!structure)return;
 if(motionMedia.matches){finishStructure();return}
 if(!motionVisible||motionLeaving||document.hidden||motionPaused||!page.isConnected||page.dataset.wgLayoutReady!=='true'){stopStructure();return}
 if(structureRaf===null)structureRaf=requestAnimationFrame(structureTick);
}
function structureTick(now){
 structureRaf=null;if(!structure)return;
 if(structure.entry){entrySeen=true;entryPending=false}
 const delta=structureLast===null?0:Math.max(0,now-structureLast);structureLast=now;structure.elapsed=Math.min(900,structure.elapsed+delta);drawStructure(structureSample(structure.elapsed/900));
 if(structure.elapsed>=900){finishStructure();updateMotion()}else syncStructure();
}
function beginStructure(result){
 const previous=document.getElementById('workstream-relation-graph-previous')?.__orreryGraphRuntime?.captureStructure?.();
 if(entryView!==entryViewKey()){entryView=entryViewKey();entryPending=true}
 const entering=entryPending;
 // Rebuilding offscreen is not a played entrance. Keep pending until visible RAF.
 const from=entering?(structure?.entry&&structure.to.key===sceneKey()?structureFrame:null):(previous?.frame||structureFrame),to=scene(result),same=from?.key===to.key;
 const added=same&&(to.modelIds.some(id=>!from.modelIds.includes(id))||to.modelEdges.some(id=>!from.modelEdges.includes(id)));
 stopStructure();structure=null;structureFallback=false;
 if(motionMedia.matches||!entering&&from&&!added){structureFrame=to;if(motionMedia.matches){entrySeen=true;entryPending=false}return}
 if(previous)motionPaused=Boolean(previous.paused);
 let morph=true;
 for(const [id,n]of Object.entries(to.nodes)){const old=from?.nodes[id];if(old&&(old.w!==n.w||old.h!==n.h))morph=false}
 for(const [id,e]of Object.entries(to.edges)){const shape=routeShape(e.points),old=from?.edges[id];if(!shape||!/^H(?:VH)*$/.test(shape)||old&&routeShape(old.points)!==shape||!to.nodes[e.from]||!to.nodes[e.to])morph=false;
  if(e.points?.length===2&&to.nodes[e.from]&&to.nodes[e.to]){const s=to.nodes[e.from],t=to.nodes[e.to],a=from?.nodes[e.from]||s,b=from?.nodes[e.to]||t;if(a.y-s.y!==b.y-t.y)morph=false}}
 structureFallback=!morph;structure={from,to,morph,elapsed:0,entry:entering};
 let index=0;const defs=svg.querySelector('defs');
 for(const g of svg.querySelectorAll('[data-wx-layout-edge]')){const e=to.edges[g.dataset.wxLayoutEdge];if(!e?.points)continue;const id='wx-reveal-'+(page.dataset.wgDeliveryGeneration||'local')+'-'+revision+'-'+index++,mask=se('mask',{id,maskUnits:'userSpaceOnUse',x:-100,y:-100,width:Math.max(to.width,from?.width||0)+200,height:Math.max(to.height,from?.height||0)+200,'data-wx-reveal-mask':''}),path=se('path',{fill:'none',stroke:'white','stroke-width':20,pathLength:1000,'stroke-dasharray':'1000 1000','data-wx-reveal-path':e.id});mask.append(path);defs.append(mask);for(const p of g.querySelectorAll('path.wx-edge'))p.setAttribute('mask','url(#'+id+')')}
 drawStructure(structureSample(0));syncStructure();
}
function observeEntry(){
 // Staging inherits visibility from the previous live article; it is not navigation.
 if(page.classList.contains('wg-hydration-offscreen'))return;
 const shown=page.isConnected&&page.getClientRects().length>0&&getComputedStyle(page).visibility!=='hidden';
 if(shown&&!entryPageVisible)entryPending=true;
 entryPageVisible=shown;
 if(shown&&entryPending&&layout&&page.dataset.wgLayoutReady==='true'&&!structure?.entry){beginStructure(layout);paintMotion()}
}
function replayEntry(){if(!layout||motionMedia.matches||page.dataset.wgLayoutReady!=='true')return;finishStructure();entryPending=true;motionPaused=false;beginStructure(layout);paintMotion()}
function commitScene(fragment){
 // Retain keyed interactive groups and line paths, including their focus/listeners.
 const key=e=>e.dataset?.wxLayoutNode?'n:'+e.dataset.wxLayoutNode:e.dataset?.wxLayoutEdge?'e:'+e.dataset.wxLayoutEdge:e.dataset?.wxInputGate?'g:'+e.dataset.wxInputGate:null;
 const focused=document.activeElement,focusGroup=focused?.closest('[data-wx-layout-node],[data-wx-layout-edge],[data-wx-input-gate]'),focusKey=focusGroup&&svg.contains(focusGroup)?key(focusGroup):null,focusIndex=focusGroup?[...focusGroup.querySelectorAll('[role=button]')].indexOf(focused):-1;
 const prior=new Map([...svg.children].map(e=>[key(e),e]).filter(([k])=>k));
 for(const next of [...fragment.children]){const old=prior.get(key(next));if(!old)continue;
  for(const a of [...old.attributes])if(!next.hasAttribute(a.name))old.removeAttribute(a.name);for(const a of next.attributes)old.setAttribute(a.name,a.value);
  const oldPaths=[...old.querySelectorAll('path.wx-edge')],newPaths=[...next.querySelectorAll('path.wx-edge')];newPaths.forEach((p,i)=>{const retained=oldPaths[i];if(!retained)return;for(const a of [...retained.attributes])retained.removeAttribute(a.name);for(const a of p.attributes)retained.setAttribute(a.name,a.value);p.replaceWith(retained)});
  old.replaceChildren(...next.childNodes);next.replaceWith(old);
 }
 svg.replaceChildren(fragment);
 if(focusKey){const group=[...svg.children].find(e=>key(e)===focusKey),target=focusIndex<0?group:group?.querySelectorAll('[role=button]')[focusIndex];target?.focus({preventScroll:true})}
}
const motionControls=el('span','wx-motion-controls'),motionButton=el('button',null,'暂停动效'),motionReplay=el('button',null,'重播入场'),motionNote=el('small',null,'状态示意，非实时数据传输');
motionButton.type='button';motionReplay.type='button';motionReplay.dataset.wxReplayEntry='';motionReplay.onclick=replayEntry;motionControls.append(motionButton,motionReplay,motionNote);q('[data-wx-fit]').after(motionControls);
const motionStyle=el('style');motionStyle.textContent=`
.wx-motion-controls{display:flex;align-items:center;gap:8px;flex-wrap:wrap;color:var(--mut)}
.wx-flow-segment{fill:none;stroke-width:3.5;stroke-linecap:round;pointer-events:none;stroke-dasharray:18 982;animation:wx-flow 3.6s linear infinite;animation-play-state:paused;visibility:hidden}
.wx-page[data-wx-motion=running] .wx-flow-segment{animation-play-state:running;visibility:visible}
@keyframes wx-flow{from{stroke-dashoffset:18}to{stroke-dashoffset:-1000}}
@media(prefers-reduced-motion:reduce){.wx-flow-segment{animation:none!important;display:none!important}}
`;page.append(motionStyle);
function motionActivity(n){
 if(!n||n.historical||model.status!=='ready')return false;
 if(n.planned_work){const ids=n.execution_task_ids||[],host=ids.length===1?nodes.get(ids[0]):null;return Boolean(host&&host.hosted_work_items?.length===1&&motionActivity(host))}
 const raw=n.source||{};return Boolean(n.current&&['running','partial'].includes(n.visual)&&raw.runtime_condition==='active'&&raw.session_state==='current'&&raw.evidence_freshness==='current'&&raw.scope_status==='current'&&!n.observations?.source_conflicts?.length);
}
function motionReady(e){return Boolean(e&&['condition','planned-condition'].includes(e.kind)&&e.readiness==='ready'&&(!e.members||e.members.every(m=>motionReady(m))))}
function updateMotion(){
 syncStructure();
 motionReplay.disabled=motionMedia.matches||!layout||page.dataset.wgLayoutReady!=='true';
 const execution=state.tab==='execution';motionControls.hidden=false;
 page.dataset.wxMotion=execution&&motionVisible&&!motionLeaving&&!document.hidden&&!motionPaused&&!motionMedia.matches&&!structure?'running':'stopped';
 motionButton.disabled=motionMedia.matches||motionCount===0&&!structure;motionButton.textContent=motionPaused?'继续动效':'暂停动效';motionButton.setAttribute('aria-pressed',String(motionPaused));
 motionNote.textContent=structure?'入场绘制 · 不表示任务运行或输入就绪'+(motionPaused?' · 已暂停':''):!execution?'历史视图呈现 · 非实时运行，不表示新增任务'+(motionMedia.matches?' · 已遵循系统低动效':''):'状态示意，非实时数据传输 · '+(motionMedia.matches?'已遵循系统低动效':!motionCount?'无可靠当前推进依据，保持静态':motionPaused?'已暂停':motionCount+' 处当前活动');
 if(structureFallback)motionNote.textContent+=' · 拓扑变化采用最终正交线路';
}
function paintMotion(){
 motionCount=0;if(state.tab!=='execution'){updateMotion();return}
 for(const group of svg.querySelectorAll('[data-wg-edge-group]')){
  const edge=currentView.edges.find(e=>e.id===group.dataset.wgEdgeGroup);
  if(!motionReady(edge)||!motionActivity(nodes.get(edge.from)))continue;
  // Stop before any incomplete AND group: no partial-ready success flow.
  if(edge.group&&currentView.edges.some(e=>e.to===edge.to&&e.group===edge.group&&!motionReady(e)))continue;
  const paths=group.querySelectorAll('path.wx-edge');if(paths.length!==1)continue;
  const path=paths[0],stroke=getComputedStyle(path).stroke;
  group.insertBefore(se('path',{d:path.getAttribute('d'),pathLength:1000,class:'wx-flow-segment',stroke,'aria-hidden':'true'}),path.nextSibling);motionCount++;
 }
 // An active source with blocked/unknown outputs gets only a small card rail.
 for(const group of svg.querySelectorAll('[data-wg-node-id]')){
  const n=nodes.get(group.dataset.wgNodeId);if(!motionActivity(n))continue;
  const rect=group.querySelector('rect');if(!rect)continue;
  const x=Number(rect.getAttribute('x')),y=Number(rect.getAttribute('y')),w=Number(rect.getAttribute('width'));
  group.append(se('path',{d:'M'+(x+14)+','+(y+3)+'L'+(x+w-14)+','+(y+3),pathLength:1000,class:'wx-flow-segment',stroke:getComputedStyle(rect).stroke,'aria-hidden':'true'}));motionCount++;
 }
 updateMotion();
}
motionButton.onclick=()=>{motionPaused=!motionPaused;updateMotion()};
const motionObserver=new IntersectionObserver(entries=>{motionVisible=entries.some(e=>e.isIntersecting);observeEntry();updateMotion()});motionObserver.observe(viewport);
const entryObserver=new MutationObserver(observeEntry);entryObserver.observe(page,{attributes:true,attributeFilter:['class','style','hidden']});
window.addEventListener('hashchange',()=>queueMicrotask(observeEntry),{signal:motionAbort.signal});
document.addEventListener('visibilitychange',updateMotion,{signal:motionAbort.signal});
window.addEventListener('pagehide',()=>{motionLeaving=true;updateMotion()},{signal:motionAbort.signal});
window.addEventListener('pageshow',()=>{motionLeaving=false;updateMotion()},{signal:motionAbort.signal});
motionMedia.addEventListener('change',updateMotion,{signal:motionAbort.signal});
const motionRemoval=new MutationObserver(()=>{if(!page.isConnected){stopStructure();entryObserver.disconnect();motionObserver.disconnect();liveSourceText.disconnect();liveSourceMount.disconnect();motionRemoval.disconnect();motionAbort.abort()}});motionRemoval.observe(document.documentElement,{childList:true,subtree:true});
q('[data-wx-nav-toggle]').onclick=()=>document.body.classList.toggle('wx-navigation-open');
const moduleLabel=id=>{const m=model.modules.find(m=>m.id===id);return !m||m.code==='UNMAPPED'?'未标注':state.language==='zh'?m.title:m.code};
const moduleChips=n=>{const extra=(n.additional||[]).filter(id=>id!==n.module),limit=state.language==='zh'?0:2;return moduleLabel(n.module)+(extra.slice(0,limit).length?' · '+extra.slice(0,limit).map(moduleLabel).join(' / '):'')+(extra.length>limit?' +'+(extra.length-limit):'')};
const workItems=new Map((model.work_items||[]).map(w=>[w.id,w]));
const operationStatus=model.task_operations||{},operationStatusText={
 'not-configured':'正式操作记录未配置；当前仍显示已有作者与任务来源。',
 unavailable:'正式操作记录暂不可读；未创建授权或替换现有来源。',
 stale:'正式操作记录已过期；保留上次可读快照，不作为当前批准。',
 partial:'部分正式来源可用；失效来源单独待核对，不据此判断没有消费者。',
 ready:'正式操作记录 · 历史只读；当前消费者范围仍待核对。'};
q('[data-wx-operation-status]').textContent=(operationStatus.status==='ready'&&operationStatus.consumer_domain?.completeness==='complete'?'正式操作记录 · 历史只读；当前已登记消费者域已核对，收起资格另按完整收尾判断。':operationStatusText[operationStatus.status]||operationStatusText.unavailable)+(operationStatus.pending_operations?.length?' '+operationStatus.pending_operations.length+' 项操作尚未完成，不计入交付或收尾。':'');
if(operationStatus.sources?.length)q('[data-wx-operation-status]').textContent+=' 来源：'+operationStatus.sources.map(s=>s.slot_id+' '+(s.fresh?'可用':'待核对')).join('；');
function operationDetails(parent,item){
 const entries=item.operation_records||[];if(!entries.length)return;
 const host=el('details');host.dataset.wxDisclosure='technical-operations:'+item.id;host.append(el('summary',null,'技术详情 · 交付证据与历史'));parent.append(host);
 host.append(el('h3',null,'正式操作记录'),el('p','wx-source-caption','历史只读，不授予当前执行或源码写入权限；未知消费者仍保留锚点。'));
 const progress=item.operation_progress;if(progress){host.append(el('p',null,'记录中的进度：'+Object.values(progress.axes).join(' · ')));if(!progress.eligible)host.append(el('p',null,'当前绑定或来源待核对；以上仅保留记录内容，不作为完成结论。'));}
 const visibility=item.operation_visibility;if(visibility)host.append(el('p','wx-source-caption',visibility.can_collapse?'已完整收尾，当前已登记域没有仍需的消费者；查看期间暂留，退出查看后可收起，身份与关系保留在任务演化。':visibility.consumer_status==='present'?'当前仍有消费者需要此交付，保留锚点。':'尚无完整收起依据，继续保留。'));
 const authored=item.authored_display;if(authored){const previous=el('details');previous.dataset.wxDisclosure='authored-progress:'+item.id;previous.append(el('summary',null,'作者兼容观察（独立保留）'),el('p',null,authored.status||'未提供'));if(authored.axes)previous.append(el('p',null,Object.values(authored.axes).join(' · ')));if(authored.current_note)previous.append(el('p',null,authored.current_note));host.append(previous);}
 if(item.runtime_status)host.append(el('p','wx-source-caption','运行观察（独立来源）：'+item.runtime_status));
 const names={bind:'绑定',delivery:'交付','technical-review':'技术审阅','technical-acceptance':'技术验收','acceptance-policy':'验收责任绑定',feedback:'反馈',rework:'返工',close:'收尾',reopen:'重开','acceptance-carry-forward':'验收沿用'};
 for(const entry of entries){const r=entry.record,section=el('section','wx-package-detail');
  section.append(el('p',null,entry.status==='stale'?'上次可读记录 · 已过期':r.closed?'已有包级收尾记录':'包级记录未收尾'),el('p','wx-source-caption','注册版本 '+r.registry_revision+' · Plan '+r.authority_sha.slice(0,12)+' · 完整回执至 '+(entry.cursor?.revision??'?')));
  if(entry.conflicts.length)section.append(el('p',null,'当前绑定或作者来源存在差异，卡片标为待核对；双方版本见依据。'));
  if(r.delivery)section.append(el('p',null,'交付：'+r.delivery.delivery_ref+' · '+(r.delivery.head_oid||r.delivery.artifact_sha256)+' · '+(r.delivery.completeness==='complete'?'完整范围':'部分范围')));
  const decisions=[...new Set((r.acceptance||[]).map(a=>a.decision))];if(decisions.length)section.append(el('p',null,'覆盖范围反馈：'+decisions.map(d=>({accepted:'接受',rejected:'拒绝','changes-requested':'要求修改',conflicted:'存在冲突',unverified:'未核实'}[d]||d)).join(' / ')));
  if(entry.read_source)section.append(el('p','wx-source-caption','读取来源：'+entry.read_source.slot_id+' · 记录游标 '+(entry.read_source.record_cursor?.revision??entry.read_source.cursor?.revision??'待核对')+(entry.read_source.history_only?' · 仅保留上次历史，不代表当前有效':'')));
  const verdict={passed:'通过',pending:'尚未齐备',failed:'未通过',revoked:'已撤销',conflict:'冲突','not-required':'按责任不要求',unconfigured:'未配置',accepted:'已接受',unverified:'未核实','changes-requested':'要求返工',rejected:'拒绝'};
  for(const a of r.acceptance_state||[]){const box=el('details');box.append(el('summary',null,(a.coverage?.scope_ref||'范围待核对')+' · '+({technical:'技术验收',user:'用户体验',both:'技术与用户均需'}[a.responsibility]||'责任未配置')));box.append(el('p',null,'技术验收：'+(verdict[a.technical?.status]||'待核对')),el('p',null,'用户体验：'+(a.responsibility==='technical'&&a.user?.status==='unverified'?'按既定责任不要求；无用户接受记录':verdict[a.user?.status]||'待核对')),el('p','wx-source-caption','交付版本：'+(a.coverage?.version||'待核对')+' · 责任版本：'+(a.policy?.revision??'未配置')));if(a.technical?.assessment_refs?.length)box.append(el('p','wx-source-caption','技术证据：'+a.technical.assessment_refs.join('、')));if(a.user?.feedback_refs?.length)box.append(el('p','wx-source-caption','用户反馈：'+a.user.feedback_refs.join('、')));section.append(box);}
  if(entry.migration_applicability){const m=entry.migration_applicability;section.append(el('p',null,entry.display_eligible&&entry.binding_role==='migration-applicable'?'旧身份保留 · 已核实当前精确范围适用':'迁移适用尚未核实 · 保留历史，不作为当前结论'),el('p','wx-source-caption','迁移：'+(m.migration_id||'待核对')+' · '+(m.status||'unknown')));if(m.reasons?.length)section.append(el('p','wx-source-caption','适用核对：'+m.reasons.join('、')));}
  for(const a of r.acceptance_state||[]){const technical=a.technical||{},authority=technical.technical_authority;if(!authority)continue;const box=el('details');box.append(el('summary',null,(a.coverage?.scope_ref||'范围待核对')+' · 验收决策来源'));
   box.append(el('p',null,({central:'中央技术验收',solo:'Solo 自验（非独立审阅）'}[authority.mode]||'验收权限待核对')+' · '+(authority.assessor_ref||'验收者待核对')),el('p','wx-source-caption','授权依据：'+(authority.approval_ref||'待核对')+' · '+(authority.approval_sha||'')));
   for(const d of technical.decisions||[]){const p=d.decision_provenance||{},recorder=d.recorder||{};box.append(el('p',null,'实际决策时间：'+(p.decided_at||'待核对')),el('p','wx-source-caption','决策会话：'+(p.decision_session_ref||'待核对')+' · 主机：'+(p.decision_host_ref||'待核对')),el('p','wx-source-caption','记录执行者：'+(recorder.actor_ref||'待核对')+' · 会话：'+(recorder.session_ref||'待核对')+' · 主机：'+(recorder.host_ref||'待核对')),el('p','wx-source-caption','决策依据：'+(p.decision_source?.ref||'待核对')+' · '+(p.decision_source?.sha256||'')),el('p','wx-source-caption',d.trust_class==='independent-author-attested'?'来源：独立作者核实；不代表人工签字或独立审阅':'来源信任类别待核对'));}section.append(box);}
  if(r.task_review_requirement){const t=r.task_review_requirement;section.append(el('p','wx-source-caption','任务审阅要求：'+({'explicitly-replaced':'精确范围已显式替代（原要求保留）','native-satisfied':'原生审阅条件已满足',missing:'审阅条件未满足','not-required':'该任务不要求'}[t.status]||'待核对')));}
  if(r.closure_current)section.append(el('p',null,(entry.status==='ready'&&entry.display_eligible&&['current','migration-applicable'].includes(entry.binding_role)?'当前收尾效力：':'历史快照收尾结论（非当前效力）：')+({valid:'有效',invalidated:'已失效，历史保留',unknown:'待核对',none:'未收尾'}[r.closure_current.status]||'待核对')));
  const timeline=el('details');timeline.dataset.wxDisclosure='operations:'+r.binding_ref;timeline.append(el('summary',null,'交付、反馈与收尾历史 · '+entry.events.length+' 条'));
  for(const event of entry.events)timeline.append(el('p',null,'v'+event.revision+' · '+(names[event.kind]||event.kind)+' · '+(event.recorded_at||'')));
  section.append(timeline);sourceDetails(section,'operation-source:'+r.binding_ref,entry);host.append(section);
 }
}
const sourceDialog=q('[data-wx-source-reader]'),sourceStack=[],sourceCache=new Map();let sourceSerial=0,sourceReturnFocus=null;
function closeSource(){sourceSerial++;sourceDialog.close();sourceReturnFocus?.focus({preventScroll:true});}
function paintSource(frame){const doc=frame.doc;q('[data-wx-source-title]').textContent=doc.title;q('[data-wx-source-version]').textContent=doc.kind+' · '+(frame.latest?'最新版本（仅供查看，不替换执行依据）':'任务绑定版本')+' · '+doc.sha.slice(0,12)+' · '+doc.path;
 const body=q('[data-wx-source-body]');body.replaceChildren();let code=null,anchor=null;for(const line of doc.markdown.split('\n')){if(line.startsWith('```')){if(code){body.append(code);code=null}else code=el('pre');continue}if(code){code.textContent+=line+'\n';continue}const marker=line.match(/^<a id="([A-Za-z0-9._-]+)"><\/a>\s*$/);if(marker){const point=el('span');if(marker[1]===(frame.anchor||doc.anchor))anchor=point;body.append(point);continue}const heading=line.match(/^(#{1,6})\s+(.+)$/);body.append(el(heading?'h3':'p',null,heading?heading[2]:line));}if(code)body.append(code);
 const links=q('[data-wx-source-links]');links.replaceChildren();for(const link of doc.related_decisions||[]){const b=el('button',null,link.label);b.onclick=()=>openSource(frame.work,link.path,frame.latest,link.anchor);links.append(b)}q('[data-wx-source-back]').disabled=sourceStack.length<2;q('[data-wx-source-latest]').disabled=frame.latest;q('[data-wx-source-latest]').onclick=()=>openSource(frame.work,frame.path,true,frame.anchor);sourceDialog.scrollTop=frame.scroll||0;if(anchor&&!frame.scroll)anchor.scrollIntoView({block:'center'});}
async function openSource(work,path=work.plan_source.path,latest=false,anchor=''){if(!sourceDialog.open){sourceReturnFocus=document.activeElement;sourceStack.length=0;sourceDialog.showModal();}if(sourceStack.length)sourceStack.at(-1).scroll=sourceDialog.scrollTop;const serial=++sourceSerial;q('[data-wx-source-title]').textContent='正在读取来源文档';q('[data-wx-source-version]').textContent=latest?'正在读取最新版本；不会替换执行依据':'正在读取任务绑定版本';q('[data-wx-source-body]').replaceChildren();q('[data-wx-source-links]').replaceChildren();const query=new URLSearchParams({plan_id:work.plan_id,package_id:work.package_id,bound_sha:work.plan_source.sha,path,version:latest?'latest':'bound'}),key=query.toString();
 try{let doc=sourceCache.get(key);if(!doc){const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),20000);try{const response=await fetch('/api/v1/docs/source?'+query,{cache:'no-store',signal:controller.signal});doc=await response.json();if(!response.ok)throw Error(doc.error||'来源读取失败');sourceCache.set(key,doc)}finally{clearTimeout(timeout)}}if(serial!==sourceSerial||!sourceDialog.open)return;const frame={work,path,latest,anchor,doc,scroll:0};sourceStack.push(frame);paintSource(frame);}catch(error){if(serial!==sourceSerial)return;q('[data-wx-source-title]').textContent='这份来源暂不可读';const messages={'source-session-eight-document-limit':'本次阅读已达到8份不同来源上限。','source-document-256k-limit':'文档超过256 KiB上限，未截断显示。','source-missing-or-nonregular-document':'该绑定版本没有可安全读取的文档。','source-binding-no-longer-published':'图的来源版本已更新，请关闭后重新选择工作项。','source-path-not-authorized':'该文档不在当前工作项授权来源内。'};q('[data-wx-source-body]').append(el('p',null,messages[error.message]||'读取失败：'+error.message));q('[data-wx-source-back]').disabled=!sourceStack.length;}}
q('[data-wx-source-close]').onclick=closeSource;sourceDialog.addEventListener('keydown',e=>{if(e.key==='Escape')e.stopPropagation()});sourceDialog.addEventListener('cancel',()=>{sourceSerial++;sourceReturnFocus?.focus({preventScroll:true})});q('[data-wx-source-back]').onclick=()=>{sourceSerial++;if(sourceStack.length>1)sourceStack.pop();if(sourceStack.length)paintSource(sourceStack.at(-1));};
function sourceActions(host,work){if(!work.plan_source)return;const actions=el('div','wx-source-actions'),plan=el('button',null,'查看实施计划');plan.onclick=()=>openSource(work);actions.append(plan);for(const link of work.plan_source.related_decisions||[]){const b=el('button',null,link.label);b.onclick=()=>openSource(work,link.path,false,link.anchor);actions.append(b)}host.append(actions);if(work.purpose_basis==='progress-compatibility')host.append(el('p','wx-source-caption','用途来源：旧进度记录兼容摘要；Plan尚无对应用途段落。'));}
function packageHistoryDetails(parent,item){let host=parent;if(!item.planned_work)return;operationDetails(host,item);const history=state.tab==='history',navigation=el('div','wx-source-actions'),link=el('button',null,history?'在执行图定位':'在任务演化中查看');link.onclick=()=>void changeView(history?'execution':'history','lineage',{kind:'node',id:item.id});navigation.append(link);host.append(navigation);if(!history||item.operation_records?.length)return;
 host=el('details');host.dataset.wxDisclosure='historical-sources:'+item.id;host.append(el('summary',null,'技术详情 · 历史来源与收录依据'));parent.append(host);
 host.append(el('h3',null,'收录状态'),el('p',null,'收尾未登记。以下为已有来源记录，不是已关闭快照；已交付或已验收不会自动作为收尾。'));
 for(const id of item.work_items||[]){const work=workItems.get(id);if(!work)continue;const source=work.plan_source||{};host.append(el('p','wx-source-caption','用途/Plan绑定版本：'+(source.sha?.slice(0,12)||'版本缺失')+' · '+(source.path||work.scope_ref)+' · '+(source.anchor||'未提供段落锚点')));const rows=work.progress?.observations||[];if(rows.length){const disclosure=el('details');disclosure.dataset.wxDisclosure='package-observations:'+id;disclosure.append(el('summary',null,'已有交付与验收观察 · '+rows.length+' 条'));for(const row of rows){disclosure.append(el('p',null,'观察 v'+row.observation_revision+' · '+(row.recorded_at||'时间见来源')),el('p',null,(DELIVERY_TEXT[row.delivery_state]||row.delivery_state)+' · '+(ACCEPTANCE_TEXT[row.acceptance_state]||row.acceptance_state)),el('p',null,row.current_note||''));}host.append(disclosure)}}
 const legacyIds=item.execution_task_ids||[];if(legacyIds.length){const legacy=el('details');legacy.append(el('summary',null,'身份与来源 · 历史关联'));for(const id of legacyIds){const task=nodes.get(id);if(!task)continue;const button=el('button','wx-list-button','旧编号：'+task.code+' · '+task.title);button.onclick=()=>void changeView('history','lineage',{kind:'node',id});legacy.append(button)}host.append(legacy)}
}
const DELIVERY_TEXT={'not-started':'尚未开始',partial:'部分交付',delivered:'已交付',unknown:'交付待核对'},ACCEPTANCE_TEXT={'not-requested':'尚未提请验收',pending:'验收安排待核对','rework-requested':'体验未通过 · 待返工',accepted:'已有接受记录',unknown:'验收待核对'};
async function changeView(tab,sub=state.sub,target=null){const key=state.tab==='history'?'history:'+state.sub:'execution',next=tab==='history'?'history:'+sub:'execution';if(key===next&&!target){replayEntry();return}
 const savedState={module:state.module,query:state.query,zoom:state.zoom,focus:state.focus?JSON.parse(JSON.stringify(state.focus)):null,selection:state.selection?{...state.selection}:null,workSelection:state.workSelection};viewPositions.set(key,{state:savedState,x:viewport.scrollLeft,y:viewport.scrollTop});
 const carry=target||(tab==='history'&&sub==='lineage'&&state.selection?.kind==='node'&&nodes.get(state.selection.id)?.planned_work?{...state.selection}:null),saved=viewPositions.get(next);close();state.tab=tab;state.sub=sub;Object.assign(state,saved?.state||{module:null,query:'',focus:null,selection:null,workSelection:null});if(carry){state.query='';state.selection=carry;state.focus={...carry};state.workSelection=carry.kind==='node'?nodes.get(carry.id)?.work_items?.[0]||null:null;}
 const pending=render(()=>{if(saved&&!carry){viewport.scrollLeft=saved.x;viewport.scrollTop=saved.y}else anchorFocus()}),serial=revision;await pending;if(serial!==revision)return;if(state.selection)detail(state.selection.kind,state.selection.id);
}
function workPurpose(host,item){for(const key of item.work_items||[]){const w=workItems.get(key);if(!w)continue;host.append(el('p','wx-source-caption','工作包编号：'+w.package_id));if(w.purpose)host.append(el('p','wx-purpose',w.purpose));else host.append(el('p','wx-source-caption','用途摘要尚未提供，原计划见身份与来源。'));sourceActions(host,w)}}
function sessionDetails(host,item){
 host.append(el('h3',null,'关联会话'));
 const ids=[...new Set(item.planned_work?(item.work_items||[]).flatMap(key=>workItems.get(key)?.task_ids||[]):[item.id])];
 const labels={missing:'尚无会话绑定',stale:'绑定已过期，待核对','wrong-identity':'绑定身份不匹配',ambiguous:'会话映射有歧义，待核对'};
 if(!ids.length)host.append(el('p','wx-source-caption','尚无会话绑定'));
 for(const id of ids){const rows=model.session_associations?.[id]||[{status:'missing'}];for(const row of rows){
  if(row.status!=='available'){host.append(el('p','wx-source-caption',labels[row.status]||'会话绑定待核对'));continue}
  const section=el('section','wx-package-detail');section.append(el('p',null,row.adapter+' · '+row.session_id.slice(0,12)),el('p','wx-source-caption','本地绑定记录 · 未支持跳转；不代表正在执行或已完成。'));
  const input=el('input');input.readOnly=true;input.value=row.adapter+' / '+row.session_id;input.setAttribute('aria-label','会话定位信息');input.style.maxWidth='100%';const copy=el('button',null,'复制定位信息');copy.onclick=async()=>{try{await navigator.clipboard.writeText(input.value);copy.textContent='已复制'}catch{input.focus();input.select();copy.textContent='请复制选中的定位信息'}};section.append(input,copy);host.append(section);
 }}
}
function scopeSummary(host,title,rows,empty){host.append(el('h3',null,title));if(!rows.length){host.append(el('p','wx-source-caption',empty));return}const names=rows.filter(r=>r.label),unknown=rows.length-names.length;for(const row of names.slice(0,3))host.append(el('p',null,row.label));if(unknown)host.append(el('p','wx-source-caption',unknown+' 项范围尚无明确名称，精确引用见技术详情。'));if(names.length>3){const more=el('details');more.append(el('summary',null,'其余 '+(names.length-3)+' 项'));for(const row of names.slice(3))more.append(el('p',null,row.label));host.append(more)}}
function workDetails(host,item){
 if(item.manual_closure){const c=item.manual_closure;host.append(el('p',null,c.status==='closed'?'本批历史项已人工关闭':'人工关闭记录已保留，当前范围待核对'),el('p','wx-source-caption','人工关闭依据：'+c.authority_ref+' · '+c.closed_at));}
 host.append(el('p',null,item.status));if(item.runtime_display?.reason)host.append(el('p','wx-source-caption',item.runtime_display.reason));
 if(item.acceptance_display){host.append(el('p',null,'验收：'+item.acceptance_display.label));if(item.acceptance_display.reason)host.append(el('p','wx-source-caption',item.acceptance_display.reason));if(item.acceptance_display.basis==='author-recorded')host.append(el('p','wx-source-caption','作者观察，非正式验收操作'+(item.acceptance_display.candidate_oid?' · 版本 '+item.acceptance_display.candidate_oid.slice(0,12):'')));}
 const summary=item.delivery_summary,progress=item.operation_progress;
 if(summary?.available){scopeSummary(host,'已交范围',summary.delivered,'尚无已交范围');scopeSummary(host,'仍未交范围',summary.remaining,progress?.delivery==='delivered'?'本次绑定范围已交齐；不代替验收或收尾。':'剩余范围待核对。');if(progress?.axes?.acceptance)host.append(el('p','wx-source-caption',progress.axes.acceptance));}
 else if(summary)host.append(el('p','wx-source-caption',summary.note));
 else if(item.planned_work)host.append(el('p','wx-source-caption','尚无可核对的分范围交付清单；已有包级观察保留在技术详情。'));
 for(const key of item.work_items||[]){const w=workItems.get(key);if(!w)continue;const section=el('details');section.dataset.wxPackage=key;section.dataset.wxDisclosure='work:'+key;section.append(el('summary',null,'技术详情 · 工作包来源与原始观察'),el('pre',null,JSON.stringify(w,null,2)));host.append(section)}
}
function selectWork(id){const w=workItems.get(id);if(!w)return;state.tab='execution';state.query='';state.workSelection=id;const node=w.display_ids[0];state.focus={kind:'node',id:node};detail('node',node);void render().then(()=>{if(state.workSelection!==id||state.selection?.kind!=='node'||state.selection.id!==node)return;anchorFocus();q('[data-wx-detail]').querySelector('[data-wx-package="'+CSS.escape(id)+'"]')?.scrollIntoView({block:'nearest'})})}
function sourceDetails(parent,key,value){const details=el('details');details.dataset.wxDisclosure=key;details.append(el('summary',null,'身份与来源'),el('pre',null,JSON.stringify(value,null,2)));parent.append(details)}
function dependencies(host,id,outgoing){const groups=new Map();for(const link of model.edges.filter(e=>outgoing?e.from===id:e.to===id)){const other=outgoing?link.to:link.from;if(!groups.has(other))groups.set(other,[]);groups.get(other).push(...(link.members||[link]))}if(!groups.size){host.append(el('p','wx-source-caption',outgoing?'暂无已知下游':'暂无已列前置'));return}for(const[other,items]of groups){const n=nodes.get(other),section=el('section','wx-dependency'),button=el('button',null,(n?.title||'未命名工作'));button.onclick=()=>selectNode(other);section.append(button);const descriptions=new Set();for(const e of items){const w=e.kind==='planned-condition'?workItems.get(e.source.producer_package):null;const description=e.label+' — '+(state.tab==='history'?'来源记录 · '+(e.stage||'原阶段见依据'):experienceInputStatus(e));if(descriptions.has(description))continue;descriptions.add(description);section.append(el('p',null,description))}host.append(section)}}
function taskDeliveryDetails(parent,item){if(!item.deliveries?.length)return;const host=el('details');host.dataset.wxDisclosure='task-deliveries:'+item.id;host.append(el('summary',null,'技术详情 · '+item.deliveries.length+' 条任务级交付'));parent.append(host);for(const delivery of item.deliveries||[]){const d=delivery.payload||{},section=el('section','wx-package-detail'+(d.result==='failed'?' rework':'')),name={preview:'预览',validation:'验证',integration:'整合'}[d.kind]||'任务';section.append(el('p',null,name+'交付记录 · '+({available:'已提供',passed:'已通过',failed:'未通过',observed:'已有观察',unknown:'结果待核对'}[d.result]||'结果见依据')),el('p','wx-source-caption','任务级交付，不自动覆盖关联的所有工作包。'));sourceDetails(section,'delivery:'+delivery.event_id,delivery);host.append(section)}}
function moduleRelation(id){return experienceView(model,{...state,tab:'history',sub:'module',module:null,query:''}).edges.find(e=>e.id===id)}
function readableIdentity(kind,id){return kind==='module-edge'?moduleRelation(id):kind==='node'?nodes.get(id):edges.get(id)}
function moduleRelationCard(id){
 const relation=moduleRelation(id);if(!relation){close();return false}
 const members=relation.members.map(key=>edges.get(key)).filter(Boolean),identities=new Set(members.flatMap(e=>[e.from,e.to])),host=q('[data-wx-detail]'),name=id=>model.modules.find(m=>m.id===id)?.title||'未映射模块';
 state.selection={kind:'module-edge',id};state.focus={kind:'module-edge',id};host.replaceChildren();
 host.append(el('small',null,'跨模块记录 · 简要情况'),el('h2',null,name(relation.from)+' → '+name(relation.to)),el('p','wx-purpose',relation.members.length+' 条记录 · 涉及 '+identities.size+' 个任务/工作项'),el('p','wx-source-caption','按已有记录方向汇总，不代表模块整体依赖或当前已就绪。'));
 const row=(parent,e)=>{const section=el('section','wx-dependency');section.append(el('p',null,(nodes.get(e.from)?.title||e.from)+' → '+(nodes.get(e.to)?.title||e.to)),el('p','wx-source-caption',e.label||'关系记录'));parent.append(section)};
 members.slice(0,4).forEach(e=>row(host,e));
 if(members.length>4){const more=el('details');more.append(el('summary',null,'展开其余 '+(members.length-4)+' 条记录'));members.slice(4).forEach(e=>row(more,e));host.append(more)}
 const actions=el('div','wx-source-actions');for(const module of [relation.from,relation.to]){const button=el('button',null,'查看'+name(module));button.type='button';button.onclick=()=>{close();state.focus=null;state.module=module;void render()};actions.append(button)}host.append(actions);inspector.hidden=false;focusPaint();return true;
}
function detail(kind,id){if(kind==='module-edge')return moduleRelationCard(id);const item=kind==='node'?nodes.get(id):edges.get(id);if(!item){close();return false}state.selection={kind,id};const host=q('[data-wx-detail]');host.replaceChildren();host.append(el('small',null,kind==='node'?(item.planned_work?'工作包 · 只读记录':'任务 · 只读记录'):'交付与关系 · 只读依据'));
 if(kind==='node'){host.append(el('h2',null,item.title),el('p','wx-source-caption',moduleChips(item)+(item.planned_work?' · 工作包':'')));workPurpose(host,item);host.append(el('h3',null,'当前推进与交付'));workDetails(host,item);sessionDetails(host,item);packageHistoryDetails(host,item);taskDeliveryDetails(host,item);host.append(el('h3',null,'前置输入'));dependencies(host,id,false);host.append(el('h3',null,'下游工作'));dependencies(host,id,true);sourceDetails(host,'node:'+id,{旧编号:item.planned_work?null:item.code,历史关联:item.execution_task_ids||[id],source:item.source,observations:item.observations})}
 else if(state.tab==='history'&&item.kind==='planned-condition'){host.append(el('h2',null,item.label),el('p',null,'来源版本中的计划输入关系；不是当前执行门或收尾证明。'));for(const member of item.members||[item]){host.append(el('p',null,member.label+' · '+(member.stage||'阶段见来源')));sourceDetails(host,'package-edge:'+member.id,member.source)}}
 else{const producer=nodes.get(item.from),consumer=nodes.get(item.to);host.append(el('h2',null,item.label),el('h3',null,'谁需要这份交付'),el('p',null,(consumer?.title||item.to)+' 需要 '+(producer?.title||item.from)+' 的输入。'),el('p',null,item.stage+' · '+item.status));if(item.kind==='condition'){if(item.group)host.append(el('p',null,'AND：这些已列出的输入需要共同满足；未知输入仍待核对。'))}if(item.members){for(const e of item.members){const w=workItems.get(e.source?.producer_package);host.append(el('p',null,w?w.package_id+' · '+w.label+' — '+w.status:e.label+' · '+e.stage+' · '+e.status))}}sourceDetails(host,'edge:'+id,item.members||item.source)}
 if(kind==='edge'&&item.kind==='unresolved-reference'){host.querySelector('h3').textContent='原记录中的父级引用';host.querySelector('p').textContent=item.source.source_workstream_id+' 引用 '+item.source.target_workstream_id}
 if(kind==='edge'&&item.history?.length){host.append(el('h3',null,'持久历史：核实与当前适用分开'));for(const event of item.history){const confirmed=event.evidence_status==='confirmed'||event.evidence?.status==='confirmed';host.append(el('p',null,'版本 '+event.revision+' · '+event.recorded_at+' · '+(confirmed?'当时已核实':'当时未核实')+' · '+event.lifecycle+' · 来源 '+event.origin+' / '+event.actor_kind),el('p',null,'源版本 '+(event.evidence?.source_head_oid||'Unknown')+'；父版本 '+(event.evidence?.target_head_oid||'Unknown')),el('p',null,event.reason||''));sourceDetails(host,'history:'+event.event_id,event)}host.append(el('p',null,'历史核实不等于当前可执行；后续取消、失效或纠错不抹去旧记录，也不恢复其当前效力。'))}
 inspector.hidden=false;focusPaint();return true;
}
function close(){state.selection=null;state.workSelection=null;if(state.focus?.kind==='module-edge')state.focus=null;inspector.hidden=true;q('[data-wx-detail]').replaceChildren();focusPaint()}
function renderModuleSelection(){if(!currentView?.moduleFocused)return;const x=viewport.scrollLeft,y=viewport.scrollTop;void render(()=>{viewport.scrollLeft=x;viewport.scrollTop=y})}
function closeSelection(){close();if(state.tab==='execution'){if(['node','edge'].includes(state.focus?.kind))state.focus=null;void render()}else if(currentView?.moduleFocused){state.focus=null;renderModuleSelection()}}
function selectNode(id){state.workSelection=null;if(currentView?.overview){close();state.module=id;state.focus=null;void render();return}const item=nodes.get(id);state.workSelection=item?.work_items?.length===1?item.work_items[0]:null;state.focus={kind:'node',id};detail('node',id);renderModuleSelection();focusPaint()}
function selectEdge(id){state.workSelection=null;const e=edges.get(id);if(!e){if(currentView?.overview)moduleRelationCard(id);return}state.focus={kind:'edge',id};detail('edge',id);renderModuleSelection();focusPaint()}
function focusPaint(){if(!currentView)return;let seed=[];if(state.focus?.kind==='node')seed=[state.focus.id];else if(state.focus?.kind==='edge'){const e=edges.get(state.focus.id);seed=e?[e.from,e.to]:[]}else if(state.focus?.kind==='chain')seed=state.focus.ids||[];const direct=e=>seed.includes(e.from)||seed.includes(e.to),keep=state.focus?.workLine?new Set(seed):currentView.moduleFocused?new Set([...seed,...currentView.edges.filter(direct).flatMap(e=>[e.from,e.to])]):connected(currentView.nodes.map(n=>n.id),currentView.edges,seed),has=seed.length>0;all('[data-wg-node-id]').forEach(e=>{const id=e.dataset.wgNodeId;e.classList.toggle('is-muted',has&&!keep.has(id));e.classList.toggle('is-selected',state.selection?.kind==='node'&&state.selection.id===id)});all('[data-wg-edge-group]').forEach(e=>{const edge=currentView.edges.find(v=>v.id===e.dataset.wgEdgeGroup);e.classList.toggle('is-muted',has&&edge&&(state.focus?.workLine?!keep.has(edge.from)||!keep.has(edge.to):currentView.moduleFocused?!direct(edge):!keep.has(edge.from)&&!keep.has(edge.to)));e.classList.toggle('is-selected',state.selection?.kind==='edge'&&state.selection.id===edge?.id)});q('[data-wx-global]').disabled=!state.focus&&!state.selection&&!state.query}
function scale(){if(!layout)return;svg.setAttribute('width',Math.max(1,layout.width)*state.zoom);svg.setAttribute('height',Math.max(1,layout.height)*state.zoom);q('[data-wx-zoom-label]').textContent=Math.round(state.zoom*100)+'%'}
function anchorFocus(){if(!layout||!state.focus)return;const f=state.focus,e=f.kind==='edge'?edges.get(f.id):null,ids=f.kind==='chain'?f.ids:f.kind==='node'?[f.id]:e?[e.from,e.to]:[],boxes=layout.children.filter(n=>ids.includes(n.id));if(!boxes.length)return;viewport.scrollLeft=Math.max(0,Math.min(...boxes.map(n=>n.x))*state.zoom-24);viewport.scrollTop=Math.max(0,Math.min(...boxes.map(n=>n.y))*state.zoom-24)}
function list(view){const host=q('[data-wx-list]');host.replaceChildren();for(const n of view.nodes){const b=el('button','wx-list-button',n.code+' · '+n.title+' · '+n.status);b.type='button';b.onclick=()=>selectNode(n.id);host.append(b)}for(const e of view.edges){const b=el('button','wx-list-button',e.label+'：'+(nodes.get(e.from)?.code||e.from)+' → '+(nodes.get(e.to)?.code||e.to)+' · '+e.stage);b.type='button';b.onclick=()=>selectEdge(e.id);host.append(b)}}
async function render(){const serial=++revision;page.dataset.wgLayoutReady='false';viewport.hidden=false;q('[data-wg-layout-failure]').hidden=true;currentView=experienceView(model,state);q('[data-wx-history-note]').hidden=state.tab!=='history'||!currentView.nodes.some(n=>n.planned_work);refreshChains();list(currentView);all('[data-wx-tab]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.wxTab===state.tab)));all('[data-wx-sub]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.wxSub===state.sub)));q('[data-wx-history]').hidden=state.tab!=='history';q('[data-wx-back]').hidden=!(state.tab==='history'&&state.sub==='module'&&state.module);q('[data-wx-search]').value=state.query;q('[data-wx-language]').value=state.language;
 const scopeNote=q('[data-wx-module-scope]');scopeNote.hidden=!currentView.moduleFocused;scopeNote.textContent=currentView.moduleFocused?moduleLabel(state.module)+' · 本模块 '+currentView.moduleCount+' 项 · 外部上下文 '+currentView.outside.length+' 项。默认仅内部与一跳关系；'+(state.query||state.selection?'搜索/选中按需一跳：额外 '+currentView.extraCount+' 项、'+currentView.extraEdgeCount+' 条外部关系。':'点击任务查看直接上下游。')+'完整脉络见「任务演化」。':'';q('[data-wx-global]').textContent=currentView.moduleFocused?'清除局部聚焦':'返回全局';
 q('[data-wx-isolated-control]').hidden=state.tab!=='history'||currentView.overview||!(currentView.isolatedIds||[]).length;q('[data-wx-isolated]').textContent=(state.showIsolated?'折叠':'展开')+'无已知关系的身份 · '+(currentView.isolatedIds||[]).length;q('[data-wx-title]').textContent=state.tab==='execution'?'当前工作与交付':state.sub==='module'?(state.module?moduleLabel(state.module)+' · 任务关系':'项目的模块结构'):'工作的来源与演化';q('[data-wx-summary]').textContent=currentView.nodes.length+' 个可读'+(currentView.overview?'模块':'图中条目')+' · '+currentView.edges.length+' 组关系'+(currentView.outside.length?' · '+currentView.outside.length+' 个跨模块上下文':'')+(state.tab==='execution'?'。缺少当前依据的工作保留在下方待核对。':'。历史依据不等于当前执行状态。');
 updateMotion();page.dataset.wxMotion='stopped';
 const referenceCount=currentView.edges.filter(e=>e.kind==='unresolved-reference').length;
 if(referenceCount)q('[data-wx-summary]').textContent=currentView.nodes.length+' 个图中条目 · '+(currentView.edges.length-referenceCount)+' 组关系 · '+referenceCount+' 条未核实父引用。引用不作为已验证关系或执行依据。';
 try{if(typeof ELK!=='function')throw Error('本地 ELK 未加载');const spec=experienceLayoutInput(currentView);const result=spec.graph.children.length?await new ELK().layout(spec.graph):{width:650,height:300,children:[],edges:[]};if(serial!==revision||!page.isConnected)return;layout=result;const fragment=document.createDocumentFragment(),defs=se('defs'),marker=se('marker',{id:'wx-arrow',viewBox:'0 0 10 10',refX:9,refY:5,markerWidth:6,markerHeight:6,orient:'auto'});marker.append(se('path',{d:'M0 0L10 5L0 10z',fill:'#86aa9d'}));defs.append(marker);fragment.append(defs);
 for(const line of result.edges||[]){const edge=currentView.edges.find(e=>e.id===line.relation);const g=se('g',{'data-wg-edge-group':edge?.id||line.id,'data-wx-layout-edge':line.id,class:'wx-edge-group'});for(const section of line.sections||[]){const points=[section.startPoint,...(section.bendPoints||[]),section.endPoint],d=points.map((p,i)=>(i?'L':'M')+p.x+','+p.y).join(' ');g.append(se('path',{d,class:'wx-edge '+experienceEdgeClass(edge),'data-wg-edge-id':edge?.id||line.id,'marker-end':'url(#wx-arrow)'}));if(edge){const hit=se('path',{d,class:'wx-edge-hit',role:'button',tabindex:0,'aria-label':edge.label+' '+(nodes.get(edge.from)?.code||edge.from)+' 到 '+(nodes.get(edge.to)?.code||edge.to)});activate(hit,()=>selectEdge(edge.id));g.append(hit)}}for(const l of line.labels||[]){const label=se('g',{class:'wx-edge-label-button',role:'button',tabindex:0,'aria-label':edge?.label||'模块关系'});l.text.split('\n').forEach((text,i)=>label.append(se('text',{x:l.x+6,y:l.y+19+i*22,class:'wx-edge-label'+(i?' wx-condition':'')},text)));if(edge)activate(label,()=>selectEdge(edge.id));g.append(label)}fragment.append(g)}
 for(const gate of experienceInputGates(currentView,result)){const g=se('g',{class:'wx-input-gate '+gate.state,role:'button',tabindex:0,'data-wx-input-gate':gate.id,'aria-label':experienceInputStatus({readiness:gate.state})+'：查看输入依据'}),x=gate.x,y=gate.y;if(['ready','recorded-available'].includes(gate.state)){g.append(se('circle',{cx:x,cy:y,r:9,class:'wx-open-gate'}),se('path',{d:'M'+(x-5)+' '+y+'l4 4l6 -8',fill:'none',stroke:'#a4ddc8','stroke-width':2}))}else{g.append(se('rect',{x:x-9,y:y-10,width:18,height:20,rx:3}));if(gate.state==='waiting'){g.append(se('line',{x1:x-3,x2:x-3,y1:y-5,y2:y+5}),se('line',{x1:x+3,x2:x+3,y1:y-5,y2:y+5}))}else{g.append(se('text',{x,y:y+5,'text-anchor':'middle'},gate.state==='rejected'?'×':gate.state==='mixed'?'◐':'?'))}}g.append(se('title',{},'仅说明此输入阶段，不代表整项任务停止或授予执行权'));activate(g,()=>selectEdge(gate.id));fragment.append(g)}
 for(const box of result.children||[]){
  const operator=spec.operators.find(o=>o.id===box.id);
  if(operator){
   const g=se('g',{'data-wx-and':operator.group,'data-wx-layout-node':box.id,role:'button',tabindex:0,'aria-label':'AND 已知输入，完整就绪待核对'});
   g.append(se('line',{x1:box.x+4,x2:box.x+4,y1:box.y,y2:box.y+box.height,class:'wx-and'}),se('text',{x:box.x-8,y:box.y-14,class:'wx-and-label'},'AND'));
   for(const p of box.ports||[])g.append(se('line',{x1:box.x+4,x2:box.x+p.x+(p.x<0?0:p.width),y1:box.y+p.y+p.height/2,y2:box.y+p.y+p.height/2,stroke:'#eac081','stroke-width':2}));
   activate(g,()=>{const member=currentView.edges.find(e=>e.group===operator.group);if(member)selectEdge(member.id)});fragment.append(g);continue;
  }
  const n=spec.cards.find(c=>c.id===box.id),g=se('g',{class:'wx-node '+n.visual+(currentView.outside.includes(n.id)?' outside':''),role:'button',tabindex:0,'data-wg-node-id':n.id,'data-wx-layout-node':box.id,'aria-label':n.code+' '+n.title+' '+n.status});
  const symbol={running:'●',partial:'◐',review:'◇',ready:'✓',accepted:'✓',waiting:'Ⅱ',planned:'○',rejected:'×',history:'◷'}[n.visual]||'◌';
  g.append(se('rect',{x:box.x,y:box.y,width:box.width,height:box.height}),se('text',{x:box.x+15,y:box.y+20,class:'wx-code'},moduleLabel(n.overview?n.id:n.module)+' / '+symbol+' '+experienceCardStatus(n)),se('title',{},n.title+' · '+n.code+' · '+n.status));
  n.lines.forEach((text,i)=>g.append(se('text',{x:box.x+15,y:box.y+46+i*24},text)));
  let chipX=box.x+15;const chipY=box.y+31+n.lines.length*24;for(const module of (n.additional||[]).filter(id=>id!==n.module)){const label=moduleLabel(module),width=[...label].reduce((sum,c)=>sum+(c.charCodeAt(0)>255?11:7),12);if(chipX+width>box.x+box.width-18){g.append(se('text',{x:box.x+box.width-24,y:chipY+14,class:'wx-meta'},'…'));break}const chip=se('g',{class:'wx-module-chip'+(module!==n.module?' secondary':'')});chip.append(se('rect',{x:chipX,y:chipY,width,height:20,rx:3}),se('text',{x:chipX+6,y:chipY+14},label),se('title',{},(model.modules.find(m=>m.id===module)?.title||'模块尚未标注')+(module===n.module?'（主模块）':'（涉及模块）')));g.append(chip);chipX+=width+6}
  const dividerY=chipY+29;g.append(se('line',{x1:box.x+15,x2:box.x+box.width-15,y1:dividerY,y2:dividerY,stroke:'#35474c'}));n.notes.forEach((text,i)=>g.append(se('text',{x:box.x+15,y:dividerY+20+i*18,class:'wx-note'},text)));
  activate(g,()=>selectNode(n.id));fragment.append(g);
  for(const p of box.ports||[])fragment.append(se('circle',{cx:box.x+p.x+p.width/2,cy:box.y+p.y+p.height/2,r:3,class:'wx-port','data-wx-port-owner':box.id}));
 }
 if(!currentView.nodes.length)fragment.append(se('text',{x:28,y:70,fill:'#a5b6b9','font-size':15},'当前没有已核实的执行身份；下方安排与待核对记录仍可阅读。'));
 for(const text of fragment.querySelectorAll('.wx-edge-label')){if(text.textContent.includes('✓'))text.style.fill='#a4ddc8';else if(text.textContent.includes('Ⅱ')||text.textContent.includes('○'))text.style.fill='#eac081';else if(text.textContent.includes('×'))text.style.fill='#cf8c86'}
 commitScene(fragment);svg.setAttribute('viewBox','0 0 '+result.width+' '+result.height);scale();page.dataset.wgLayoutReady='true';page.dataset.wgGeometryPassed=String((result.children||[]).every((a,i,ns)=>ns.every((b,j)=>i===j||a.x+a.width<=b.x||b.x+b.width<=a.x||a.y+a.height<=b.y||b.y+b.height<=a.y)));focusPaint();
 if(typeof arguments[0]==='function')arguments[0]();beginStructure(result);paintMotion();
 }catch(error){if(serial!==revision)return;stopStructure();structure=null;svg.replaceChildren();layout=null;viewport.hidden=true;motionCount=0;updateMotion();q('[data-wg-layout-failure]').hidden=false;q('[data-wx-error]').textContent=error.message;q('[data-wx-ledger]').open=true;page.dataset.wgLayoutReady='false';page.dataset.wgGeometryPassed='false'}
}
function remember(){return{...state,viewPositions:[...viewPositions],selection:state.selection?{...state.selection}:null,focus:state.focus?JSON.parse(JSON.stringify(state.focus)):null,ledger:q('[data-wx-ledger]').open,check:q('[data-wx-check]').open,coverage:q('[data-wx-coverage]').open,disclosures:all('[data-wx-disclosure][open]').map(d=>d.dataset.wxDisclosure),scrollX:viewport.scrollLeft,scrollY:viewport.scrollTop}}
async function restore(saved){let missing=false;close();viewPositions.clear();for(const [key,value]of saved.viewPositions||[])viewPositions.set(key==='history:packages'?'history:lineage':key,value);for(const key of ['tab','sub','module','query','language','zoom','showCheck'])if(saved[key]!==undefined)state[key]=saved[key];if(state.sub==='packages')state.sub='lineage';if(state.module&&!model.modules.some(m=>m.id===state.module)){state.module=null;missing=true}state.focus=saved.focus?JSON.parse(JSON.stringify(saved.focus)):null;if(state.focus){const f=state.focus,valid=f.kind==='chain'?(f.ids||[]).every(id=>nodes.has(id)):Boolean(readableIdentity(f.kind,f.id));if(!valid){state.focus=null;missing=true}}const selected=saved.selection;if(selected&&readableIdentity(selected.kind,selected.id))state.selection={kind:selected.kind,id:selected.id};else if(selected)missing=true;
 state.showIsolated=Boolean(saved.showIsolated);
 if(saved.workSelection){const work=workItems.get(saved.workSelection);if(work){state.workSelection=work.id;state.selection={kind:'node',id:work.display_ids[0]};state.focus={kind:'node',id:work.display_ids[0]};missing=false}else{state.workSelection=null;state.selection=null;state.focus=null;missing=true}}
 await render(()=>{viewport.scrollLeft=saved.scrollX||0;viewport.scrollTop=saved.scrollY||0});if(state.selection)detail(state.selection.kind,state.selection.id);q('[data-wx-ledger]').open=Boolean(saved.ledger);q('[data-wx-check]').open=Boolean(saved.check);q('[data-wx-coverage]').open=Boolean(saved.coverage);all('[data-wx-disclosure]').forEach(d=>d.open=(saved.disclosures||[]).includes(d.dataset.wxDisclosure));q('[data-wx-reading-status]').textContent=missing?' 原选中身份或关系已不在新来源，已退出对应聚焦。':'';q('[data-wx-chain]').value=state.focus?.kind==='chain'?JSON.stringify(state.focus.ids):'';
}
all('[data-wx-tab]').forEach(b=>b.onclick=()=>void changeView(b.dataset.wxTab));all('[data-wx-sub]').forEach(b=>b.onclick=()=>void changeView('history',b.dataset.wxSub));q('[data-wx-back]').onclick=()=>{state.module=null;state.query='';state.focus=null;close();void render()};q('[data-wx-global]').onclick=()=>{state.focus=null;state.query='';q('[data-wx-chain]').value='';close();void render()};q('[data-wx-close]').onclick=closeSelection;q('[data-wx-search]').oninput=e=>{state.query=e.target.value;void render()};q('[data-wx-language]').onchange=e=>{state.language=e.target.value;void render();if(state.selection)detail(state.selection.kind,state.selection.id)};q('[data-wx-retry]').onclick=()=>void render();all('[data-wx-zoom]').forEach(b=>b.onclick=()=>{state.zoom=Math.max(.3,Math.min(2,state.zoom+(b.dataset.wxZoom==='in'?.1:-.1)));scale()});q('[data-wx-fit]').onclick=()=>{if(layout){state.zoom=Math.max(.3,Math.min(1,(viewport.clientWidth-32)/layout.width));scale()}};
viewport.addEventListener('wheel',e=>{if(!e.ctrlKey)return;e.preventDefault();state.zoom=Math.max(.3,Math.min(2,state.zoom+(e.deltaY<0?.1:-.1)));scale()},{passive:false});viewport.addEventListener('pointerdown',e=>{if(e.target.closest('[role=button],button'))return;drag={x:e.clientX,y:e.clientY,left:viewport.scrollLeft,top:viewport.scrollTop};viewport.setPointerCapture(e.pointerId)});viewport.addEventListener('pointermove',e=>{if(drag){viewport.scrollLeft=drag.left+drag.x-e.clientX;viewport.scrollTop=drag.top+drag.y-e.clientY}});viewport.addEventListener('pointerup',()=>{drag=null});page.addEventListener('keydown',e=>{if(e.key==='Escape')closeSelection()});
function refreshWorkLines(){const host=q('[data-wx-lines]');host.replaceChildren();host.hidden=state.tab!=='execution'||!model.work_lines?.length;if(host.hidden)return;host.append(el('span','wx-source-caption','工作线'));for(const line of model.work_lines){const button=el('button',null,line.label);button.title=line.plan_id+' · 工作包 '+line.package_ids.join(' / ')+'；用途与总体验收边界见原计划，未提供的不推定。';button.setAttribute('aria-pressed',String(state.focus?.workLine&&JSON.stringify(state.focus.ids)===JSON.stringify(line.ids)));button.onclick=()=>{state.query='';state.workSelection=null;state.focus={kind:'chain',workLine:true,ids:[...line.ids]};close();void render().then(anchorFocus)};host.append(button)}}
function refreshChains(){refreshWorkLines();q('[data-wx-work-index]').hidden=state.tab!=='execution';all('[data-wx-work-id]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.wxWorkId===state.workSelection)));const select=q('[data-wx-chain]'),used=new Set(),links=state.tab==='history'?model.edges:model.edges.filter(e=>['condition','planned-condition'].includes(e.kind));q('[data-wx-chain-label]').hidden=Boolean(currentView?.overview||currentView?.moduleFocused);select.replaceChildren(el('option',null,'全局工作'));select.firstElementChild.value='';if(currentView?.overview||currentView?.moduleFocused)return;for(const edge of links){if(used.has(edge.from))continue;const ids=[...connected(model.nodes.map(n=>n.id),links,[edge.from])].sort();ids.forEach(id=>used.add(id));const names=ids.map(id=>nodes.get(id).code),option=el('option',null,names.slice(0,5).join(' / ')+(names.length>5?' … 共 '+names.length+' 项':''));option.value=JSON.stringify(ids);select.append(option)}if(state.focus?.kind==='chain'){const value=JSON.stringify(state.focus.ids);if(![...select.options].some(o=>o.value===value)){const option=el('option',null,'保留的聚焦身份');option.value=value;select.append(option)}select.value=value}}
q('[data-wx-chain]').onchange=e=>{state.focus=e.target.value?{kind:'chain',ids:JSON.parse(e.target.value)}:null;close();void render().then(anchorFocus)};
q('[data-wx-isolated]').onclick=()=>{state.showIsolated=!state.showIsolated;void render()};
q('[data-wx-close]').onclick=closeSelection;page.addEventListener('keydown',e=>{if(e.key==='Escape'&&currentView?.moduleFocused){state.focus=null;renderModuleSelection()}});
q('[data-wx-work-count]').textContent='全局执行安排 · '+workItems.size+' 项';for(const w of workItems.values()){const b=el('button',null,w.package_id+' · '+w.label);b.dataset.wxWorkId=w.id;b.setAttribute('aria-pressed','false');b.onclick=()=>selectWork(w.id);q('[data-wx-work-list]').append(b)}
const uncertain=model.nodes.filter(n=>!n.current&&!n.historical&&!n.planned_work);q('[data-wx-check-title]').textContent='待核对 · '+uncertain.length+' 个工作身份';for(const n of uncertain){const b=el('button','wx-list-button',n.code+' · '+n.title+' · '+n.status);b.onclick=()=>{state.workSelection=null;state.selection={kind:'node',id:n.id};state.focus={kind:'node',id:n.id};void render().then(()=>detail('node',n.id))};q('[data-wx-check-list]').append(b)}
const plans=q('[data-wx-plans]');for(const plan of model.planning.plans||[])if(plan.source_context){const context=el('details');context.append(el('summary',null,'已做准备、暂停与未放行范围 · 原文'),el('pre',null,plan.source_context));plans.append(context)}plans.append(el('p',null,'只覆盖显式配置来源；尚未发现全部有效计划。'));for(const source of model.planning.source_coverage||[])plans.append(el('p',null,source.path+' · '+({loaded:'已加载','annotation-missing':'缺少版本化注解'}[source.status]||'待核对')));for(const plan of model.planning.plans||[])for(const pack of plan.packages||[])plans.append(el('p',null,pack.label+' · '+(pack.task_ids?.length?'已关联 '+pack.task_ids.map(id=>nodes.get(id)?.code||id).join(' / '):'未映射任务身份')));if(model.missing_conditions.length)plans.append(el('p',null,model.missing_conditions.length+' 条条件缺少端点，未补造身份。'));sourceDetails(plans,'planning',{source_version:model.source_version,coverage:model.coverage,planning:model.planning});
page.__orreryGraphRuntime={state,model,remember,restore,captureStructure:()=>({frame:structureFrame?JSON.parse(JSON.stringify(structureFrame)):null,paused:motionPaused,entered:entrySeen,pendingEntry:entryPending,shown:entryPageVisible,view:entryView})};window.__orreryWorkstreamGraph=page.__orreryGraphRuntime;void render();
})();
'''


def render_workgraph_shell(panel: str, scripts: str = "") -> str:
    """New default shell, no archived console execution surfaces."""
    return ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"><title>Orrery · 工作图</title><style>'
            + WORKSTREAM_EXPERIENCE_CSS + '</style></head><body><header class="wx-header">'
            '<span class="wx-brand">Orrery<small>工作图</small></span><details class="wx-help"><summary>关于与来源</summary><div>'
            '<p>真实来源 · 只读工作图</p><p>任务、关系、模块与旧源码均保留；不在图中批准或执行。</p>'
            '<a href="/api/v1/docs/search?q=workgraph">文档只读检索 API</a><p>旧界面源码归档：3af3ae0</p>'
            '</div></details></header><main>' + panel + '</main>' + scripts + '</body></html>')
