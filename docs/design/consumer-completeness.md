# 已登记消费者范围的只读核验

Status: Approved implementation design under ADR-0054

依据：[ADR-0054](../decisions/0054-bounded-consumer-completeness.md)。本设计落实已接受的判断域，不新增任务关闭、源码权限或删除能力。

## 作者来源与声明

服务所有者显式选择本项目内一个consumer-domain-v1注解（docs相对路径）；不从HTTP参数选择项目或来源。域注解只引用现有全局registry文档和package-inputs文档，不复制任务、连线或另建数据库。两份内容均来自项目配置integration_ref当前已提交版本；固定旧版本只能历史显示，不用于当前否定判断。域绑定project_ref、domain_id、revision、registry_path、input_groups_path。

域内每个registry工作包的现有scope_ref Plan必须有一条明确consumer-input-coverage-v1声明，绑定plan_id/package_id/registry_revision，并列出该包全部输入input_id；无输入显式空列表。各输入的端点/含义仍只在原package-inputs，声明不重复它们。旧listed-only文件不能自己升级完整；只有每包声明与实际输入ID精确一致，registry/包/版本全覆盖、唯一且无悬空端点/冲突时，才可判定该声明域完整。缺任何声明、额外未声明输入、额外包、版本变化或未知来源均Unknown。声明是正常Plan作者内容，不要求用户每次另点一次收起，也不扫描聊天发现系统外任务。

域文档注解使用`<!-- orrery:consumer-domain:v1 -->`紧邻唯一JSON代码块；各scope Plan声明使用`<!-- orrery:consumer-input-coverage:v1 -->`及唯一JSON代码块，按中央两个schema验证。既有registry/package-inputs注解原样复用；每个包恰一条声明，重复Plan路径只读一次，声明中的未知包/重复包拒绝。JSON重复键、路径点段/重解析/文档不在docs内拒绝，schema正则不替代实际安全路径检查。project_ref精确对应项目配置name；同一数据版本的全量inputs比对不依赖ready/confirmed状态，不能以输入已就绪误推该消费已结束。

本轮不在用户项目填写完整性声明或启用域，先在临时项目验证。旧项目没有域/声明时保留当前Unknown行为，不暗改其含义。

## 受控只读入口

新Core operation_consumer_sources.py拥有prepare_consumer_domain(project_root, domain_path)和query_consumer_domain(prepared, read_context)入口。prepare从既有project配置解析integration_ref，定向读取已提交域/registry/input及各scope Plan，核对工作树对应来源字节与提交一致，禁止重定向/越界/重复注解，来源前后ref一致。最大128包、1024输入、每文档256KiB、去重源文档最多130份；限额在读取/枚举中落实。prepare可用必要Git，不能全树provider采集。

prepared必须为模块内部登记的opaque对象，保存已核实ROOT/common、当前ref定位和来源内容hash；普通query不接受caller complete:true/任意JSON替代。query用安全文件/ref读取重核来源及当前版本，Git0/模型0；不支持的定位/ref布局返回Unknown/needs-revalidation而非偷用Git。已声明域的来源变化使旧对象失效，显式prepare后才重建。不写缓存/密钥/授权/事件；重启只需重新prepare，不能把落盘描述符当能力。

query要求既有正式Local read context且ROOT/common一致，调用真实query_operations取得当次完整receipt前缀，而不是接受外部传入一份旧查询结果。历史read只证明记录历史，不证明当前grant；消费者域的当前性由独立来源核验提供。返回domain_id/revision、registry版本、authority/source指纹、操作cursor、完整性及原因、逐包present/none/unknown，execution_capability=false/source_write_authority=not-granted/writes_performed=false。当前完整性不替代任何原生执行门。

## 消费者与显示结果

依原明确输入逐个查当前消费者：消费者未结束或有未结束覆盖，则该交付仍被需要；明确完整收尾后才可解除这项当前显示需要。没有消费者状态、多个矛盾binding或无法对应当前registry版本时不能猜它已结束。已知仍需者可返回present，域不完整或所需状态无法核实时其余返回unknown；只有域完整且没有仍需/未核实消费者才返回none。

不以永久代码模块依赖作为永久显示理由，不改原关系/历史。若存在来源中指向域外或未登记消费者的线索，相关否定判断降Unknown。新登记/输入变化/操作close/reopen在下次query重新判定；不能缓存旧none跨版本使用。

输出仅为既有Graph收拢规则提供证据。实际折叠还需producer明确有效收尾、无未完成范围、用户未选中/搜索/展开；这些不能仅由consumer none替代。本轮不修改Graph，后续由其owner消费冻结接口。
