# 历史交付需求的可追溯人工映射

Status: Approved as a bounded authored mapping input; relation confirmation and current readiness not asserted

Date: 2026-09-08

Design: [版本化交付条件](../../design/versioned-delivery-conditions.md)

## 依据和范围

本文件是主owner根据已读取的committed Plan补全的结构化解释，不是新的事实库、原始关系事件或执行许可。仅覆盖W8.1/G2→W8.3及W7.4→W7.5两组历史输入，不宣称全局计划已映射。四个requirement保持proposed/unknown确认，未调用accept_proposal、未伪造人类批准。

- W8.3：内部协调Plan revision14记W8.1 exact5dc7e54验证10/10通过；revision15记common baseline09eb8ca同时包含W8.1与G2 exact8cce2e2，并从schema bootstrap815111f派发W8.3。组只覆盖两项已核实输入，不包括全部schema/其它安全前置，因此complete_coverage=false，不能显示完整放行。
- W7.5：dated amendment明确消费W7.4 exactfe75fc2，Phase A可用已接受的clean预览，异步验证仍Pending时不得classification apply、integration或Phase B completion。组织predecessor本身不是依赖；本映射取独立消费条款。phase-b此处只表达integration检查点，不覆盖另外两个动作，也不宣称完整条件。
- 文档来源固定为cd009192的两个Plan，observer evidence_sha256是其原始Git blob字节的SHA-256，主owner已计算；三个交付commit对象已定向确认存在。这只证明引用存在，不是重跑历史测试或证明当前就绪。原发生时间未知，recorded_at为本次补录时间，source_class=agent-reported，不能冒充tool-derived或maintainer-confirmed。
- 正观察为人工解释原文的历史交付记录，起始source_resolution=unresolved/freshness=unknown；source adapter仅在验证exact blob/hash/条款后注明“已定位的作者历史观察”，不可擅自升级为当前实测。缺少W7.4 validation的满足证据保持无观察/Unknown，而非伪造failed。后续事件若提供更强或矛盾证据并列呈现，不用本文件覆盖。

## 版本化输入

解析器只读取下面唯一专用标记后的JSON；旧Plan v1标记/校验不变。该结构按独立delivery-conditions-v1 schema校验，不作旧Plan package注解。

<!-- orrery:delivery-conditions:v1 -->
```json
{
  "schema_version": 1,
  "contract_type": "workstream-delivery-conditions",
  "requirements": [
    {
      "requirement_id": "hist-w81-w83-binding",
      "revision": 1,
      "producer_workstream_id": "W8.1-provider-neutral-platform-binding-contract",
      "consumer_workstream_id": "W8.3-worktree-participation-auxiliary-lifecycle",
      "consumer_scope": {
        "commit_oid": "cd009192222f430dd995493638996bdd0d814ab9",
        "path": "docs/implementation/plans/2026-09-02-internal-coordination-efficiency.md",
        "clause": "2026-09-02 scope revision 15"
      },
      "required_for": "implementation",
      "checkpoint": "baseline-inputs",
      "required_delivery": {
        "head_oid": "5dc7e54b0a97810611904954b8f129f871cabedb",
        "scope_ref": "git:5dc7e54b0a97810611904954b8f129f871cabedb",
        "kind": "validation",
        "result": "passed"
      },
      "source_authority": {
        "commit_oid": "cd009192222f430dd995493638996bdd0d814ab9",
        "path": "docs/implementation/plans/2026-09-02-internal-coordination-efficiency.md",
        "clause": "2026-09-02 scope revision 15"
      },
      "confirmation": {
        "status": "proposed",
        "reference": null,
        "requirement_revision": 1,
        "freshness": "unknown"
      }
    },
    {
      "requirement_id": "hist-g2-w83-baseline",
      "revision": 1,
      "producer_workstream_id": "W8.2-G2-scope-confirmation-cas",
      "consumer_workstream_id": "W8.3-worktree-participation-auxiliary-lifecycle",
      "consumer_scope": {
        "commit_oid": "cd009192222f430dd995493638996bdd0d814ab9",
        "path": "docs/implementation/plans/2026-09-02-internal-coordination-efficiency.md",
        "clause": "2026-09-02 scope revision 15"
      },
      "required_for": "implementation",
      "checkpoint": "baseline-inputs",
      "required_delivery": {
        "head_oid": "8cce2e2723d44aef2cc21c62d7297e4c7f39c92b",
        "scope_ref": "git:8cce2e2723d44aef2cc21c62d7297e4c7f39c92b",
        "kind": "integration",
        "result": "observed"
      },
      "source_authority": {
        "commit_oid": "cd009192222f430dd995493638996bdd0d814ab9",
        "path": "docs/implementation/plans/2026-09-02-internal-coordination-efficiency.md",
        "clause": "2026-09-02 scope revision 15"
      },
      "confirmation": {
        "status": "proposed",
        "reference": null,
        "requirement_revision": 1,
        "freshness": "unknown"
      }
    },
    {
      "requirement_id": "hist-w74-w75-preview",
      "revision": 1,
      "producer_workstream_id": "W7.4-workstream-history-relation-decision-ux",
      "consumer_workstream_id": "W7.5-workstream-classification-calibration",
      "consumer_scope": {
        "commit_oid": "cd009192222f430dd995493638996bdd0d814ab9",
        "path": "docs/implementation/plans/2026-09-01-w7-5-workstream-classification-calibration.md",
        "clause": "2026-09-04 scope amendment 1"
      },
      "required_for": "implementation",
      "checkpoint": "phase-a",
      "required_delivery": {
        "head_oid": "fe75fc238ebf876d8565cabda0c8e0f8cfb4cfdd",
        "scope_ref": "git:fe75fc238ebf876d8565cabda0c8e0f8cfb4cfdd",
        "kind": "preview",
        "result": "available"
      },
      "source_authority": {
        "commit_oid": "cd009192222f430dd995493638996bdd0d814ab9",
        "path": "docs/implementation/plans/2026-09-01-w7-5-workstream-classification-calibration.md",
        "clause": "2026-09-04 scope amendment 1"
      },
      "confirmation": {
        "status": "proposed",
        "reference": null,
        "requirement_revision": 1,
        "freshness": "unknown"
      }
    },
    {
      "requirement_id": "hist-w74-w75-validation",
      "revision": 1,
      "producer_workstream_id": "W7.4-workstream-history-relation-decision-ux",
      "consumer_workstream_id": "W7.5-workstream-classification-calibration",
      "consumer_scope": {
        "commit_oid": "cd009192222f430dd995493638996bdd0d814ab9",
        "path": "docs/implementation/plans/2026-09-01-w7-5-workstream-classification-calibration.md",
        "clause": "2026-09-04 scope amendment 1"
      },
      "required_for": "integration",
      "checkpoint": "phase-b",
      "required_delivery": {
        "head_oid": "fe75fc238ebf876d8565cabda0c8e0f8cfb4cfdd",
        "scope_ref": "git:fe75fc238ebf876d8565cabda0c8e0f8cfb4cfdd",
        "kind": "validation",
        "result": "passed"
      },
      "source_authority": {
        "commit_oid": "cd009192222f430dd995493638996bdd0d814ab9",
        "path": "docs/implementation/plans/2026-09-01-w7-5-workstream-classification-calibration.md",
        "clause": "2026-09-04 scope amendment 1"
      },
      "confirmation": {
        "status": "proposed",
        "reference": null,
        "requirement_revision": 1,
        "freshness": "unknown"
      }
    }
  ],
  "groups": [
    {
      "group_id": "hist-w83-baseline-inputs",
      "consumer_workstream_id": "W8.3-worktree-participation-auxiliary-lifecycle",
      "consumer_scope": {
        "commit_oid": "cd009192222f430dd995493638996bdd0d814ab9",
        "path": "docs/implementation/plans/2026-09-02-internal-coordination-efficiency.md",
        "clause": "2026-09-02 scope revision 15"
      },
      "required_for": "implementation",
      "checkpoint": "baseline-inputs",
      "operator": "all",
      "members": [
        "hist-w81-w83-binding",
        "hist-g2-w83-baseline"
      ],
      "complete_coverage": false
    }
  ],
  "observations": [
    {
      "observation_id": "authored-history-1",
      "requirement_id": "hist-w81-w83-binding",
      "requirement_revision": 1,
      "producer_workstream_id": "W8.1-provider-neutral-platform-binding-contract",
      "consumer_scope": {
        "commit_oid": "cd009192222f430dd995493638996bdd0d814ab9",
        "path": "docs/implementation/plans/2026-09-02-internal-coordination-efficiency.md",
        "clause": "2026-09-02 scope revision 15"
      },
      "delivery": {
        "head_oid": "5dc7e54b0a97810611904954b8f129f871cabedb",
        "scope_ref": "git:5dc7e54b0a97810611904954b8f129f871cabedb",
        "kind": "validation",
        "result": "passed"
      },
      "assertion": "satisfied",
      "evidence_ref": "git:cd009192222f430dd995493638996bdd0d814ab9:docs/implementation/plans/2026-09-02-internal-coordination-efficiency.md",
      "evidence_sha256": "6bee60510925dc4e9b4c99693706c1a1df0cd1cf281e3c35f09774b234d996dd",
      "event_id": null,
      "event_revision": null,
      "source_class": "agent-reported",
      "source_resolution": "unresolved",
      "freshness": "unknown",
      "occurred_at": null,
      "recorded_at": "2026-09-08T01:09:02Z"
    },
    {
      "observation_id": "authored-history-2",
      "requirement_id": "hist-g2-w83-baseline",
      "requirement_revision": 1,
      "producer_workstream_id": "W8.2-G2-scope-confirmation-cas",
      "consumer_scope": {
        "commit_oid": "cd009192222f430dd995493638996bdd0d814ab9",
        "path": "docs/implementation/plans/2026-09-02-internal-coordination-efficiency.md",
        "clause": "2026-09-02 scope revision 15"
      },
      "delivery": {
        "head_oid": "8cce2e2723d44aef2cc21c62d7297e4c7f39c92b",
        "scope_ref": "git:8cce2e2723d44aef2cc21c62d7297e4c7f39c92b",
        "kind": "integration",
        "result": "observed"
      },
      "assertion": "satisfied",
      "evidence_ref": "git:cd009192222f430dd995493638996bdd0d814ab9:docs/implementation/plans/2026-09-02-internal-coordination-efficiency.md",
      "evidence_sha256": "6bee60510925dc4e9b4c99693706c1a1df0cd1cf281e3c35f09774b234d996dd",
      "event_id": null,
      "event_revision": null,
      "source_class": "agent-reported",
      "source_resolution": "unresolved",
      "freshness": "unknown",
      "occurred_at": null,
      "recorded_at": "2026-09-08T01:09:02Z"
    },
    {
      "observation_id": "authored-history-3",
      "requirement_id": "hist-w74-w75-preview",
      "requirement_revision": 1,
      "producer_workstream_id": "W7.4-workstream-history-relation-decision-ux",
      "consumer_scope": {
        "commit_oid": "cd009192222f430dd995493638996bdd0d814ab9",
        "path": "docs/implementation/plans/2026-09-01-w7-5-workstream-classification-calibration.md",
        "clause": "2026-09-04 scope amendment 1"
      },
      "delivery": {
        "head_oid": "fe75fc238ebf876d8565cabda0c8e0f8cfb4cfdd",
        "scope_ref": "git:fe75fc238ebf876d8565cabda0c8e0f8cfb4cfdd",
        "kind": "preview",
        "result": "available"
      },
      "assertion": "satisfied",
      "evidence_ref": "git:cd009192222f430dd995493638996bdd0d814ab9:docs/implementation/plans/2026-09-01-w7-5-workstream-classification-calibration.md",
      "evidence_sha256": "5681aa7091c2af2c7c5ff21f0e0cadc1d3b0021e2dcea122a70d23eb46bd52e2",
      "event_id": null,
      "event_revision": null,
      "source_class": "agent-reported",
      "source_resolution": "unresolved",
      "freshness": "unknown",
      "occurred_at": null,
      "recorded_at": "2026-09-08T01:09:02Z"
    }
  ]
}
```

