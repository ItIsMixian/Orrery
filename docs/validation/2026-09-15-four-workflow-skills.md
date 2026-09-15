# 四入口Skill验收

Status: Blocked before product writes — existing peer registration requires maintenance authority
Plan: [实施范围](../implementation/plans/2026-09-15-four-workflow-skills.md)
Decision: [ADR-0056](../decisions/0056-four-outcome-workflow-skills.md)

## 验收面

- [ ] 四个Skill格式、描述、引用及边界检查。
- [ ] 只讨论／安排／原包返工／只审阅／授权整合／复用执行者等场景；保持证据层次。
- [ ] 安装预演无写入、正常应用、重复应用、未知冲突拒绝、原文件保全。
- [ ] 现有调用方和范围映射检查；不改公开发布契约实现。
- [ ] 本地整合与本机备份安装核对。
- [ ] Graph实际来源读回或明确不可验证原因。

## 2026-09-15实际准备结果

- 权威提交9447eec1d2f968feaa2c798da4f9ff5a27451e93包含ADR-0056、Approved Design、Plan/Pending Validation及registry8。Core真实解析器已校验：15个包、19条作者观察、输入分组revision8；不称所有既有观察重新验收。
- 正规worktree create创建隔离分支codex/four-workflow-skills，稳定工作身份SKILL-WORKFLOWS，Scope1记录17个预期写入路径；没有复制覆盖旧工作树。首次CLI总入口缺本地Observatory模块路径，改用独立worktree模块；沙箱首次拒绝Git ref写入后经工具批准完成创建。
- 15:25:19Z正规scope refresh返回allowed=false、local-member-confirmation-required；13条实际blocking finding均为Unknown，12条local-worktree-participation-unknown、1条local-worktree-session-unavailable。没有运行confirm-l2或acknowledge Unknown，没有产品写入。提示文案出现confirmation不代表Unknown可人工豁免。
- 受影响的既有目录：README发布工作树；W7.4恢复工作树；宿主工作树07a8、2b71、45ad、6178、6180、6a37、6d4d、70f5、7ebb、993e、w88a。仅做定向身份对应和当前原生记录只读检查；未修改其代码、Scope、参与记录或锁。
- 8765健康API只读请求被拒绝连接，当前无实际Graph消费证明；未启动服务、启用模型或修改凭据。

下一步需明确授权对上述旧工作树登记进行保全维护，再正常复核新工作树准入。不是重新批准四入口设计，也不是批准清理工作树或放宽安全检查。

尚无Skill产品实现、行为测试、本机安装或公开发布结论。安静通知及subAgent真实写回全链不由Skill格式通过外推。
