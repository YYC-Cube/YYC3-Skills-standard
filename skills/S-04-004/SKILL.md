---
skill.schema: "yyc3-skill/v1"
skill.id: "S-04-004"
skill.name: "安全·权限校验引擎.Skill"
skill.domain: "安全合规域"
skill.id_domain: "S-04"
owner.agent: "智云·守护"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["权限校验", "RBAC", "角色矩阵", "最小权限"]
skill.entry: "skills/S-04-004/SKILL.md"
updated_at: "2026-08-21"
---

# 安全·权限校验引擎.Skill

> 收编卡：物理实现复用 managed 池「RBAC 校验」范式（主体→角色→权限→资源四元组校验），泛化到 Agent 权限校验域。
> 智云·守护专属。

## 衔接的现有实现

| 现有技能 | 职责分工 |
| --------- | --------- |
| RBAC 校验范式（managed 池） | 提供「主体→角色→权限→资源」四元组校验框架 |
| 本卡 | Agent 调用权限校验契约 |

## 功能概述

对 Agent 调用请求执行 RBAC 权限校验，验证主体身份、角色映射、权限矩阵、资源访问范围，输出校验结论与风险分级审计记录。越权访问触发安全红线拦截。智云·守护专属。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
| --- | ------ | ------ | ---------- | ----------- |
| 1 | 主体标识 | 是 | string（Agent ID / User ID） | 非空 |
| 2 | 请求操作 | 是 | enum: read/write/execute/admin | — |
| 3 | 目标资源 | 是 | string（资源 URI / Skill ID） | 非空 |
| 4 | 上下文 | 否 | JSON | 含时间戳、会话 ID、来源 IP |
| 5 | 权限策略版本 | 否 | string | 默认最新版策略 |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
| ------ | ------ | ------ | -------- |
| 0 | 🔒安全校验 | 请求签名验证 + 防重放检查 | 签名不符→E-SEC-001 |
| 1 | 主体认证 | 验证主体标识有效性 | 主体不存在→E-AUTH-001 |
| 2 | 角色映射 | 解析主体→角色映射 | 映射缺失→E-AUTH-002 |
| 3 | 权限查询 | 查询角色→权限矩阵 | 权限不存在→E-AUTH-003 |
| 4 | 资源匹配 | 校验权限→资源范围 | 越权访问→E-SEC-002 |
| 5 | 最小权限检查 | 验证是否遵循最小权限原则 | 过度授权→告警 |
| 6 | 审计记录 | 写入 AUDIT 级日志（不可删除） | — |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "authorized": false,
    "subject": "",
    "role": "",
    "permission": "",
    "resource": "",
    "scope": "allowed | denied | conditional",
    "conditions": [],
    "audit_id": ""
  },
  "metadata": {
    "skill_id": "S-04-004",
    "skill_version": "1.0.0",
    "trace_id": "",
    "policy_version": "",
    "sources": []
  }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
| --------- | -------- | --------- | --------- | ---------------- |
| 请求签名无效 | E-SEC-001 | 拒绝并告警 | 不重试 | 连续 3 次→封禁 |
| 主体不存在 | E-AUTH-001 | 拒绝 | 不重试 | — |
| 角色映射缺失 | E-AUTH-002 | 拒绝并告警 | 不重试 | — |
| 权限查询超时 | E-TMO-001 | 降级为拒绝（安全优先） | 退避 2 次 | 重试后仍超时 |
| 资源越权访问 | E-SEC-002 | 拒绝并记录 | 不重试 | 连续 3 次→告警 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
| ------ | ------ | --------- |
| 权限判定准确率 | ≥99% | 100 标注样本（含越权样本必拒） |
| 越权拦截率 | 100% | 越权样本全量拦截 |
| 审计完整性 | 100% | 所有校验有审计记录 |
| 校验延迟 P95 | ≤50ms | 性能基准测试 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：Agent ID="yyc3-tianxie" + 操作="execute" + 资源="S-01-001" + 上下文={"session":"xxx"}
期望输出：authorized=true + role="决策统筹域" + permission="execute" + scope="allowed" + audit_id。

**输入**：Agent ID="yyc3-lingyun" + 操作="admin" + 资源="S-04-002" + 上下文={"session":"yyy"}
期望输出：authorized=false + scope="denied" + audit_id（越权拒绝）。

## 边界与限制

- 采用「安全优先」原则：校验失败时默认拒绝
- 权限策略更新需走规范 5.1 流程
- 审计日志不可删除，保留期 ≥180 天
- 不处理身份认证（身份认证由外部 IAM 系统），本卡只做权限校验

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：智云·守护（安全合规域 Owner）
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 权限策略矩阵更新时需同步更新本卡的策略版本引用
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-21）
