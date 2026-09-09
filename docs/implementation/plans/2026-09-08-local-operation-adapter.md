# 自动记录链：受控本机适配与跨进程接续

Status: Approved for isolated real-adapter implementation after resource import and scope admission

Date: 2026-09-08

Parent: [自动记录链完整Plan](2026-09-08-task-operation-recording.md)

Policy: [ADR-0051](../../decisions/0051-agent-transcribed-user-acceptance.md)

## 为什么还需要本段

516a3a7隔离后端只有IsolatedOperationHost可prepare，真实CLI仍unsupported，不能据此称自动记录链完成。该段实现同一正式操作在受控本机项目的适配、持久来源和跨进程恢复，不另造调度器/真人确认UI，Graph后续取得只读context而非fixture。当前源码候选保留。

## 原执行者与精确范围

复用原6178/W8.4执行者、原分支模型及stash；中央冻结资源后交exact版本，正常准入才写，不创建managed树。原Graph当前dirty和文档reader不并写。

Core前缀packages/project-orrery-core/src/project_orrery_core/：新local_operation_adapter.py、operation_source_evidence.py；改operation_context.py、task_operations.py、feedback_coverage.py，仅受控适配/持久来源/读写权限分离，不放宽旧fixture规则或真实批准边界。

CLI前缀packages/project-orrery-cli/src/project_orrery_cli/：改operations.py。测试：新tests/test_local_operation_adapter.py、tests/test_operation_source_evidence.py；改tests/test_operation_context.py、tests/test_task_operations.py；新tests/fixtures/task-operations/local-adapter.json；原docs/validation/2026-09-08-task-operation-recording.md。共12路径；Graph、旧schema、总CLI、AGENTS、真实作者授权文件不属Worker写集。

## 中央必须先完成的资源

当前字段/签发规则以[本机适配Design](../../design/local-operation-adapter.md)为准；中央按本Plan新增三资源及operation-authorizations作者格式，Worker只读导入。本项目初始policy禁用，不进行真实激活，跨CLI实际adapter行为在临时项目验证。本段保留两进程能力与普通Git0硬指标，不以真实CLI仍unsupported作为完整交付。

独立task-operation-authorization-v1、task-operation-context-v2、task-operation-source-v1严格资源及对应政策格式，保留原context-v1/feedback/history/events兼容。context-v2区分read/write、adapter/issuer、grant revision/hash、相关失效集合与签发完整性。用途只引用Plan，不复制用途正文。真实项目grant本轮不自动启用；临时项目中的受控fixture授权用于调用真实Local adapter，不能用IsolatedOperationHost替代验证。已有ADR政策不等于任意actor/包的机器授权。

本机签发只证明受控模块生成及未意外篡改，不宣称能隔离同OS用户的任意恶意进程或宿主认证。若采用本机私有签发密钥，仅在临时项目验收，禁止日志/文档/发布输出密钥；用户项目签发/授权需后续明确启用范围。完整签发及资源字段由中央单独文档固化，缺资源前不让Worker私写新schema或另起同义草案绕门。

## 必须隐藏在完整操作里的步骤

prepare一次定向核对policy/grant、真实session/Scope/participation、显式包/Plan绑定、已定位安全存储；不把local-owner默认值或task_ids当认证。跨进程resume从已核实签发记录恢复并检查撤销/相关版本/目录身份，不能仅靠TTL、mtime或调用者JSON。普通record/query/resume不隐式Git；证据变化/不支持Git布局返回needs-revalidation，显式prepare单列成本。

正式来源resolver绑定exact交付/技术审阅证据；用户反馈按项目授权Agent准确代录责任形成独立source receipt，标agent-transcribed而非host-authenticated，无需再点一次确认。无授权/歧义反馈不升有效；不扫描聊天认证、不采集完整正文。

只读context不能写，包/工作树退出后仍能读历史；写模式必须核当前grant/包/scope/requirements，不能用旧issuance恢复写权。继续保留pending幂等补齐与收尾/重开/历史版本，允许完整回执只读回读，不重复owner步骤。Graph消费冻结query/cursor增量，不触发全Git provider。

## 验收与下一步

### 2026-09-09 实际布局容量兼容修复

根项目18个linked元数据目录超过当前16上限，阻断真实布局准备。此为既有多工作树结果的有限容量修复，不新增权限、自动启用或ADR。原6178正在独立D/E范围内工作，本修复由空闲EXCL原执行者在原6a37分支/工作树承接，不新建managed树；中央与两个正在运行的Worker不并写本段产品路径。

任务说明版本为包含本段的提交；以其local_operation_adapter.py与对应测试的已整合版本为修复基线。读取版本并按原生Scope/参与/冲突门正常准入，原分支旧候选和dirty保全，不reset覆盖。若原分支缺少所需已整合基线，先报告精确差异供中央处理，不能拷贝整树或扩大写集。

精确写集三路径：packages/project-orrery-core/src/project_orrery_core/local_operation_adapter.py、tests/test_local_operation_adapter.py、docs/validation/2026-09-08-multi-worktree-operation-adapter.md。将linked成员有限容量从16扩到32；保持每个成员双向身份检查、枚举第33项早停、所有原生准入门及独立256输入总量上限。不得过滤未知成员、删除peer、放宽重定向或跳过完整prepare而声称真实可用。

交付包括：临时文件系统18个规范双向linked布局的primary/linked正例、32/33边界、错误成员/重定向拒绝与既有目录早停回归。布局层测试不必启动Git；只跑所需模块，若必须真实Git由协调台串行安排，不压测或跑完整旧矩阵。明确本次证明布局容量，不外推真实grant/原生准入全部通过。当前项目仅只读检查，不写锚、grant、密钥、真实操作记录或服务配置。普通exact候选与证据只向协调台回一次，中央审阅整合。

### 2026-09-08 当前性阻塞收口（覆盖前段歧义）

消费[ADR-0053](../../decisions/0053-operation-scoped-currentness.md)及Design记录当前性修正，继续多worktree完整结果；不再等待不存在的实时peer源码generation接口。原5路径增补Core task_operations.py及tests/test_task_operations.py，共7路径，仅为返回声明边界和对应检查。无新增schema/运行服务/平台watcher，不改collaboration.py、review.py或原生执行门。新context签名快照profile与query标识按Design固定，不由调用者自选。

原6178/分支/模型/stash不变，保全已有Validation/草稿，读取exact后登记7路径并fresh准入。临时primary+至少3linked验证原多peer矩阵，加无关未登记源码不误阻断元数据、显式prepare实际冲突拒绝、目标相关来源/原生review/撤销仍失效、旧context不能静默升级、结果不授源码权限。普通Git0，不重跑不相关全suite/采样；真实项目不启用。缺口只允许报仍未能由本边界表达的具体反例，不再把“无法监测所有peer源码”当本段阻塞。

### 2026-09-08 下一完整交付：有界多工作树布局

前序e30b031已本地整合5186f31，总CLI已接线0f00f88。复用原6178、原分支/模型/工作树，不新建managed树；本次写集严格限定Core local_operation_adapter.py、operation_context.py，tests/test_local_operation_adapter.py、tests/fixtures/task-operations/local-adapter.json，以及原docs/validation/2026-09-08-task-operation-recording.md共5路径。只读复用collaboration.py/worktree_participation.py/review.py；若现有支持接口确实缺少所需证据，返回确切缺口而不私改其安全语义或新增helper。

完整结果与边界见[Design多工作树后续](../../design/local-operation-adapter.md)。在临时真实Git项目验证standalone、primary加至少3个linked、错误双向定位、成员增删、相关冲突/Unknown阻断、无关peer源码变化不误失效、相关记录变化失效、超界早停和普通Git0；不重复未变native/来源全部矩阵。需要的linked目录仅为测试自动清理的临时资产，不是新增产品执行树。范围不含消费者schema/新provider/Graph/真实授权/服务/网络/发布，不能把本段通过当完整真实项目链上线。

中央提交本修订与[Pending](../../validation/2026-09-08-multi-worktree-operation-adapter.md)后，原执行者读取版本、登记Scope并真实准入再写。保留前序candidate/stash与验证证据，正常排错至完整候选，不为每个用例另设作者审批。

### 2026-09-08 独立作者来源补齐

维护者要求补齐原生review版本循环；[ADR-0052](../../decisions/0052-independent-operation-authority-source.md)与[Design独立来源修正](../../design/local-operation-adapter.md)是本次exact增量。中央新增task-operation-authority-anchor-v1及context-v3两个资源，保留旧v2；Worker仅只读导入，原12路径、owner、工作树和隔离权限不变。不修改review.py、collaboration配置schema、Graph或真实项目锚/ref/grant/key。prepare可接expected author_sha而不可用其自选权威。

本段在原local_operation_adapter/operation_context/CLI及原测试中实现固定本机锚解析、独立ref读取、签名context-v3、高水位/撤销/普通Git0。不得靠跳过required-review正例完成冻结；其余已通过测试复用，仅追加Design列明的有界正负例及必要回归。支持布局与失败边界写入原Worker Validation。中央Pending见[来源验证](../../validation/2026-09-08-operation-authority-source.md)；中央不并写Worker Validation。原10dirty、stash保留，安全导入并正常Scope准入后接续；无需新任务或再准备一轮总方案。

### 2026-09-08 审阅策略resolver补充

消费[Design审阅策略补充](../../design/local-operation-adapter.md)与中央新增task-operation-review-policy-v1资源。保持本段原12条Worker写集不变，新增资源由中央提交、Worker只读导入；不写review.py、不新增原生审批能力。not-required明确免独立审阅，required缺证据只允许继续非审阅完成操作；原生整树审阅不得自行提升为包级覆盖。增加原有测试文件中的策略缺失/漂移、显式免审、required空证据、exact映射/错误head/越界coverage/撤销决定负例；跨进程相关来源失效与Git0保持。中央独立Pending见[审阅策略](../../validation/2026-09-08-operation-review-policy.md)，不并写Worker当前Validation。

两个独立CLI进程，在模块临时项目中调用真实Local adapter：prepare→bind→delivery→必要review→授权代录→close/reopen→新进程只读query，包/权限撤销与断点恢复负例；拦截普通路径Git入口证明0调用，prepare单列。不得真实操作当前项目反馈/close/remove，不新增平台任务/真实通知/外网/压测。Graph仍按用户禁测先视觉，后端沿原批准有界验证。

中央资源冻结后实际续接本12路径；接口候选到后才交原Graph消费，中央承担全链合流，不能再次只交“接口可构造但实际入口unsupported”。新发现权限或字段差异以最小反例回中央，不重复整项准备。
