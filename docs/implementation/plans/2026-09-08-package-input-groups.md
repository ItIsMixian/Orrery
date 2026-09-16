# 全局包级输入分组

Status: Author-recorded plan inputs; not execution gates

Date: 2026-09-08

本文件沿用各包已列输入，现与registry revision12对齐；版本迁移不代表重新验证。AND只汇合已列项，不宣称全量覆盖。K0/C0准备依据和B读取基础、Q2投递记录接口保留原作者证据；其余输入不制造当前ready。正式消费前仍核证据，原任务/条件/批准记录不改。

2026-09-16输入核对：C的Graph/历史读取、D的受控接续、E的规划/fresh/显式对账接口、K3记录接口及Q4真实读取交付已有证据，相关观察更新为recorded-available；依据[逐包收口](../../validation/2026-09-16-existing-package-closeout.md)与[Q4实际读回](../../validation/2026-09-09-q4-persistent-reading.md)。原输入身份、生产者、要求与原证据引用保留；本段补充当前审阅依据，不把可用接口等同E全包完成、真实宿主quiet或用户验收。Q3→Q5、Q5→K6仍不可用。SKILL-WORKFLOWS仅补既有Q4依赖的明确输入观察，不新增依赖。

<!-- orrery:package-inputs:v1 -->
```json
{
  "schema_version": 1,
  "contract_type": "workstream-package-inputs",
  "plan_id": "global-execution-registry",
  "registry_revision": 12,
  "source_class": "author-recorded",
  "groups": [
    {
      "group_id": "inputs-SMALL-CHANGE",
      "consumer_package_id": "SMALL-CHANGE",
      "stage": "本包所列接口接入前",
      "operator": "all",
      "coverage": "listed-only",
      "inputs": [
        {
          "input_id": "Q4-to-SMALL-CHANGE",
          "producer_package_id": "Q4",
          "label": "既有准备与交付记录接口",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/validation/2026-09-09-q4-persistent-reading.md",
            "docs/implementation/plans/2026-09-10-q4-normal-workflow-activation.md"
          ]
        }
      ]
    },
    {
      "group_id": "inputs-C0",
      "consumer_package_id": "C0",
      "stage": "本包所列接口接入前",
      "operator": "all",
      "coverage": "listed-only",
      "inputs": [
        {
          "input_id": "K0-to-C0",
          "producer_package_id": "K0",
          "label": "准备核对结果",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/implementation/plans/2026-09-07-task-model-graph-and-coordination.md"
          ]
        }
      ]
    },
    {
      "group_id": "inputs-B",
      "consumer_package_id": "B",
      "stage": "本包所列接口接入前",
      "operator": "all",
      "coverage": "listed-only",
      "inputs": [
        {
          "input_id": "C0-to-B",
          "producer_package_id": "C0",
          "label": "已定首段契约",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/implementation/plans/2026-09-07-task-model-graph-and-coordination.md"
          ]
        }
      ]
    },
    {
      "group_id": "inputs-C",
      "consumer_package_id": "C",
      "stage": "本包所列接口接入前",
      "operator": "all",
      "coverage": "listed-only",
      "inputs": [
        {
          "input_id": "B-to-C",
          "producer_package_id": "B",
          "label": "持久身份与交付读取接口",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/validation/2026-09-08-current-package-input-reconciliation.md",
            "docs/validation/2026-09-08-local-graph-preservation-integration.md"
          ]
        },
        {
          "input_id": "C0-to-C",
          "producer_package_id": "C0",
          "label": "已定首段契约",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/implementation/plans/2026-09-07-task-model-graph-and-coordination.md"
          ]
        }
      ]
    },
    {
      "group_id": "inputs-D",
      "consumer_package_id": "D",
      "stage": "本包所列接口接入前",
      "operator": "all",
      "coverage": "listed-only",
      "inputs": [
        {
          "input_id": "B-to-D",
          "producer_package_id": "B",
          "label": "持久身份与交付读取接口",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/validation/2026-09-08-current-package-input-reconciliation.md",
            "docs/validation/2026-09-08-local-graph-preservation-integration.md"
          ]
        },
        {
          "input_id": "C-to-D",
          "producer_package_id": "C",
          "label": "工作图与历史查询交付",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/implementation/plans/2026-09-07-task-model-graph-and-coordination.md",
            "docs/validation/2026-09-08-current-package-input-reconciliation.md"
          ]
        }
      ]
    },
    {
      "group_id": "inputs-E",
      "consumer_package_id": "E",
      "stage": "本包所列接口接入前",
      "operator": "all",
      "coverage": "listed-only",
      "inputs": [
        {
          "input_id": "B-to-E",
          "producer_package_id": "B",
          "label": "持久身份与交付读取接口",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/validation/2026-09-08-current-package-input-reconciliation.md",
            "docs/validation/2026-09-08-local-graph-preservation-integration.md"
          ]
        },
        {
          "input_id": "C-to-E",
          "producer_package_id": "C",
          "label": "工作图与历史查询交付",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/implementation/plans/2026-09-07-task-model-graph-and-coordination.md",
            "docs/validation/2026-09-08-current-package-input-reconciliation.md"
          ]
        }
      ]
    },
    {
      "group_id": "inputs-Q2",
      "consumer_package_id": "Q2",
      "stage": "本包所列接口接入前",
      "operator": "all",
      "coverage": "listed-only",
      "inputs": [
        {
          "input_id": "B-to-Q2",
          "producer_package_id": "B",
          "label": "持久身份与交付读取接口",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/validation/2026-09-08-current-package-input-reconciliation.md",
            "docs/validation/2026-09-08-local-graph-preservation-integration.md"
          ]
        },
        {
          "input_id": "K0-to-Q2",
          "producer_package_id": "K0",
          "label": "准备核对结果",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/implementation/plans/2026-09-07-task-model-graph-and-coordination.md"
          ]
        }
      ]
    },
    {
      "group_id": "inputs-Q3",
      "consumer_package_id": "Q3",
      "stage": "本包所列接口接入前",
      "operator": "all",
      "coverage": "listed-only",
      "inputs": [
        {
          "input_id": "Q2-to-Q3",
          "producer_package_id": "Q2",
          "label": "投递记录与去重接口",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/validation/2026-09-08-current-package-input-reconciliation.md",
            "docs/validation/2026-09-08-q2-durable-delivery.md"
          ]
        }
      ]
    },
    {
      "group_id": "inputs-Q4",
      "consumer_package_id": "Q4",
      "stage": "本包所列接口接入前",
      "operator": "all",
      "coverage": "listed-only",
      "inputs": [
        {
          "input_id": "B-to-Q4",
          "producer_package_id": "B",
          "label": "持久身份与交付读取接口",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/validation/2026-09-08-current-package-input-reconciliation.md",
            "docs/validation/2026-09-08-local-graph-preservation-integration.md"
          ]
        },
        {
          "input_id": "C-to-Q4",
          "producer_package_id": "C",
          "label": "工作图与历史查询交付",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/implementation/plans/2026-09-07-task-model-graph-and-coordination.md",
            "docs/validation/2026-09-08-current-package-input-reconciliation.md"
          ]
        },
        {
          "input_id": "E-to-Q4",
          "producer_package_id": "E",
          "label": "增量对账接口",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/implementation/plans/2026-09-05-durable-task-retention-and-resumption.md",
            "docs/validation/2026-09-08-current-package-input-reconciliation.md"
          ]
        }
      ]
    },
    {
      "group_id": "inputs-Q5",
      "consumer_package_id": "Q5",
      "stage": "本包所列接口接入前",
      "operator": "all",
      "coverage": "listed-only",
      "inputs": [
        {
          "input_id": "Q3-to-Q5",
          "producer_package_id": "Q3",
          "label": "真实宿主投递能力",
          "observation": "recorded-unavailable",
          "evidence_refs": [
            "docs/implementation/plans/2026-09-06-quiet-coordination-and-current-context.md",
            "docs/validation/2026-09-08-current-package-input-reconciliation.md"
          ]
        },
        {
          "input_id": "Q4-to-Q5",
          "producer_package_id": "Q4",
          "label": "按需读取与对账交付",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/implementation/plans/2026-09-06-quiet-coordination-and-current-context.md",
            "docs/validation/2026-09-08-current-package-input-reconciliation.md"
          ]
        }
      ]
    },
    {
      "group_id": "inputs-K3",
      "consumer_package_id": "K3",
      "stage": "本包所列接口接入前",
      "operator": "all",
      "coverage": "listed-only",
      "inputs": [
        {
          "input_id": "B-to-K3",
          "producer_package_id": "B",
          "label": "持久身份与交付读取接口",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/validation/2026-09-08-current-package-input-reconciliation.md",
            "docs/validation/2026-09-08-local-graph-preservation-integration.md"
          ]
        }
      ]
    },
    {
      "group_id": "inputs-K6",
      "consumer_package_id": "K6",
      "stage": "总体汇总验收前",
      "operator": "all",
      "coverage": "listed-only",
      "inputs": [
        {
          "input_id": "C-to-K6",
          "producer_package_id": "C",
          "label": "工作图与历史查询交付",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/validation/2026-09-07-w7-4-graph-planning-preview.md",
            "docs/validation/2026-09-08-graph-operation-reader.md"
          ]
        },
        {
          "input_id": "D-to-K6",
          "producer_package_id": "D",
          "label": "回收接续交付",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/implementation/plans/2026-09-05-durable-task-retention-and-resumption.md",
            "docs/validation/2026-09-08-current-package-input-reconciliation.md"
          ]
        },
        {
          "input_id": "E-to-K6",
          "producer_package_id": "E",
          "label": "增量对账接口",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/implementation/plans/2026-09-05-durable-task-retention-and-resumption.md",
            "docs/validation/2026-09-08-current-package-input-reconciliation.md"
          ]
        },
        {
          "input_id": "K3-to-K6",
          "producer_package_id": "K3",
          "label": "验收覆盖与过程记录",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/implementation/plans/2026-09-08-k3-feedback-coverage.md",
            "docs/validation/2026-09-08-current-package-input-reconciliation.md"
          ]
        },
        {
          "input_id": "Q5-to-K6",
          "producer_package_id": "Q5",
          "label": "真实交付闭环验证",
          "observation": "recorded-unavailable",
          "evidence_refs": [
            "docs/implementation/plans/2026-09-06-quiet-coordination-and-current-context.md",
            "docs/validation/2026-09-08-current-package-input-reconciliation.md"
          ]
        }
      ]
    },
    {
      "group_id": "inputs-SKILL-WORKFLOWS",
      "consumer_package_id": "SKILL-WORKFLOWS",
      "stage": "本包所列接口接入前",
      "operator": "all",
      "coverage": "listed-only",
      "inputs": [
        {
          "input_id": "Q4-to-SKILL-WORKFLOWS",
          "producer_package_id": "Q4",
          "label": "按需读取与状态对账接口",
          "observation": "recorded-available",
          "evidence_refs": [
            "docs/validation/2026-09-09-q4-persistent-reading.md"
          ]
        }
      ]
    }
  ]
}
```

2026-09-08中央定向核对：新增7项recorded-available，均仅指已列接口的本地交付依据，不是当前执行授权。未完成/范围未验收项的具体原因见docs/validation/2026-09-08-current-package-input-reconciliation.md；资源现只支持available/unknown，未以unknown冒充已核实阻塞。

最新人工维护：11项已有可用记录及7项等待交付保持；C→K6的旧“体验未通过”已过时，现改Unknown：现有页面已接受，但总体汇总要求的真实读取/自动归档完整性未验证，不自动改为全部ready。C→D/E/Q4仍缺完整消费范围依据而保留Unknown。未改native批准或任务生命周期，未运行测试。

2026-09-08登记revision4：范围验收与短过程记录改由已完成投递切片的原执行者承接，原稳定包身份不变；仅执行映射/安排更新，不宣称开工或完成，旧版本保留在Git历史。

2026-09-09：输入分组绑定registry revision5，包身份与原列出的接口条件不变；未提升任何输入就绪、消费者完整性或运行授权。

2026-09-09：绑定registry6，保持既有列出输入及其证据强度；未提升任何消费者完整性或就绪状态。
