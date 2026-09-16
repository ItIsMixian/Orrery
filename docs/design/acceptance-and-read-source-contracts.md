# 验收责任与独立读源：实现契约

Status: Approved implementation design under ADR-0060/0061; not implemented
Date: 2026-09-16
Decisions: [0060](../decisions/0060-explicit-multi-package-read-sources.md)、[0061](../decisions/0061-explicit-acceptance-responsibility-and-closeout.md)

## 1. 责任与证据

独立作者grant的acceptance_policy精确绑定Plan/anchor/完整required scopes。每scope恰有一条responsibility=technical/user/both；technical配置含assessor_refs、condition_ids和evidence_modes（author-verified-input/native-review），user责任的technical为null。质量检查是该结果的conditions，不另拆需用户再验收的产品。policy摘要计算规范化内容但排除自身sha256，全部原scope恰覆盖，不允许多余或缺失。

delivery validation、technical acceptance和user feedback三轴独立。技术assessment绑定binding_ref、delivery_ref、version、scope_ref、policy_sha256及condition_id；保留assessment_id、assessor_ref、passed/failed/revoked、evidence_refs(ref+sha256)和精确supersedes。author-verified-input必须吻合独立作者冻结的input_source_refs及内容/摘要，native-review必须核真实review mapping，不由请求内自述passed授予权力。反馈继续ADR0051原格式，不将技术结果写入human accepted。

新bind使用catalog_version=2及完整policy。旧bind不重写，通过显式acceptance-policy操作绑定previous_policy_sha256、policy_sha256、requirements_sha256、reason_ref；政策从已核当前作者grant取，payload不传自由规则。保持原required scopes/input refs/native review门一致及双CAS。旧无配置返回legacy-unconfigured，历史close保留，新completed-close不得自动采用技术默认。

技术证据新增technical-acceptance事件及verified-local-record source；全局账本CAS/幂等/签名/撤销保持，未显式替代的矛盾结果为conflict，跨版本/政策不沿用。

## 2. completed-close

须完整当前delivery及完整coverage，每scope满足所配置责任；原requires_review仍独立生效；当前覆盖无未解决负反馈、返工、冲突或撤销，保全证据齐。close事件绑定policy摘要与验收证据摘要，写前再核作者/权限/CAS。历史返工按确切版本和明确替代消解，不能因数组有历史项永久阻断，也不能静默忽略负反馈。

close后新负反馈/撤销使closure_current=false并给原因，保留原close，不伪造用户reopen。图收拢另核consumer，不直接删除工作树。原acceptance.decision只保留用户反馈语义；新增逐coverage acceptance_state含responsibility、technical状态/缺条件/证据、user状态/反馈及总体satisfied/pending/conflict/revoked/legacy-unconfigured，close_eligibility由Core计算。

## 3. 旧Q4授权锚点保全

旧默认订阅rev3/历史/选择/原grant和archive字节不改。新review策略白名单若需扩展，先部署支持reader，再在旧锚点有效时显式prepare/apply保全receipt，最后由中央CAS更新锚点。receipt绑定旧/新锚点完整hash和revision、相同project/anchor_id/author_ref/issuer/authorization_path、原白名单完整子集、精确保全source/context/catalog/grant及subscription摘要/绑定、独立作者授权commit/ref和幂等签名。

只允许核实过的白名单加法；禁止撤销复活、换issuer/root/store/author/授权路径、删除旧review路径、扩大旧grant/selection、恢复撤销context。集合/receipt不是新grant。新reader必须核当前锚点等于receipt目标且旧材料未被改，历史链最多16，不跨撤销。中断时不自动修复或重试；没有合法receipt的新锚点使旧源明确不可用。旧二进制在锚点变更后仍fail closed，必须先升级reader，不承诺旧程序无感。

## 4. 命名订阅与集合

旧SubscriptionReader(root)及无slot参数CLI保持原路径/行为；slot_id=None表示legacy默认引用，不复制覆盖。命名槽在独立read-sources-v1空间，严格token校验，不接受路径穿越；仍单grant/单包受控更新。集合成员钉slot_id/subscription_revision/sha256/binding_refs，配置变更显式CAS，不自动追随槽更新、不自动发现来源。

Core公共入口：enable/inspect/update/disable_subscription增加可选slot_id；configure_read_collection(root,collection_id,members,expected_revision,expected_sha256,idempotency_key,enabled)；inspect_read_collection；CollectionReader(root,id).query()/check_current()。另提供受支持逐源Plan证明与opaque ReadCollectionContext给consumer，不让Graph访问私有capability。所有writer拒绝该只读集合能力。

MAX_SOURCES=16，集合总binding不超过32，单槽原32限制保持。每源原2MiB上限保持；集合输出总上限8MiB，超限明确不可用，不能截断后声称完整。公共输出不含locator、签名秘密或本机绝对路径。后台并发最多4项，HTTP复核共享有界总预算，不按成员数累加3秒；失败成员必须保留状态/原因，不能过滤成不存在。

集合输出schema_version1/kind=operation-read-collection，collection id/revision/hash，sources逐项slot版本/绑定/不可反解ledger_id/status/fresh/cursor/过滤snapshot/proof/reasons。单源失败仅降级对应包，集合partial。配置重复slot/binding直接拒绝，运行冲突不last-wins；公共事件只在id/hash一致时去重。

只有同ledger且全部相关源当前、完整前缀revision和hash一致，才给common_cursor与共同snapshot；否则保留各自cursor，不能取max/min拼造一致性。共同前缀仅eligible-for-domain-check；消费者none仍需原域/覆盖包含全部必要绑定，未订阅不等于无消费者。

集合选用由显式本机配置/CLI给collection_id，无集合沿原单包默认；明确选择却缺失/损坏时不能默默回退Q4并称完整。HTTP不启动Git或模型，health只读已发布观测。

## 5. 版本与上线顺序

中央bootstrap六个新增资源：task-operation-authorization-v2、task-operation-v2、task-operation-source-v2、read-subscription-slot-v1、read-source-collection-v1、read-authority-continuation-v1。旧strict资源不扩枚举；v2 catalog由新validator严格验证，context-v3形状保持，registry摘要覆盖新增内容；旧feedback/review/consumer-domain格式不改。

v2账本事件启用前先部署新reader；旧程序不识别v2必须unsupported，不能跳过事件假current。历史七条不改写。精确JSON字段/限制以中央bootstrap资源为准，代码实现不自行加字段。产品写面/测试分配在Plan，资源未提交前不产品写入。
