# 本机自动操作授权格式

Status: Disabled example; no live grants

本文件记录正式格式，当前policy revoked、grants为空；不授权本项目真实操作。启用须由中央另行记录具体目标执行者、工作包、版本和范围，不能由Worker或调用者JSON自授。用途只引用Plan，不在此重复。

<!-- orrery:operation-authorizations:v1 -->
```json
{
  "schema_version": 1,
  "contract_type": "task-operation-authorization",
  "policy_id": "orrery-local-task-operations",
  "revision": 1,
  "status": "revoked",
  "project_ref": "project-orrery",
  "decision_ref": "docs/decisions/0051-agent-transcribed-user-acceptance.md",
  "decision_sha": "6cf3794434cc7e153e90e2d0bebc852da15d3793",
  "grants": []
}
```
