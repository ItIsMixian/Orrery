# 受控本机操作适配契约

Status: Approved

Date: 2026-09-08

依据：[ADR-0051](../decisions/0051-agent-transcribed-user-acceptance.md)、[操作记录Design](task-operation-recording.md)。本段不增加真人确认界面或远程权限。

## 授权来源

strict task-operation-authorization-v1注解由项目作者维护，policy标识/版本/active或revoked、project_ref、ADR精确引用和grants集合分别记录。每grant绑定执行者/member/host/workstream、可选platform_session、plan/package/registry、Plan SHA/path/anchor、Scope版本及required_scope_refs/review_policy/input_source_refs/permitted kinds。用途只从Plan读取。只看到task_ids或local-owner默认值不能构造grant，Worker无权自己改本项目作者授权。

未部署项目默认无active grant；本仓库初始示例为revoked且grants为空，不自动让Agent对真实任务写入。产品验证可在临时项目写正式格式的受控授权文档，并用真实Local adapter读取，不以IsolatedOperationHost替代本段。

## prepare与跨进程

prepare显式执行一次完整目标准入核对并复用结果，签发带mode/read-write、grant hash与相关输入指纹的context-v2。只有受支持本机adapter签发成功才可产生opaque上下文。descriptor不是权限，签名也不是永久权限。

采用每项目Git-common-private的本机issuer密钥（至少32随机字节、不可覆盖创建），HMAC-SHA256覆盖canonical descriptor除signature自身；context_sha256计算时同时排除自身和signature。issuer_key_id为公开不透明标识，不是密钥。密钥不进源码、日志、响应、文档或发布包，目录重定向和安全权限异常拒绝。它仅检验本机签发完整性，不宣称抵御同OS用户可读写全部文件的恶意进程，也不冒充宿主真人认证。临时项目使用隔离密钥，当前用户项目不生成或启用密钥。

resume只从受控项目位置取签发记录，验证签名/hash、mode、期限、撤销、grant当前revision/hash、目标绑定、session/参与记录和相关来源指纹、store实际身份。fingerprints指向命名安全相对文件及内容hash，不接受任意绝对路径；新路径/peer或存储格式无法安全覆盖则needs-revalidation。普通resume/record/query不能隐式调用Git；需要补证据时明确要求prepare，不仅凭TTL/mtime放行。read context不升级write，包退出后的历史读取与当前可写集合分离。

## 持久来源

task-operation-source-v1收据绑定source类型、source_ref、actor/policy/grant、payload_ref及payload_sha256、相关authority和时间，具备issuer签名。payload在受控证据库中有界保存，按具体delivery/validation/review/user-feedback/reopen/carry-forward类型语义验证；拒绝未知字段/路径及未经检查的声明。用户反馈只存规范化决定/覆盖和不透明原反馈引用，不收集完整聊天；标agent-transcribed，不把任意explicit/authorized布尔当授权。

receipts的record_sha256排除自身和signature；signature覆盖含record_sha256但不含signature的canonical对象。签发只由已有有效操作上下文允许的入口完成，受policy/kinds/exact范围约束，recorded_at与幂等请求稳定。原feedback-v1 source.kind不增human，真实信任由独立签发/范围验证产生。技术review依旧需既定有权review记录，不能用代录替代。

## 完整交付

在临时本地项目跨独立CLI进程走真实adapter，安全失败与恢复、包close/reopen及历史查询可用，普通路径Git0。Graph随后只读context消费正式query/cursor，不拉旧provider作“刷新”。本机启用、实际用户反馈和Graph运行体验仍独立记录；不能把fixture通过直接写成真实项目已启用。
