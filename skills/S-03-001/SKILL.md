---
skill.schema: "yyc3-skill/v1"
skill.id: "S-03-001"
skill.name: "质量·代码质量评测.Skill"
skill.domain: "质量管控域"
skill.id_domain: "S-03"
owner.agent: "格物·宗师"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["代码审查", "质量评分", "三元组", "checklist"]
skill.entry: "skills/S-03-001/SKILL.md"
updated_at: "2026-08-20"
---

# 质量·代码质量评测.Skill

> 收编卡：物理实现复用 managed 池 `indexing-issue-auditor` 的「扫描→问题→位置→修复建议」范式（该技能本身面向 SEO/站点架构，本卡将其输出范式泛化到代码质量域）。
> 本卡即规范 walkthrough 演练件，模板可用性已验证（见 walkthrough/skill-walkthrough-S-03-001.md）。

## 衔接的现有实现

| 现有技能 | 职责分工 |
|---------|---------|
| `indexing-issue-auditor` | 站点审计三元组输出范式（问题→位置→修复建议） |
| 本卡 | 代码质量域的量化 checklist 评测契约 |

## 功能概述

对代码/技术交付物执行量化 checklist 评测，输出「问题→位置→修复建议」三元组与门禁结论。格物·宗师专属。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 待评测代码/交付物 | 是 | markdown/code/文件路径 | ≤10MB |
| 2 | 评测标准编号 | 否 | string | 默认最新版标准 |
| 3 | 维度权重 | 否 | JSON | 默认 {正确性:0.3, 可读性:0.2, 安全:0.3, 性能:0.2} |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 交付物来源权限 + 敏感扫描 | 不通过→E-SEC-* |
| 1 | 标准加载 | 拉取量化 checklist | 版本有效性 |
| 2 | 逐项检查 | checklist 逐条比对 | 每条命中/未命中留痕 |
| 3 | 评分计算 | 加权汇总 | 权重和=1 |
| 4 | 三元组生成 | 问题→位置→修复建议 + P0/P1/P2 | 宗师行格式强制 |
| 5 | 门禁判定 | 对照阈值输出 PASS/FAIL | — |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "score": { "total": 0.0, "by_dimension": {} },
    "problems": [{ "id": "", "level": "P0|P1|P2", "description": "", "location": "", "suggestion": "" }],
    "gate": "PASS | FAIL"
  },
  "metadata": { "skill_id": "S-03-001", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 代码不可解析 | E-INP-002 | 拒收附原因 | 不重试 | — |
| 评测超时 | E-TMO-001 | 分模块降级评测 | 退避 2 次 | 重试后仍超时 |
| 置信度不足 | E-CON-001 | 附告警 | 不重试 | <0.85 且发布门禁用途 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 标注样本 |
| 人设匹配度 | ≥90% | 三元组格式规范性盲评 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：一份 2000 行的 Python 模块 + 默认权重
期望输出：score 总分 + problems[] 三元组（P0/P1/P2 分级）+ gate 结论。

## 边界与限制

- 只评交付物质量，不评作者（对事不对人）
- checklist 未覆盖的长尾问题标注「范围外」而非忽略
- gate=FAIL 时必须附可执行修复建议，不做空批评

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
