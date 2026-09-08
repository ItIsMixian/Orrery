"""Preview-aligned, read-only workgraph. No source writers or execution controls."""
from __future__ import annotations

import copy
import json
import re
from typing import Any, Mapping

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
ACCEPTANCE_LABELS = {"not-requested": "尚未提请验收", "pending": "待验收", "rework-requested": "体验未通过 · 待返工", "accepted": "已有接受记录", "unknown": "验收待核对"}


def _progress_display(progress: Mapping[str, Any]) -> dict[str, Any]:
    row = progress.get("observation")
    if progress.get("status") != "recorded" or not row:
        return {"status": "进度来源待核对", "visual": "unknown", "current_note": "存在版本不符或冲突；已知观察保留在详情中。"}
    delivery, acceptance = row["delivery_state"], row["acceptance_state"]
    status = DELIVERY_LABELS[delivery]
    visual = {"not-started": "planned", "partial": "partial-delivery", "delivered": "ready", "unknown": "unknown"}[delivery]
    if acceptance == "rework-requested":
        status += " · 待返工"  # Rejected scope is not a failed task or a withdrawn delivery.
    elif delivery == "delivered" and acceptance == "pending":
        status += " · 待验收"
        visual = "review"
    return {"status": status, "visual": visual, "current_note": row["current_note"],
            "axes": {"delivery": DELIVERY_LABELS[delivery], "integration": INTEGRATION_LABELS[row["integration_state"]],
                     "acceptance": ACCEPTANCE_LABELS[acceptance]},
            "module": row["primary_subsystem_id"] or "unassigned", "additional": list(row["affected_subsystem_ids"])}


def _condition_readiness(item: Mapping[str, Any]) -> str:
    """Stage observation, never an execution grant; unknown is not waiting."""
    if item.get("confirmation", {}).get("effective_status") != "confirmed":
        return "unknown"
    return {"satisfied": "ready", "unsatisfied": "waiting"}.get(item.get("state"), "unknown")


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
    for plan in context.get("planning", {}).get("plans", []):
        entries = {}
        for package in plan["packages"]:
            key = "planned:" + plan["plan_id"] + ":" + package["package_id"]
            mapped = [identity for identity in package["task_ids"] if identity in nodes]
            item = {"id": key, "plan_id": plan["plan_id"], "package_id": package["package_id"],
                    "label": package["label"], "task_ids": list(package["task_ids"]),
                    "display_ids": mapped or [key], "scope_ref": package["scope_ref"],
                    "depends_on": copy.deepcopy(package["depends_on"]),
                    "status": "已关联 · 包进展待核对" if mapped else "待安排" if not package["task_ids"] else "映射身份待核对",
                    "source": {"plan_id": plan["plan_id"], "revision": plan["revision"], "declaration": copy.deepcopy(plan.get("source")),
                               "package": copy.deepcopy(package)}}
            work_items.append(item); entries[package["package_id"]] = item
            progress = progress_by_package.get((plan["plan_id"], package["package_id"]))
            if progress:
                item.update(_progress_display(progress))
                item["progress"] = copy.deepcopy(progress)
            if not mapped:
                nodes[key] = {"id": key, "code": package["package_id"], "title": package["label"],
                              "module": "unassigned", "additional": [], "status": item["status"],
                              "visual": "planned", "current": False, "historical": False,
                              "auxiliary": False, "planned_work": True, "source": item["source"], "observations": {}}
                if progress:
                    nodes[key].update(_progress_display(progress))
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
                                      "label": parent["label"] + (" · 交付" if dependency["condition"] == "delivery" else " · 接口就绪"),
                                      "stage": "安排条件", "status": "非运行放行依据",
                                      "source": {"producer_package": parent["id"], "consumer_package": item["id"],
                                                 "condition": dependency["condition"], "scope_ref": item["scope_ref"]}})
    for node in nodes.values():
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
    modules = [{"id": key, "code": MODULES.get(key, ("UNMAPPED", "未知模块"))[0],
                "title": MODULES.get(key, ("UNMAPPED", "未映射模块"))[1],
                "count": sum(n["module"] == key and not n["auxiliary"] and not n.get("planned_work") for n in nodes.values())}
               for key in sorted({n["module"] for n in nodes.values()} | {m for n in nodes.values() for m in n.get("additional", [])})]
    historical_incident = {identity for edge in projection.get("edges", [])
                           for identity in (edge.get("source_workstream_id"), edge.get("target_workstream_id")) if identity}
    historical_incident.update(identity for edge in edges if edge["kind"] != "planned-condition"
                               for identity in (edge["from"], edge["to"]))
    return {"nodes": list(nodes.values()), "edges": edges, "modules": modules, "work_items": work_items,
            "historical_incident_ids": sorted(historical_incident),
            "groups": copy.deepcopy(conditions.get("groups", [])), "missing_conditions": missing,
            "planning": copy.deepcopy(context.get("planning", {})), "coverage": copy.deepcopy(context.get("coverage", {})),
            "source_version": context.get("source_version"), "status": projection.get("status"),
            "read_only": True, "execution_capability": False}


def render_workstream_experience(projection: Mapping[str, Any]) -> str:
    source = json.dumps(build_experience_model(projection), ensure_ascii=False).replace("<", "\\u003c")
    return '''<article class="page wide on wx-page" id="workstream-relation-graph" data-wg-layout-ready="false">
<script type="application/json" data-wx-source>''' + source + '''</script>
<div class="wx-heading"><h1>工作图</h1><p>看眼前的工作，也看它的来路。</p></div>
<nav class="wx-tabs" aria-label="工作图视图"><button data-wx-tab="execution" aria-pressed="true">执行视图</button><button data-wx-tab="history" aria-pressed="false">历史脉络</button></nav>
<section class="wx-work-index" data-wx-work-index aria-label="全局执行安排"><strong data-wx-work-count></strong><div data-wx-work-list></div><p>包的安排与任务运行状态分开；已关联不代表已开始或已完成。</p></section>
<section class="wx-workspace" aria-label="工作图画布">
<div class="wx-toolbar" data-wx-history hidden><div class="wx-subtabs"><button data-wx-sub="lineage" aria-pressed="true">任务演化</button><button data-wx-sub="module" aria-pressed="false">模块结构</button></div><button data-wx-back hidden>返回模块全景</button><label>查找任务 <input data-wx-search type="search" placeholder="编号或名称"></label></div>
<div class="wx-toolbar" data-wx-isolated-control hidden><button data-wx-isolated></button><span>仅折叠完整来源中无已知关系的身份；搜索、选中及必要上下文仍保留。</span></div>
<div class="wx-toolbar"><label data-wx-chain-label>聚焦链路 <select data-wx-chain aria-label="聚焦链路"><option value="">全局工作</option></select></label><button data-wx-global>返回全局</button><span class="wx-spacer"></span><label><select data-wx-language aria-label="模块标签语言"><option value="en">模块：English</option><option value="zh">模块：中文</option></select></label><button data-wx-zoom="out" aria-label="缩小画布">−</button><span data-wx-zoom-label>100%</span><button data-wx-zoom="in" aria-label="放大画布">＋</button><button data-wx-fit>适合宽度</button></div>
<div class="wx-summary"><strong data-wx-title>当前工作与交付</strong><p data-wx-summary></p></div>
<div class="wx-canvas" data-wg-viewport tabindex="0" aria-label="可滚动工作图画布"><svg data-wx-svg role="group" aria-label="任务与交付关系"></svg></div>
<div class="wx-error" data-wg-layout-failure hidden><b>ELK 布局未完成</b><p data-wx-error></p><button data-wx-retry>重试 ELK</button><span>同事实清单仍可阅读。</span></div>
<div class="wx-legend"><span>● 蓝：执行／◐ 蓝＋黄门：部分受阻</span><span>Ⅱ 琥珀：等待输入</span><span>◇ 紫：待验收／✓ 绿：交付就绪</span><span>○ 灰虚框：未开始／◌ 灰：待核对</span><span>柔红虚线：具体交付未通过</span><span>AND：已知输入汇合</span><span>历史接续实线；未核实引用点线</span></div>
<aside class="wx-inspector" data-wx-inspector hidden aria-label="选中项说明"><button class="wx-close" data-wx-close aria-label="关闭说明">×</button><div data-wx-detail></div></aside>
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
.wx-page{--running:#89bad9;--ready:#73b29a;--review:#c2addf;--waiting:#d7ae6d;--rejected:#cf8c86;--quiet:#74838a}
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
'''


WORKSTREAM_EXPERIENCE_MODEL_JS = r'''
function connected(ids,edges,seeds){const allowed=new Set(ids),seen=new Set(seeds.filter(id=>allowed.has(id))),queue=[...seen];while(queue.length){const id=queue.shift();for(const e of edges){const other=e.from===id?e.to:e.to===id?e.from:null;if(other&&allowed.has(other)&&!seen.has(other)){seen.add(other);queue.push(other)}}}return seen}
function experienceView(model,state){
 const lookup=new Map(model.nodes.map(n=>[n.id,n])),allEdges=model.edges,history=state.tab==='history';
 const incident=new Set(model.historical_incident_ids||allEdges.filter(e=>e.kind!=='planned-condition').flatMap(e=>[e.from,e.to]));
 const isolated=new Set(model.nodes.filter(n=>!n.planned_work&&!incident.has(n.id)&&!(n.source?.history_relation_count>0)).map(n=>n.id));
 if(history&&state.sub==='module'&&!state.module&&!state.query){const modules=model.modules.map(m=>({...m,module:m.id,code:m.code,status:m.count+' 个图中条目',visual:'module',overview:true}));const byPair=new Map();for(const e of allEdges.filter(e=>!['planned-condition','unresolved-reference'].includes(e.kind))){const a=lookup.get(e.from)?.module,b=lookup.get(e.to)?.module;if(a&&b&&a!==b){const key=JSON.stringify([a,b]);if(!byPair.has(key))byPair.set(key,{id:'module:'+key,from:a,to:b,kind:'module',label:'跨模块记录',stage:'',status:'',members:[]});byPair.get(key).members.push(e.id)}}return{nodes:modules,edges:[...byPair.values()],outside:[],overview:true}}
 let ids=new Set(history?model.nodes.filter(n=>!n.planned_work).map(n=>n.id):model.nodes.filter(n=>n.current&&!n.historical||n.work_items?.length).map(n=>n.id));
 let edges=history?allEdges.filter(e=>e.kind!=='planned-condition'):allEdges.filter(e=>['condition','depends_on','planned-condition'].includes(e.kind));
 const outside=new Set();
 if(history&&state.sub==='module'&&state.module){ids=new Set(model.nodes.filter(n=>n.module===state.module).map(n=>n.id));for(const e of edges){if(ids.has(e.from)||ids.has(e.to)){if(!ids.has(e.from))outside.add(e.from);if(!ids.has(e.to))outside.add(e.to)}}for(const id of outside)ids.add(id)}
 if(state.query){const q=state.query.toLowerCase(),hits=model.nodes.filter(n=>(n.id+' '+n.code+' '+n.title).toLowerCase().includes(q)).map(n=>n.id);ids=new Set(hits);for(const e of edges)if(hits.includes(e.from)||hits.includes(e.to)){ids.add(e.from);ids.add(e.to)}}
 if(!history){const consumers=new Set(ids);for(const e of edges){if(consumers.has(e.to))ids.add(e.from);if(e.kind==='condition'){ids.add(e.from);ids.add(e.to)}}if(state.showCheck)for(const n of model.nodes)if(!n.current&&!n.historical)ids.add(n.id)}
 if(state.focus?.kind==='chain')for(const id of state.focus.ids||[])if(lookup.has(id))ids.add(id);
 if(state.selection?.kind==='node'&&lookup.has(state.selection.id))ids.add(state.selection.id);
 if(state.selection?.kind==='edge'){const edge=allEdges.find(e=>e.id===state.selection.id);if(edge){ids.add(edge.from);ids.add(edge.to)}}
 const isolatedIds=[...ids].filter(id=>isolated.has(id)),collapsed=[];
 if(history&&!state.showIsolated&&!state.query){const preserve=new Set(state.focus?.kind==='chain'?state.focus.ids:state.focus?.kind==='node'?[state.focus.id]:[]);if(state.selection?.kind==='node')preserve.add(state.selection.id);for(const id of isolatedIds)if(!preserve.has(id)){ids.delete(id);collapsed.push(id)}}
 const visibleNodes=model.nodes.filter(n=>ids.has(n.id));
 return{nodes:visibleNodes,edges:edges.filter(e=>ids.has(e.from)&&ids.has(e.to)),outside:history&&state.sub==='module'&&state.module?visibleNodes.filter(n=>n.module!==state.module).map(n=>n.id):[],overview:false,isolatedIds,collapsed};
}
function experienceLayoutInput(view){
 const wrap=(text,max)=>{const result=[];let line='',width=0;for(const c of String(text)){const w=c.charCodeAt(0)>255?2:1;if(width+w>max){result.push(line);line='';width=0}line+=c;width+=w}if(line)result.push(line);return result};
 const cards=view.nodes.map(n=>{const note=wrap(n.current_note||(n.overview?'点击展开任务与关系':'已有记录；当前进度见详情。'),38);return{...n,lines:wrap(n.title,view.overview?20:30),notes:note.length>2?[note[0],note[1].slice(0,-1)+'…']:note}});const children=cards.map(n=>({id:n.id,width:view.overview?220:280,height:96+n.lines.length*22+n.notes.length*18,ports:[],layoutOptions:{'elk.portConstraints':'FIXED_SIDE'}}));
 const operators=[],groups=new Map();for(const e of view.edges)if(e.group){if(!groups.has(e.group))groups.set(e.group,[]);groups.get(e.group).push(e)}
 for(const [key,edges]of groups){if(edges.length<2||edges.some(e=>e.to!==edges[0].to||e.stage!==edges[0].stage))continue;const id='__and__:'+key;operators.push({id,group:key,to:edges[0].to});children.push({id,width:8,height:Math.max(64,edges.length*28),ports:[],layoutOptions:{'elk.portConstraints':'FIXED_SIDE'}})}
 const lookup=new Map(children.map(n=>[n.id,n])),edges=[];
 function add(id,from,to,relation,label){const a=lookup.get(from),b=lookup.get(to);if(!a||!b)throw Error('缺少关系端点');const out=id+'::out',into=id+'::in';a.ports.push({id:out,width:4,height:4,layoutOptions:{'elk.port.side':'EAST'}});b.ports.push({id:into,width:4,height:4,layoutOptions:{'elk.port.side':'WEST'}});const lines=label?label.split('\n').flatMap(s=>wrap(s,28)):[];edges.push({id,sources:[out],targets:[into],relation,labels:lines.length?[{id:id+'::label',text:lines.join('\n'),width:view.overview?140:220,height:14+lines.length*22}]:[]})}
 for(const e of view.edges){const op=operators.find(o=>o.group===e.group);add(e.id,e.from,op?op.id:e.to,e.id,e.kind==='module'?e.members.length+' 条跨模块记录':e.label+'\n'+[e.stage,e.status].filter(Boolean).join(' · '))}
 for(const op of operators)add(op.id,op.id,op.to,null,'');
 return{cards,operators,graph:{id:'workgraph',layoutOptions:{'elk.algorithm':'layered','elk.direction':'RIGHT','elk.edgeRouting':'ORTHOGONAL','elk.padding':'[top=40,left=28,bottom=28,right=28]','elk.spacing.nodeNode':'40','elk.layered.spacing.nodeNodeBetweenLayers':'56','elk.layered.spacing.edgeEdgeBetweenLayers':'28','elk.separateConnectedComponents':view.overview?'false':'true'},children,edges}};
}
function experienceInputGates(view,result){return (result.edges||[]).flatMap(line=>{const e=view.edges.find(e=>e.id===line.relation),p=line.sections?.at(-1)?.endPoint;return e?.kind==='condition'&&['ready','waiting'].includes(e.readiness)&&p?[{id:e.id,state:e.readiness,x:p.x-13,y:p.y}]:[]})}
function experienceEdgeClass(e){return !e?'':e.kind==='condition'?({ready:'ready',waiting:'pending',unknown:'unknown'}[e.readiness]||'unknown'):['depends_on','planned-condition'].includes(e.kind)?'unknown':''}
'''


WORKSTREAM_EXPERIENCE_JS = WORKSTREAM_EXPERIENCE_MODEL_JS + r'''
(()=>{'use strict';const page=document.getElementById('workstream-relation-graph');if(!page||page.dataset.wxInitialized)return;page.dataset.wxInitialized='true';
const model=JSON.parse(page.querySelector('[data-wx-source]').textContent),q=s=>page.querySelector(s),all=s=>[...page.querySelectorAll(s)],nodes=new Map(model.nodes.map(n=>[n.id,n])),edges=new Map(model.edges.map(e=>[e.id,e]));
const state={tab:'execution',sub:'lineage',module:null,query:'',language:'en',focus:null,selection:null,workSelection:null,showCheck:false,showIsolated:false,zoom:1},viewport=q('[data-wg-viewport]'),svg=q('[data-wx-svg]'),inspector=q('[data-wx-inspector]');let revision=0,layout=null,currentView=null,drag=null;
const el=(tag,cls,text)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e},se=(tag,attrs={},text)=>{const e=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const[k,v]of Object.entries(attrs))e.setAttribute(k,String(v));if(text!==undefined)e.textContent=text;return e};
const activate=(e,fn)=>{e.addEventListener('click',fn);e.addEventListener('keydown',k=>{if(k.key==='Enter'||k.key===' '){k.preventDefault();fn()}})};
const moduleLabel=id=>{const m=model.modules.find(m=>m.id===id);return !m||m.code==='UNMAPPED'?'模块尚未标注':state.language==='zh'?m.title:m.code};
const moduleChips=n=>{const extra=(n.additional||[]).filter(id=>id!==n.module),limit=state.language==='zh'?0:2;return moduleLabel(n.module)+(extra.slice(0,limit).length?' · '+extra.slice(0,limit).map(moduleLabel).join(' / '):'')+(extra.length>limit?' +'+(extra.length-limit):'')};
const workItems=new Map((model.work_items||[]).map(w=>[w.id,w]));
function workDetails(host,item){for(const key of item.work_items||[]){const w=workItems.get(key);if(!w)continue;const section=el('section','wx-package-detail'+(w.progress?.observation?.acceptance_state==='rework-requested'?' rework':''));section.dataset.wxPackage=key;if((item.work_items||[]).length>1)section.append(el('h3',null,w.package_id+' · '+w.label));section.append(el('p',null,w.axes?Object.values(w.axes).join(' · '):w.status));if(w.current_note)section.append(el('p',null,w.current_note));if(w.progress){section.append(el('p','wx-source-caption','中央作者记录 · 非独立工具认证或执行许可'));if(w.progress.status!=='recorded')for(const r of w.progress.observations||[])section.append(el('p',null,'保留观察 v'+r.observation_revision+'：'+r.current_note))}sourceDetails(section,'work:'+key,w);host.append(section)}}
function selectWork(id){const w=workItems.get(id);if(!w)return;state.tab='execution';state.query='';state.workSelection=id;const node=w.display_ids[0];state.focus={kind:'node',id:node};state.selection={kind:'node',id:node};void render().then(()=>{detail('node',node);anchorFocus();q('[data-wx-detail]').querySelector('[data-wx-package="'+CSS.escape(id)+'"]')?.scrollIntoView({block:'nearest'})})}
function sourceDetails(parent,key,value){const details=el('details');details.dataset.wxDisclosure=key;details.append(el('summary',null,'依据与版本'),el('pre',null,JSON.stringify(value,null,2)));parent.append(details)}
function dependencies(host,id,outgoing){const groups=new Map();for(const e of model.edges.filter(e=>outgoing?e.from===id:e.to===id)){const other=outgoing?e.to:e.from;if(!groups.has(other))groups.set(other,[]);groups.get(other).push(e)}if(!groups.size){host.append(el('p',null,outgoing?'当前来源未列出下游工作。':'当前来源未列出前置条件。'));return}for(const[other,items]of groups){const n=nodes.get(other),section=el('section','wx-dependency'),button=el('button',null,(n?.code||'任务')+' · '+(n?.title||other));button.onclick=()=>selectNode(other);section.append(button);const descriptions=new Set();for(const e of items){const w=e.kind==='planned-condition'?workItems.get(e.source.producer_package):null,consumer=e.kind==='planned-condition'?workItems.get(e.source.consumer_package):null;const description=e.kind==='planned-condition'?'需要「'+(w?.label||e.label)+'」'+(e.source.condition==='delivery'?'的交付':'的就绪接口')+'，用于「'+(consumer?.label||'后续工作')+'」；'+(w?.status||'进度待核对')+'。计划条件，尚无阶段放行结论。':e.label+' · '+e.stage+' · '+e.status;if(descriptions.has(description))continue;descriptions.add(description);const b=el('button','wx-list-button',description);b.onclick=()=>selectEdge(e.id);section.append(b)}host.append(section)}}
function taskDeliveryDetails(host,item){for(const delivery of item.deliveries||[]){const d=delivery.payload||{},section=el('section','wx-package-detail'+(d.result==='failed'?' rework':'')),name={preview:'预览',validation:'验证',integration:'整合'}[d.kind]||'任务';section.append(el('p',null,name+'交付记录 · '+({available:'已提供',passed:'已通过',failed:'未通过',observed:'已有观察',unknown:'结果待核对'}[d.result]||'结果见依据')),el('p','wx-source-caption','任务级交付，不自动覆盖关联的所有工作包。'));sourceDetails(section,'delivery:'+delivery.event_id,delivery);host.append(section)}}
function detail(kind,id){const item=kind==='node'?nodes.get(id):edges.get(id);if(!item)return false;state.selection={kind,id};const host=q('[data-wx-detail]');host.replaceChildren();host.append(el('small',null,kind==='node'?'任务 · 只读记录':'交付与关系 · 只读依据'));
 if(kind==='node'){host.append(el('h2',null,item.code+' · '+item.title),el('h3',null,'这项工作做什么'),el('p',null,item.title),el('p','wx-source-caption',moduleChips(item)+(item.planned_work?' · 工作包，无独立运行身份':'')),el('h3',null,'目前做到哪里'));if(!item.work_items?.length){host.append(el('p',null,item.status));if(item.current_note)host.append(el('p',null,item.current_note))}if(!item.planned_work)host.append(el('p','wx-source-caption','运行观察：'+(item.current?item.runtime_status:'暂无当前执行观察；已有交付仍保留。')));workDetails(host,item);taskDeliveryDetails(host,item);host.append(el('h3',null,'还在等什么'));dependencies(host,id,false);host.append(el('h3',null,'会影响哪些工作'));dependencies(host,id,true);sourceDetails(host,'node:'+id,{identity:id,source:item.source,observations:item.observations})}
 else{const producer=nodes.get(item.from),consumer=nodes.get(item.to);host.append(el('h2',null,item.label),el('h3',null,'谁需要这份交付'),el('p',null,(consumer?.title||item.to)+' 需要 '+(producer?.title||item.from)+' 的输入。'),el('p',null,item.stage+' · '+item.status));if(item.kind==='condition'){if(item.group)host.append(el('p',null,'AND：这些已列出的输入需要共同满足；未知输入仍待核对。'))}sourceDetails(host,'edge:'+id,item.source)}
 if(kind==='edge'&&item.kind==='unresolved-reference'){host.querySelector('h3').textContent='原记录中的父级引用';host.querySelector('p').textContent=item.source.source_workstream_id+' 引用 '+item.source.target_workstream_id}
 if(kind==='edge'&&item.history?.length){host.append(el('h3',null,'持久历史：核实与当前适用分开'));for(const event of item.history){const confirmed=event.evidence_status==='confirmed'||event.evidence?.status==='confirmed';host.append(el('p',null,'版本 '+event.revision+' · '+event.recorded_at+' · '+(confirmed?'当时已核实':'当时未核实')+' · '+event.lifecycle+' · 来源 '+event.origin+' / '+event.actor_kind),el('p',null,'源版本 '+(event.evidence?.source_head_oid||'Unknown')+'；父版本 '+(event.evidence?.target_head_oid||'Unknown')),el('p',null,event.reason||''));sourceDetails(host,'history:'+event.event_id,event)}host.append(el('p',null,'历史核实不等于当前可执行；后续取消、失效或纠错不抹去旧记录，也不恢复其当前效力。'))}
 inspector.hidden=false;focusPaint();return true;
}
function close(){state.selection=null;state.workSelection=null;inspector.hidden=true;q('[data-wx-detail]').replaceChildren();focusPaint()}
function selectNode(id){state.workSelection=null;if(currentView?.overview){state.module=id;state.selection=null;state.focus=null;void render();return}state.focus={kind:'node',id};detail('node',id);focusPaint()}
function selectEdge(id){state.workSelection=null;const e=edges.get(id);if(!e){const aggregate=currentView?.edges.find(e=>e.id===id);if(aggregate?.kind==='module'){state.module=aggregate.to;void render()}return}state.focus={kind:'edge',id};detail('edge',id);focusPaint()}
function focusPaint(){if(!currentView)return;let seed=[];if(state.focus?.kind==='node')seed=[state.focus.id];else if(state.focus?.kind==='edge'){const e=edges.get(state.focus.id);seed=e?[e.from,e.to]:[]}else if(state.focus?.kind==='chain')seed=state.focus.ids||[];const keep=connected(currentView.nodes.map(n=>n.id),currentView.edges,seed),has=seed.length>0;all('[data-wg-node-id]').forEach(e=>{const id=e.dataset.wgNodeId;e.classList.toggle('is-muted',has&&!keep.has(id));e.classList.toggle('is-selected',state.selection?.kind==='node'&&state.selection.id===id)});all('[data-wg-edge-group]').forEach(e=>{const edge=currentView.edges.find(v=>v.id===e.dataset.wgEdgeGroup);e.classList.toggle('is-muted',has&&edge&&!keep.has(edge.from)&&!keep.has(edge.to));e.classList.toggle('is-selected',state.selection?.kind==='edge'&&state.selection.id===edge?.id)});q('[data-wx-global]').disabled=!state.focus&&!state.selection&&!state.query}
function scale(){if(!layout)return;svg.setAttribute('width',Math.max(1,layout.width)*state.zoom);svg.setAttribute('height',Math.max(1,layout.height)*state.zoom);q('[data-wx-zoom-label]').textContent=Math.round(state.zoom*100)+'%'}
function anchorFocus(){if(!layout||!state.focus)return;const f=state.focus,e=f.kind==='edge'?edges.get(f.id):null,ids=f.kind==='chain'?f.ids:f.kind==='node'?[f.id]:e?[e.from,e.to]:[],boxes=layout.children.filter(n=>ids.includes(n.id));if(!boxes.length)return;viewport.scrollLeft=Math.max(0,Math.min(...boxes.map(n=>n.x))*state.zoom-24);viewport.scrollTop=Math.max(0,Math.min(...boxes.map(n=>n.y))*state.zoom-24)}
function list(view){const host=q('[data-wx-list]');host.replaceChildren();for(const n of view.nodes){const b=el('button','wx-list-button',n.code+' · '+n.title+' · '+n.status);b.type='button';b.onclick=()=>selectNode(n.id);host.append(b)}for(const e of view.edges){const b=el('button','wx-list-button',e.label+'：'+(nodes.get(e.from)?.code||e.from)+' → '+(nodes.get(e.to)?.code||e.to)+' · '+e.stage);b.type='button';b.onclick=()=>selectEdge(e.id);host.append(b)}}
async function render(){const serial=++revision;page.dataset.wgLayoutReady='false';viewport.hidden=false;q('[data-wg-layout-failure]').hidden=true;currentView=experienceView(model,state);refreshChains();list(currentView);all('[data-wx-tab]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.wxTab===state.tab)));all('[data-wx-sub]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.wxSub===state.sub)));q('[data-wx-history]').hidden=state.tab!=='history';q('[data-wx-back]').hidden=!(state.tab==='history'&&state.sub==='module'&&state.module);q('[data-wx-search]').value=state.query;q('[data-wx-language]').value=state.language;
 q('[data-wx-isolated-control]').hidden=state.tab!=='history'||currentView.overview||!(currentView.isolatedIds||[]).length;q('[data-wx-isolated]').textContent=(state.showIsolated?'折叠':'展开')+'无已知关系的身份 · '+(currentView.isolatedIds||[]).length;q('[data-wx-title]').textContent=state.tab==='execution'?'当前工作与交付':state.sub==='module'?(state.module?moduleLabel(state.module)+' · 任务关系':'项目的模块结构'):'工作的来源与演化';q('[data-wx-summary]').textContent=currentView.nodes.length+' 个可读'+(currentView.overview?'模块':'图中条目')+' · '+currentView.edges.length+' 组关系'+(currentView.outside.length?' · '+currentView.outside.length+' 个跨模块上下文':'')+(state.tab==='execution'?'。缺少当前依据的工作保留在下方待核对。':'。历史依据不等于当前执行状态。');
 const referenceCount=currentView.edges.filter(e=>e.kind==='unresolved-reference').length;
 if(referenceCount)q('[data-wx-summary]').textContent=currentView.nodes.length+' 个图中条目 · '+(currentView.edges.length-referenceCount)+' 组关系 · '+referenceCount+' 条未核实父引用。引用不作为已验证关系或执行依据。';
 try{if(typeof ELK!=='function')throw Error('本地 ELK 未加载');const spec=experienceLayoutInput(currentView);const result=spec.graph.children.length?await new ELK().layout(spec.graph):{width:650,height:300,children:[],edges:[]};if(serial!==revision||!page.isConnected)return;layout=result;const fragment=document.createDocumentFragment(),defs=se('defs'),marker=se('marker',{id:'wx-arrow',viewBox:'0 0 10 10',refX:9,refY:5,markerWidth:6,markerHeight:6,orient:'auto'});marker.append(se('path',{d:'M0 0L10 5L0 10z',fill:'#86aa9d'}));defs.append(marker);fragment.append(defs);
 for(const line of result.edges||[]){const edge=currentView.edges.find(e=>e.id===line.relation);const g=se('g',{'data-wg-edge-group':edge?.id||line.id,class:'wx-edge-group'});for(const section of line.sections||[]){const points=[section.startPoint,...(section.bendPoints||[]),section.endPoint],d=points.map((p,i)=>(i?'L':'M')+p.x+','+p.y).join(' ');g.append(se('path',{d,class:'wx-edge '+experienceEdgeClass(edge),'data-wg-edge-id':edge?.id||line.id,'marker-end':'url(#wx-arrow)'}));if(edge){const hit=se('path',{d,class:'wx-edge-hit',role:'button',tabindex:0,'aria-label':edge.label+' '+(nodes.get(edge.from)?.code||edge.from)+' 到 '+(nodes.get(edge.to)?.code||edge.to)});activate(hit,()=>selectEdge(edge.id));g.append(hit)}}for(const l of line.labels||[]){const label=se('g',{role:'button',tabindex:0,'aria-label':edge?.label||'模块关系'});l.text.split('\n').forEach((text,i)=>label.append(se('text',{x:l.x+6,y:l.y+19+i*22,class:'wx-edge-label'+(i?' wx-condition':'')},text)));if(edge)activate(label,()=>{if(edge.kind==='module'){state.module=edge.to;void render()}else selectEdge(edge.id)});g.append(label)}fragment.append(g)}
 for(const gate of experienceInputGates(currentView,result)){const g=se('g',{class:'wx-input-gate',role:'button',tabindex:0,'data-wx-input-gate':gate.id,'aria-label':gate.state==='ready'?'✓ 输入闸门已解除：查看阶段依据':'Ⅱ 该阶段输入未就绪：查看原因'}),x=gate.x,y=gate.y;if(gate.state==='ready'){g.append(se('circle',{cx:x,cy:y,r:9,class:'wx-open-gate'}),se('path',{d:'M'+(x-5)+' '+y+'l4 4l6 -8',fill:'none',stroke:'#a4ddc8','stroke-width':2}))}else{g.append(se('rect',{x:x-9,y:y-10,width:18,height:20,rx:3}),se('line',{x1:x-3,x2:x-3,y1:y-5,y2:y+5}),se('line',{x1:x+3,x2:x+3,y1:y-5,y2:y+5}))}g.append(se('title',{},'仅说明此输入阶段，不代表整项任务停止或授予执行权'));activate(g,()=>selectEdge(gate.id));fragment.append(g)}
 for(const box of result.children||[]){
  const operator=spec.operators.find(o=>o.id===box.id);
  if(operator){
   const g=se('g',{'data-wx-and':operator.group,role:'button',tabindex:0,'aria-label':'AND 已知输入，完整就绪待核对'});
   g.append(se('line',{x1:box.x+4,x2:box.x+4,y1:box.y,y2:box.y+box.height,class:'wx-and'}),se('text',{x:box.x-8,y:box.y-14,class:'wx-and-label'},'AND'));
   for(const p of box.ports||[])g.append(se('line',{x1:box.x+4,x2:box.x+p.x+(p.x<0?0:p.width),y1:box.y+p.y+p.height/2,y2:box.y+p.y+p.height/2,stroke:'#eac081','stroke-width':2}));
   activate(g,()=>{const member=currentView.edges.find(e=>e.group===operator.group);if(member)selectEdge(member.id)});fragment.append(g);continue;
  }
  const n=spec.cards.find(c=>c.id===box.id),g=se('g',{class:'wx-node '+n.visual+(currentView.outside.includes(n.id)?' outside':''),role:'button',tabindex:0,'data-wg-node-id':n.id,'aria-label':n.code+' '+n.title+' '+n.status});
  const symbol={running:'●',partial:'◐',review:'◇',ready:'✓',waiting:'Ⅱ',planned:'○',rejected:'↺',history:'◷'}[n.visual]||'◌';
  g.append(se('rect',{x:box.x,y:box.y,width:box.width,height:box.height}),se('text',{x:box.x+18,y:box.y+24,class:'wx-code'},n.overview?moduleLabel(n.id):n.code.length>16?n.code.slice(0,15)+'…':n.code),se('text',{x:box.x+box.width-18,y:box.y+24,class:'wx-status','text-anchor':'end'},symbol+' '+(n.status.length>11?n.status.slice(0,10)+'…':n.status)),se('title',{},n.code+' · '+n.status));
  n.lines.forEach((text,i)=>g.append(se('text',{x:box.x+18,y:box.y+49+i*22},text)));
  let chipX=box.x+18;const chipY=box.y+40+n.lines.length*22;for(const module of [n.module,...(n.additional||[]).filter(id=>id!==n.module)]){const label=moduleLabel(module),width=[...label].reduce((sum,c)=>sum+(c.charCodeAt(0)>255?11:7),12);if(chipX+width>box.x+box.width-18){g.append(se('text',{x:chipX,y:chipY+14,class:'wx-meta'},'…'));break}const chip=se('g',{class:'wx-module-chip'});chip.append(se('rect',{x:chipX,y:chipY,width,height:20,rx:3}),se('text',{x:chipX+6,y:chipY+14},label),se('title',{},(model.modules.find(m=>m.id===module)?.title||'模块尚未标注')+(module===n.module?'（主模块）':'（涉及模块）')));g.append(chip);chipX+=width+6}
  const dividerY=chipY+32;g.append(se('line',{x1:box.x+18,x2:box.x+box.width-18,y1:dividerY,y2:dividerY,stroke:'#35474c'}));n.notes.forEach((text,i)=>g.append(se('text',{x:box.x+18,y:dividerY+20+i*18,class:'wx-note'},text)));
  activate(g,()=>selectNode(n.id));fragment.append(g);
  for(const p of box.ports||[])fragment.append(se('circle',{cx:box.x+p.x+p.width/2,cy:box.y+p.y+p.height/2,r:3,class:'wx-port'}));
 }
 if(!currentView.nodes.length)fragment.append(se('text',{x:28,y:70,fill:'#a5b6b9','font-size':15},'当前没有已核实的执行身份；下方安排与待核对记录仍可阅读。'));
 for(const text of fragment.querySelectorAll('.wx-edge-label')){if(text.textContent.includes('✓'))text.style.fill='#a4ddc8';else if(text.textContent.includes('○'))text.style.fill='#eac081'}
 svg.replaceChildren(fragment);svg.setAttribute('viewBox','0 0 '+result.width+' '+result.height);scale();page.dataset.wgLayoutReady='true';page.dataset.wgGeometryPassed=String((result.children||[]).every((a,i,ns)=>ns.every((b,j)=>i===j||a.x+a.width<=b.x||b.x+b.width<=a.x||a.y+a.height<=b.y||b.y+b.height<=a.y)));focusPaint();
 }catch(error){if(serial!==revision)return;svg.replaceChildren();layout=null;viewport.hidden=true;q('[data-wg-layout-failure]').hidden=false;q('[data-wx-error]').textContent=error.message;q('[data-wx-ledger]').open=true;page.dataset.wgLayoutReady='false';page.dataset.wgGeometryPassed='false'}
}
function remember(){return{...state,selection:state.selection?{...state.selection}:null,focus:state.focus?JSON.parse(JSON.stringify(state.focus)):null,ledger:q('[data-wx-ledger]').open,check:q('[data-wx-check]').open,coverage:q('[data-wx-coverage]').open,disclosures:all('[data-wx-disclosure][open]').map(d=>d.dataset.wxDisclosure),scrollX:viewport.scrollLeft,scrollY:viewport.scrollTop}}
async function restore(saved){let missing=false;close();for(const key of ['tab','sub','module','query','language','zoom','showCheck'])if(saved[key]!==undefined)state[key]=saved[key];if(state.module&&!model.modules.some(m=>m.id===state.module)){state.module=null;missing=true}state.focus=saved.focus?JSON.parse(JSON.stringify(saved.focus)):null;if(state.focus){const f=state.focus,valid=f.kind==='chain'?(f.ids||[]).every(id=>nodes.has(id)):f.kind==='node'?nodes.has(f.id):edges.has(f.id);if(!valid){state.focus=null;missing=true}}const selected=saved.selection;if(selected&&(selected.kind==='node'?nodes.has(selected.id):edges.has(selected.id)))state.selection={kind:selected.kind,id:selected.id};else if(selected)missing=true;
 state.showIsolated=Boolean(saved.showIsolated);
 if(saved.workSelection){const work=workItems.get(saved.workSelection);if(work){state.workSelection=work.id;state.selection={kind:'node',id:work.display_ids[0]};state.focus={kind:'node',id:work.display_ids[0]};missing=false}else{state.workSelection=null;state.selection=null;state.focus=null;missing=true}}
 await render();if(state.selection)detail(state.selection.kind,state.selection.id);q('[data-wx-ledger]').open=Boolean(saved.ledger);q('[data-wx-check]').open=Boolean(saved.check);q('[data-wx-coverage]').open=Boolean(saved.coverage);all('[data-wx-disclosure]').forEach(d=>d.open=(saved.disclosures||[]).includes(d.dataset.wxDisclosure));viewport.scrollLeft=saved.scrollX||0;viewport.scrollTop=saved.scrollY||0;q('[data-wx-reading-status]').textContent=missing?' 原选中身份或关系已不在新来源，已退出对应聚焦。':'';q('[data-wx-chain]').value=state.focus?.kind==='chain'?JSON.stringify(state.focus.ids):'';
}
all('[data-wx-tab]').forEach(b=>b.onclick=()=>{state.tab=b.dataset.wxTab;void render()});all('[data-wx-sub]').forEach(b=>b.onclick=()=>{state.sub=b.dataset.wxSub;if(state.selection?.kind==='node'&&state.sub==='module')state.module=nodes.get(state.selection.id)?.module||null;void render()});q('[data-wx-back]').onclick=()=>{state.module=null;state.query='';state.focus=null;close();void render()};q('[data-wx-global]').onclick=()=>{state.focus=null;state.query='';q('[data-wx-chain]').value='';close();void render()};q('[data-wx-close]').onclick=close;q('[data-wx-search]').oninput=e=>{state.query=e.target.value;void render()};q('[data-wx-language]').onchange=e=>{state.language=e.target.value;void render();if(state.selection)detail(state.selection.kind,state.selection.id)};q('[data-wx-retry]').onclick=()=>void render();all('[data-wx-zoom]').forEach(b=>b.onclick=()=>{state.zoom=Math.max(.3,Math.min(2,state.zoom+(b.dataset.wxZoom==='in'?.1:-.1)));scale()});q('[data-wx-fit]').onclick=()=>{if(layout){state.zoom=Math.max(.3,Math.min(1,(viewport.clientWidth-32)/layout.width));scale()}};
viewport.addEventListener('wheel',e=>{if(!e.ctrlKey)return;e.preventDefault();state.zoom=Math.max(.3,Math.min(2,state.zoom+(e.deltaY<0?.1:-.1)));scale()},{passive:false});viewport.addEventListener('pointerdown',e=>{if(e.target.closest('[role=button],button'))return;drag={x:e.clientX,y:e.clientY,left:viewport.scrollLeft,top:viewport.scrollTop};viewport.setPointerCapture(e.pointerId)});viewport.addEventListener('pointermove',e=>{if(drag){viewport.scrollLeft=drag.left+drag.x-e.clientX;viewport.scrollTop=drag.top+drag.y-e.clientY}});viewport.addEventListener('pointerup',()=>{drag=null});page.addEventListener('keydown',e=>{if(e.key==='Escape')close()});
function refreshChains(){q('[data-wx-work-index]').hidden=state.tab!=='execution';all('[data-wx-work-id]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.wxWorkId===state.workSelection)));const select=q('[data-wx-chain]'),used=new Set(),links=state.tab==='history'?model.edges.filter(e=>e.kind!=='planned-condition'):model.edges.filter(e=>['condition','planned-condition'].includes(e.kind));select.replaceChildren(el('option',null,'全局工作'));select.firstElementChild.value='';for(const edge of links){if(used.has(edge.from))continue;const ids=[...connected(model.nodes.map(n=>n.id),links,[edge.from])].sort();ids.forEach(id=>used.add(id));const names=ids.map(id=>nodes.get(id).code),option=el('option',null,names.slice(0,5).join(' / ')+(names.length>5?' … 共 '+names.length+' 项':''));option.value=JSON.stringify(ids);select.append(option)}if(state.focus?.kind==='chain'){const value=JSON.stringify(state.focus.ids);if(![...select.options].some(o=>o.value===value)){const option=el('option',null,'保留的聚焦身份');option.value=value;select.append(option)}select.value=value}q('[data-wx-chain-label]').hidden=Boolean(currentView?.overview)}
q('[data-wx-chain]').onchange=e=>{state.focus=e.target.value?{kind:'chain',ids:JSON.parse(e.target.value)}:null;close();void render().then(anchorFocus)};
q('[data-wx-isolated]').onclick=()=>{state.showIsolated=!state.showIsolated;void render()};
q('[data-wx-work-count]').textContent='全局执行安排 · '+workItems.size+' 项';for(const w of workItems.values()){const b=el('button',null,w.package_id+' · '+w.label);b.dataset.wxWorkId=w.id;b.setAttribute('aria-pressed','false');b.onclick=()=>selectWork(w.id);q('[data-wx-work-list]').append(b)}
const uncertain=model.nodes.filter(n=>!n.current&&!n.historical&&!n.planned_work);q('[data-wx-check-title]').textContent='待核对 · '+uncertain.length+' 个工作身份';for(const n of uncertain){const b=el('button','wx-list-button',n.code+' · '+n.title+' · '+n.status);b.onclick=()=>{state.workSelection=null;state.selection={kind:'node',id:n.id};state.focus={kind:'node',id:n.id};void render().then(()=>detail('node',n.id))};q('[data-wx-check-list]').append(b)}
const plans=q('[data-wx-plans]');for(const plan of model.planning.plans||[])if(plan.source_context){const context=el('details');context.append(el('summary',null,'已做准备、暂停与未放行范围 · 原文'),el('pre',null,plan.source_context));plans.append(context)}plans.append(el('p',null,'只覆盖显式配置来源；尚未发现全部有效计划。'));for(const source of model.planning.source_coverage||[])plans.append(el('p',null,source.path+' · '+({loaded:'已加载','annotation-missing':'缺少版本化注解'}[source.status]||'待核对')));for(const plan of model.planning.plans||[])for(const pack of plan.packages||[])plans.append(el('p',null,pack.label+' · '+(pack.task_ids?.length?'已关联 '+pack.task_ids.map(id=>nodes.get(id)?.code||id).join(' / '):'未映射任务身份')));if(model.missing_conditions.length)plans.append(el('p',null,model.missing_conditions.length+' 条条件缺少端点，未补造身份。'));sourceDetails(plans,'planning',{source_version:model.source_version,coverage:model.coverage,planning:model.planning});
page.__orreryGraphRuntime={state,model,remember,restore};window.__orreryWorkstreamGraph=page.__orreryGraphRuntime;void render();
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
