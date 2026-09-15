# 四入口Skill验收

Status: Locally integrated and installed; scoped checks passed; baseline-wide CI debt and host end-to-end limits remain
Plan: [实施范围](../implementation/plans/2026-09-15-four-workflow-skills.md)
Decision: [ADR-0056](../decisions/0056-four-outcome-workflow-skills.md)

## 验收面

- [x] 四个Skill格式、描述、引用及边界检查。
- [x] 有界只读场景评估及人工语义检查；不是宿主端到端测试。
- [x] 临时安装预演、应用、重复应用、未知冲突拒绝、原文件保全和部分安装重试。
- [ ] 全仓正式测试路由：原基线已有465个未登记测试；未放宽校验。
- [x] 本地整合与本机备份安装核对。
- [x] Graph不可验证原因已明确：8765未运行；不冒称实际页面已消费。

## 2026-09-15 本地交付与安装完成

- 维护者在了解具体L2原因（已批准验证文档令范围摘要变化，无新模块或冲突）后明确要求继续。再次正常确认返回allowed=true、finding_count=0；不是绕过此前自动审批拒绝，不代替功能验收。
- 根整合分支从195e806快进至候选26a34ef48b92cd700e46211337ff586faf0eca06；本轮16个文件合入，未push、tag或Release。
- 真实本机安装预演成功后应用，返回installed，11个目标文件更新，viewer_changed=false。原Dispatch完整迁入本仓库忽略目录`.project-orrery-backup/workflow-install/workflow-vdxsrlnm/orrery-dispatch`；原project正文另有原字节备份，不删除历史。
- 安装后四入口quick_validate均PASS；再次预演changed_files=[]、legacy_backup_required=false、writes_performed=false。另做实际字节对比：移除新导航块后的project SKILL与备份完全一致；旧Dispatch发现路径不存在、备份SKILL存在。原project工具与其它Skill未改。
- 文件安装已核，不代表当前已启动会话的发现缓存已经刷新。隐式选择、真实subAgent操作写回及安静通知仍不由这些检查外推通过。
- Graph计划/交付观察更新为作者来源，不创建真实operation grant或伪造验收事件；原8765未运行，未为证明结果额外启动AI服务。

以下候选阶段和旧阻塞保留为历史，不能覆盖上述完成状态。全仓正式Fast及旧schema夹具的既存失败仍未修复。

## 当前候选证据

- 已按维护者批准的Plan修复13个既有登记：12份session原字节经Core备份／CAS保全，仅同步核实的当前性字段；6178参与记录追加当前HEAD，角色与claims不变；已完成发布树声明operational/integration/released。没有删除旧工作树、锁或Scope历史。忽略目录内保存本次维护脚本及审计，不进入产品／发布。
- 维护后真正冲突仅为新Worker与W7.5共享State预期写入。通过正规scope release仅移出新Worker的State路径；State归唯一整合者维护，W7.5不变。随后正常Scope3准入allowed=true、finding_count=0，未确认Unknown／Direct／L3。
- 三个新入口、共享范围指引和project导航已实现；旧Dispatch源码为短兼容指引。本机安装器只增三入口与共享指引、向现有project正文插入导航；未知修改拒绝，旧Dispatch整目录移到同卷备份。原公开打包器、manifest、Core、CLI和用户配置不改。
- 四入口quick_validate均PASS（Python UTF-8模式）。首次默认GBK读取既有中文失败属校验环境问题，没有改中文内容规避。内部相对引用检查通过。
- 最终 `python -X utf8 -B -m unittest tests.test_workflow_skills -v`：20项，19 PASS／1 SKIP，0.733秒。真实符号链接创建在本机不可用；另有重解析点属性拒绝的受控测试，不冒称真实junction测试。无Git、网络或真实任务操作。
- 一个独立只读subAgent评估五个场景：只审阅、复用原执行者、交付超时后先查询、无安静通道的普通进度、非Orrery项目。按候选说明选择符合边界；发现review-only后返工措辞歧义，已限定为仅报告，授权协调才派修复。项目导航补明缺文档本身不触发安装。场景评估不是工具执行或模型读取审计证明。
- 同一评估者静态审阅安装器，发现跨卷备份晚失败、部分安装无法重试两项问题。已加入写前同卷检查和精确相同内容子集的安全续装；新回归通过，复审无当前阻塞问题。进程被杀后的锁、实际atomic临时文件残留仍保全并要求检查，不承诺所有失败自动恢复。
- 真实本机安装预演返回preview／writes_performed=false，预计11个文件变更及旧Dispatch备份，不升级viewer。尚未实际安装。
- 新20个测试均登记进既有release-packaging映射。正式fast路由预演仍失败：原基线195e806同样有465个未登记测试，非本次新增，未修改这些测试或绕过门。
- 既有 `PlatformSessionBindingTests.test_bootstrap_and_existing_contracts_are_byte_identical` 在候选与原基线均于旧collaboration-v1.json哈希比较失败（实际d871e958…、夹具0a3182ed…）；分别0.281／0.284秒。失败发生在读取Dispatch兼容指引前，不声称该整项通过，不在本包修改schema／旧夹具。

当前只声明本包定向检查与候选审阅结果；不是全仓CI、公开发布、真实subAgent交付写回或安静通知全链通过。

## 2026-09-15实际准备结果

- 权威提交9447eec1d2f968feaa2c798da4f9ff5a27451e93包含ADR-0056、Approved Design、Plan/Pending Validation及registry8。Core真实解析器已校验：15个包、19条作者观察、输入分组revision8；不称所有既有观察重新验收。
- 正规worktree create创建隔离分支codex/four-workflow-skills，稳定工作身份SKILL-WORKFLOWS，Scope1记录17个预期写入路径；没有复制覆盖旧工作树。首次CLI总入口缺本地Observatory模块路径，改用独立worktree模块；沙箱首次拒绝Git ref写入后经工具批准完成创建。
- 15:25:19Z正规scope refresh返回allowed=false、local-member-confirmation-required；13条实际blocking finding均为Unknown，12条local-worktree-participation-unknown、1条local-worktree-session-unavailable。没有运行confirm-l2或acknowledge Unknown，没有产品写入。提示文案出现confirmation不代表Unknown可人工豁免。
- 受影响的既有目录：README发布工作树；W7.4恢复工作树；宿主工作树07a8、2b71、45ad、6178、6180、6a37、6d4d、70f5、7ebb、993e、w88a。仅做定向身份对应和当前原生记录只读检查；未修改其代码、Scope、参与记录或锁。
- 8765健康API只读请求被拒绝连接，当前无实际Graph消费证明；未启动服务、启用模型或修改凭据。

下一步需明确授权对上述旧工作树登记进行保全维护，再正常复核新工作树准入。不是重新批准四入口设计，也不是批准清理工作树或放宽安全检查。

尚无Skill产品实现、行为测试、本机安装或公开发布结论。安静通知及subAgent真实写回全链不由Skill格式通过外推。
