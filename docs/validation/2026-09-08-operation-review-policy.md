# 本机操作审阅策略：Pending

Date: 2026-09-08

Status: Pending implementation

依据：local-operation-adapter Design及Plan的2026-09-08补充。中央补齐review_policy_ref的作者资源解析和原生审阅到交付覆盖的显式映射；不是新增审阅批准，也未启用本项目授权。

待后端在原12路径验证：显式not-required正常续接；缺策略/错误包/错误Plan/策略变更拒绝；required空映射可登记交付但不得满足审阅/close；原生决定和freshness生效，错误head、越界coverage、后续拒绝、集合变化和过期不使用旧证据；普通路径Git0，prepare成本单列。暂不支持的review来源明确unsupported，不放宽旧门。

中央已执行Draft202012Validator.check_schema及git diff --check，均通过，仅证明资源结构与补丁空白检查；产品行为尚未验证。原Worker的自动记录链Validation由其独占维护。
