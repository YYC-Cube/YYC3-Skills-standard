---
skill.schema: "yyc3-skill/v1"
skill.id: "S-08-002"
skill.name: "创意·方案框架设计.Skill"
skill.domain: "创意生成域"
skill.id_domain: "S-08"
owner.agent: "创想·灵韵"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["方案设计", "奢侈极简", "落地路径"]
skill.entry: "skills/S-08-002/SKILL.md"
updated_at: "2026-08-20"
---

# 创意·方案框架设计.Skill

> 收编卡（第二批）：物理实现为 managed 池 `frontend-slides` / `website-builder` / `frontend-page-design` 的方案骨架生成经验，本卡定义通用方案框架设计契约。

## 衔接的现有实现

| 现有技能 | 职责分工 |
|---------|---------|
| `frontend-page-design` / `website-builder` / `frontend-slides` | 页面/建站/演示的框架落地工具链 |

## 功能概述

为方案主题生成结构化框架（章节骨架+要点+落地路径），遵循奢侈极简审美。创想·灵韵专属。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 方案主题与目标 | 是 | string ≤2KB | 可结构化 |
| 2 | 受众画像 | 是 | JSON | 最少够用 |
| 3 | 篇幅与载体 | 否 | 枚举 | 默认 中篇/文档 |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 主题敏感扫描 | — |
| 1 | 框架创意 | 生成差异化骨架方案 ≥2 | 灵韵行：奢侈极简 |
| 2 | 结构化组织 | 结论先行骨架+章节要点 | 逻辑闭合校验 |
| 3 | 落地路径 | 实现载体与工具链建议 | 灵韵行：创意附落地 |
| 4 | 输出 | 框架+要点+路径 | — |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "frameworks": [
      { "id": "", "outline": [{ "section": "", "points": [""] }], "logic_check": "PASS", "landing": { "carrier": "", "tools": [""] } }
    ]
  },
  "metadata": { "skill_id": "S-08-002", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 主题模糊 | E-CON-001 | 附澄清问题 | 不重试 | 连续 3 次 |
| 逻辑不闭合 | E-CON-001 | 附断点说明重生成 | 1 次 | — |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 样本骨架完整性 |
| 人设匹配度 | ≥90% | 审美与落地性盲评 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：「年度技术分享方案框架」+ 受众（新员工）+ 载体（文档）
期望输出：frameworks[]（≥2 版骨架 + logic_check + landing.tools）。

## 边界与限制

- 逻辑不闭合的框架不出手，附断点说明重生成
- 审美对齐奢侈极简，拒绝堆砌
- 框架是脚手架，内容填充归各领域技能

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
