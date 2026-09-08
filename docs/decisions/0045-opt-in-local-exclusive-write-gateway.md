# ADR-0045: 显式启用的本机独占写入通路

Status: Accepted for isolated implementation and validation; real-project activation requires explicit local confirmation

Date: 2026-09-08

Amends: [ADR-0007](0007-multi-worktree-collaboration-and-branch-fact-scopes.md)

Preserves: [ADR-0017](0017-workstream-relation-capture-and-confirmation-authority.md)、[ADR-0044](0044-outcome-scoped-dispatch-and-material-amendments.md)

Origin: 维护者要求独占授权设计继续落地，中央负责收口并安排实现。此决定不等于已授权任何真实schema写入、远程执行或修改现有任务权限。

## 决定问题

如何让完整交付内的已授权唯一执行者经受控工具修改本机独占文件，而非只删除现有L3检查？设计提案已比较保留bootstrap、完整grant/claim/apply、简单role/锁和分布式协调。近期bootstrap继续可用；现在批准完整本机通路的隔离实现与验证，不把准备平台作为Graph主线前置。

## Decision

1. 默认关闭。只支持单机、同一Git-common域的合作受控写入，不承诺同OS用户强隔离或非共享存储的Team全局锁。原L0–L3、scope/peer冲突、安全确认、审阅与发布门保持；无支持能力时仍用bootstrap。
2. 人类经Orrery本机显式确认入口批准绑定exact权威、任务/环境、资源/路径、操作及有效期的grant。CLI/Agent可请求，不得靠actor字符串、文件内容或自填human标志自行批准；既有本机确认机制的来源限制必须说明。确认需要服务持有的会话/请求绑定和防跨源/重放校验，不把UI缓存当执行权。
3. 使用现有项目惯例的Git-private JSON追加记录与单一协调域平台锁实现整组资源的CAS、epoch及prepared/applied/indeterminate恢复；SQLite仅保留备选，不引入新数据库。有效索引可重建，缺段/分叉/不明状态不能当空闲。
4. 同一锁覆盖批准撤销、claim变更及实际apply的关键边界；实际文件写入每次核对授权、身份、范围、版本、规范路径、旧字节与可见竞争。首版只允许单普通文件create/update，不支持delete/rename/跨文件事务/任意shell命令。不得用单纯preflight→自由shell写入声称TOCTOU已解决。
5. 过期、撤销、冲突和不确定操作停止新写入，不删除已有成果、自动转移或重放写入。换任务/资源范围须新批准；同一授权范围的普通提交和有效观察更新可由执行侧处理，不每次重批完整需求。
6. 首次交付仅在隔离fixture执行授权和文件变更，实际项目、发布、凭据与Team动作不启用。真实启用要在安全验证后由本机人明确确认，不能把本ADR接受、自动化消息或测试PASS当作真实grant。

## Alternatives and trade-offs

bootstrap保底保留，能避免引入新可信入口；新通路成本较高，但适合反复独占资源迭代。JSON方案延续现有存储，代价是要验证事务envelope/锁/崩溃恢复，不能因为文件可读就声称安全。SQLite暂不引入，避免当前额外迁移维护面；简单owner白名单或TTL锁不足以排除竞争/旧写入，不采用。

## Scope and validation

实现细节、写入分工与完整测试见[Design](../design/exclusive-resource-ownership.md)和[实施Plan](../implementation/plans/2026-09-08-exclusive-resource-gateway.md)。预览必须标明隔离测试数据；未知宿主/平台能力拒绝，不猜测支持。文档原E01–E30矩阵作为负面场景来源，不把未实测数值设成默认产品指标。此次不推广main、发布或安装新插件。
