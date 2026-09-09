# 独占授权通路：一次完整本机实施

Status: Authorized — isolated implementation; actual-project activation not authorized

Date: 2026-09-08

Decision: [ADR-0045](../../decisions/0045-opt-in-local-exclusive-write-gateway.md)

Design: [本机独占写入](../../design/exclusive-resource-ownership.md)，以2026-09-08实施选择优先

## 交付

同一原EXCL任务一次交付JSON grant/claim/operation记录、严格校验与恢复、受控单文件create/update、CLI请求/检查/提交、本机确认页面和隔离负面测试。默认关闭，在测试仓库可演示完整申请→确认→占用→写入→撤销/恢复；旧普通Scope不被覆盖。不能只交一个owner=true函数或新设计稿就结束。

## 执行者与隔离

复用原任务01a07e62-62d0-75e3-919c-b68ead2138f1、6a37工作树及codex/excl-design-exclusive-resource-ownership分支，配置不改，不建新任务/工作树/helper。实施前明确保护原设计commit5044a4f和三文档，给此树加Git worktree lock；该锁不等于保证宿主保护已验证，优先确认该任务绑定且处于运行中，不触发宿主清理。若宿主保护无法确定，可回owner选择目录，不能自行搬迁覆盖。

本exact authority先提交，协调台通过正常流程导入本作者/代码基线、登记以下真实写集并取得允许门，原设计session/participation按合法新范围更新。普通实现细节/测试修复不再另修订；新安全选择或越范围才返回。W7.4继续e5ce3c4，双方写入面如下分离。

## 完整产品与证据写入面

### 2026-09-08 共享CLI入口分工修正

实际fresh发现EXCL预期写`project_orrery_cli/__main__.py`与W7.5的unstaged/expected写集Direct/L3重叠。保留W7.5未验收成果，不ack此Direct，不复制总入口到别处规避。EXCL Worker写集移除`__main__.py`，该文件仅只读参考。原`exclusive_resources.py`薄模块、其parser/main与隔离接口测试仍在完整授权范围；可用模块自身的标准入口验证CLI行为，不能声称总入口已接通。

CLI总入口的最小注册由中央在独立模块候选到达后、核对W7.5候选/未提交差异并明确唯一整合写入时处理；目前不修改或宣称已完成此接线。原Worker先完成其独立模块与测试，不等待这个末端整合步骤，也不自行扩大模块名/API范围。原EXCL完整交付仍包含最终总入口接线，由中央承担这个子项，未接线前不宣布完整产品完成。只读/已授权文件的实际fresh更新按支持流程进行，Direct/Unknown仍不能豁免。

- 新`packages/project-orrery-core/src/project_orrery_core/exclusive_resource_ownership.py`：grant/claim/operation严格校验、记录和受控apply。
- 新`packages/project-orrery-core/src/project_orrery_core/exclusive_resource_platform.py`：Windows/POSIX锁与路径/文件身份适配，能力不足拒绝。
- `packages/project-orrery-core/src/project_orrery_core/schema.py`：仅新增独立资源注册。
- 新`packages/project-orrery-cli/src/project_orrery_cli/exclusive_resources.py`：薄入口，不自签人类批准；同目录`__main__.py`只读，注册由上述中央整合子项负责。
- 新`packages/project-orrery-observatory/src/project_orrery_observatory/exclusive_resource_panel.py`：独立本机确认页面，不改Graph。
- `scripts/docsite/serve_orrery.py`及`skills/project-orrery/assets/project-template/scripts/docsite/serve_orrery.py`：仅默认关闭的独占请求/确认/检查路由与页面接线，保留既有服务/Graph/cache安全边界。
- 新`tests/test_exclusive_resource_ownership.py`、新`tests/test_exclusive_resource_gateway.py`、新`tests/fixtures/exclusive-resource-ownership/`下小型fixture：有界语义/并发/崩溃/路由/安全测试。
- 原三份EXCL proposal/design/review（只补实际实现对照，不改决策批准）与新`docs/validation/2026-09-08-exclusive-resource-gateway.md`。
- schema文档草案`docs/design/exclusive-resource-ownership-schema-proposal.json`仅由中央整合者写，移出Worker写集；产品/测试不得用此路径代替正式schema。

`collaboration.py`、原participation/capture/writers、Graph/Personal及build_unified_observatory写入面均只读。本通路从现有观察获得输入，额外受控执行评价单独返回，不能更改原L3或伪造allowed。若事实证明必须改这些文件，先给最小差异由owner协调，不通过alias或复制旧安全代码规避。

## schema既定分工

### 正式bootstrap已可消费

中央已审阅只读结构建议并直接建立正式资源，bootstrap提交`e169e3ead21511795579807479cf932104df52a3`。JSON解码与Draft2020-12 schema自检通过，12种contract_type分支；不另建一份竞争的草案JSON，文档草案路径继续不在Worker写集。Worker只读导入exact资源，标准更新非独占写集/当前观察且门允许后，按本Plan完整实现至隔离可验证候选，不再等中央机械确认。

确定的结构资源上限为ID128字符、repo路径1024字符、reason512字符、每资源集合/文件64项、authority16引用、transaction128 mutation、内容1MiB（base64编码上限1398104）、max_lease_seconds显式正数且不超过86400，无默认租期/性能指标。这些是输入耗尽防护上限，不是grant已获批准或产品性能目标；Core仍需总字节/深度、规范时间/路径、跨记录域/ID/版本/hash及动作状态检查，schema自检不覆盖这些。

两处建议细化：create准备时target_identity_sha256可null（父身份仍绑定），unavailable恢复时observed_parent_identity_sha256可null；不得因null跳过真实路径/父身份检查。receipt.writes_performed表示目标文件本次写入，indeterminate可null，不将记录日志写入混作目标修改；幂等返回要说明引用原operation而非再次执行。动作/来源确认依旧不能靠schema字段证明；scope_decision与exclusive_execution_decision保持分离。

正式资源已包含create/update旧hash、prepared完成时间、revocation状态、恢复分类/结果及transition空字段的结构约束；hash等值、首次/后续链、实体主键、实际授予/消费/撤销、锁内原子性由Core及隔离负面测试验证。资源字节若存在实质缺陷给中央最小反例，不私改资源或换路径；中央在同一既定分工内修正，不再建任务。

本次Scope observation证明草案JSON同样映射schema-migration，findings为空仍L3，不是peer竞争。不得改名/换路径绕映射、重复扫描或waive。原EXCL只在不运行命令、不写文件/登记的准备回合，根据已读Design向中央返回strict事件/请求/回执的结构化建议与不变量；该建议不是权威或生产输入，中央审阅落盘后才生效。

中央唯一整合者明确持有`docs/design/exclusive-resource-ownership-schema-proposal.json`及`packages/project-orrery-core/src/project_orrery_core/schema/exclusive-resource-ownership-v1.json`两资源的写入权，Worker移除草案expected路径，其余完整非独占范围不变。中央按已批准Design编写、自检并提交exact bootstrap；Worker只读导入资源，schema.py注册后完成产品/测试。资源返工由同一owner处理，不重复开任务；禁止Worker直接写资源、改名绕门或加载会话文本/文档草案当生产schema。此分工不改变独占安全契约。

## 安全与验证

### 2026-09-09 续接：E20受控持久化失败与恢复

维护者要求其它可推进任务并行安排。复用原6a37/原EXCL身份、分支和模型，仅补既有E20验证债务，不重做已交付基础、不授权真实启用。与6178的十五路径无交集；中央提交本修订、同步现有EXCL图观察后派发，不新增工作包或Worker。

本轮写集限定四文件：Core exclusive_resource_ownership.py、exclusive_resource_platform.py；tests/test_exclusive_resource_ownership.py；docs/validation/2026-09-08-exclusive-resource-gateway.md。先复用既有测试与实现证据，补记录持久化/flush或fsync失败、prepared后目标写入失败及重启恢复的有界故障注入，验证失败不报成功、不盲重写、不删除未决prepared、旧/新目标字节与回执相符；原测试已覆盖者不重复跑矩阵。发现同范围缺陷可修这两Core文件，其它schema/CLI/服务/协作writer只读，不能削弱持久化门以得到通过。具体故障点须由现有调用顺序决定，文件系统模拟不称真实掉电或跨平台证明。

最多选择三项新故障场景及必要关联回归，先纯临时文件，确需Git时由协调台与6178串行，禁止全suite/压力/模型/真实grant、claim、用户文件写入、服务重启和发布。正常读取exact范围、无损登记且fresh门允许后实施，不重建已有session或补造旧历史；真实准入阻塞一次报协调台。结果交exact候选、故障点/最终字节与恢复证据和仍未覆盖边界，未完成不标整包验收；仅完成/实质阻塞回报，不逐项抄送。

人类确认来自本机页面的受支持会话/请求，actor字段不是认证；测试使用明确fixture确认上下文，实际项目默认off。正确身份、版本、原路径字节及peer无真实冲突才可在锁内apply；撤销、过期、未知、重放、并发、路径别名/重解析、未决prepared均不允许盲写或接管。授权/claim/文件状态分离，不能用UI批准绕过旧review/release门。

允许仅上述两个新owner的隔离测试、相关导入/语法、template parity、diff、临时loopback fixture路由测试；正常排错和重跑已修改失败用例在范围内。无全项目/性能压力测试，不扫描所有工作树。真实平台不支持的场景标unsupported/Pending，不造PASS；E01–E30按实际覆盖映射。测试目录必须临时独立且边界已验证，保留失败证据，不删除用户工作树。

不改/重启W7.4的43871服务。此任务路由演示使用明确隔离测试仓库、短时loopback测试server，不常驻第二个self-host服务；需要人工页面时回owner安排可控fixture预览。未允许实际项目grant/claim/apply、Team写入、权限配置/凭据、默认启用、main/push/发布或cleanup。

## 完成与回执

### 中央末端整合范围（2026-09-08）

候选f0c8f84已回传，源码审阅确认隔离validator按需使用jsonschema，Core当前pyproject尚无相应依赖声明。中央已定向读取W7.5未提交CLI总入口差异：只增加classification注册；保留其工作树，不导入未验收classification改动。

当前唯一整合者可在根integration择取EXCL候选13文件（保留Proposed历史与实际未覆盖项），并只补`packages/project-orrery-cli/src/project_orrery_cli/__main__.py`的独立exclusive-resources命令注册、`packages/project-orrery-core/pyproject.toml`的可选exclusive-fixture依赖组jsonschema>=4,<5。普通Core默认安装仍不新增强制依赖，功能缺依赖返回现有unsupported；未做实际安装/发布。不得修改W7.5目录、吞并classification入口或更改其授权。

允许中央只运行TOML解析/依赖元数据核对、根CLI及新子命令help、source资源存在性和diff检查；不重跑30项耗时suite，不声称Windows/POSIX/真实项目完整验证。同步对应State/Validation/DEVLOG，完成本地候选接线，不push/main/release。隔离演示与真实启用仍遵守上文边界。

保存clean candidate、原设计/实施差异、schema bootstrap、接口/禁用默认、真实测试结果和未覆盖平台/宿主能力。中央先技术审阅，再进行隔离体验或决定实际启用；没有可信入口/平台能力的环境继续bootstrap。此完整实现授权不依赖W7.4完成，也不替代后续用户的真实项目授权。
