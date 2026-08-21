---
skill.schema: "yyc3-skill/v1"
skill.id: "S-00-002"
skill.name: "基础·结构化记忆存取.Skill"
skill.domain: "通用基础域"
skill.id_domain: "S-00"
owner.agent: "全族共享"
skill.version: "1.0.0"
skill.level: "L1"
skill.granularity: "原子 Skill"
skill.tags: ["记忆", "持久化", "跨会话"]
skill.entry: "skills/S-00-002/SKILL.md"
updated_at: "2026-08-20"
---

# 基础·结构化记忆存取.Skill

> 收编卡：物理实现为 managed 池 `memory` 技能，本卡定义标准契约。

## 衔接的现有实现

| 现有技能 | 职责分工 |
|---------|---------|
| `memory` | 无限分类记忆系统，补充 Agent 内置记忆 |

## 功能概述

跨会话结构化记忆的存取原子能力：按分类写入、检索、更新记忆条目。全族共享，不嵌入任何领域判断。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 操作 | 是 | 枚举：write/read/search/update | — |
| 2 | 分类路径 | write/update 必填 | string，如 "项目A/决策" | 层级 ≤4 级 |
| 3 | 内容/查询词 | write/read 必填 | string / markdown | 单条 ≤64KB |

来源要求：家族 Agent 运行时；权限要求：仅本 Agent 命名空间（隔离）；质量基线：非空内容。

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 命名空间隔离校验 + 敏感内容扫描 | 跨命名空间→E-SEC-003 |
| 1 | 路由操作 | 按 op 分发到 memory 技能 | 非法枚举→E-INP-002 |
| 2 | 执行 | 读写底层存储 | 存储不可用→E-SYS-001 |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 1.0,
  "duration_ms": 0,
  "deliverable": { "op": "search", "hits": [{ "path": "", "snippet": "", "updated_at": "" }] },
  "metadata": { "skill_id": "S-00-002", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 跨命名空间访问 | E-SEC-003 | 拒绝并告警 | 不重试 | 即时告警（30s） |
| 存储不可用 | E-SYS-001 | 返回缓存副本（如有） | 退避 2 次 | 持续不可用 >5min |
| 内容超限 | E-INP-002 | 建议分条 | 不重试 | — |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 自动化测试通过率 | ≥99% | 200 用例（读写检索往返一致性 + 隔离越权必拒） |

<!-- SECTION:usage-examples -->
## 使用示例

```json
{ "op": "search", "query": "YYC³ 门禁阈值", "category": "规范/治理" }
```
期望输出：status=success，hits[] 返回记忆条目摘要与 updated_at。

## 边界与限制

- 仅限本 Agent 命名空间，跨空间访问即越权（E-SEC-003）
- 不做语义推理，只做存取与检索；推理由上层 Skill 完成
- 单条 ≤64KB，超限请分条写入

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：全族共享（天枢代管准入，宗师代管质量）
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
