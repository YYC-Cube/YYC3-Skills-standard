---
skill.schema: "yyc3-skill/v1"
skill.id: "S-05-002"
skill.name: "匹配·工具选型推荐.Skill"
skill.domain: "推荐匹配域"
skill.id_domain: "S-05"
owner.agent: "千里·伯乐"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["工具选型", "理由链", "技能发现"]
skill.entry: "skills/S-05-002/SKILL.md"
updated_at: "2026-08-20"
---

# 匹配·工具选型推荐.Skill

> 收编卡：物理实现为 managed 池 `find-skills`（"how do I do X"式技能发现），本卡泛化为工具/技能/方案选型推荐契约。

## 衔接的现有实现

| 现有技能 | 职责分工 |
|---------|---------|
| `find-skills` | 按需求发现并安装技能（选型推荐的技能库特例） |
| 本卡 | 泛化为任意工具选型：需求画像→候选检索→维度评分→理由链 |

## 功能概述

按需求画像从候选集（技能库/工具市集/技术方案）中生成选型推荐，附完整理由链。千里·伯乐专属。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 选型需求 | 是 | string / 结构化 JSON | ≤2KB |
| 2 | 候选集 | 否 | list 或检索源标识 | 默认经 S-00-003 检索家族资产库 |
| 3 | 评估维度 | 否 | list | 默认 {匹配度, 成本, 维护性, 生态} |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 需求扫描 + 画像最少够用校验 | 超采→E-INP-001 附精简建议 |
| 1 | 需求画像 | 提取选型关键因子 | 伯乐行：最少够用 |
| 2 | 候选检索 | 资产库检索 / 外部市集 | 候选<3→E-CON-002 附扩展建议 |
| 3 | 维度评分 | 逐候选逐维度打分 | 评分依据留痕 |
| 4 | 理由链生成 | 画像依据→匹配逻辑→预期收益 | 伯乐行三段式强制 |
| 5 | 不匹配说明 | 诚实列出负向匹配项 | 不迎合 |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "ranking": [
      { "candidate": "", "score": 0.0, "rationale": { "basis": "", "logic": "", "benefit": "" }, "negatives": [""] }
    ]
  },
  "metadata": { "skill_id": "S-05-002", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 候选不足 | E-CON-002 | 附扩展检索建议 | 不重试 | 空候选 |
| 画像字段不足 | E-INP-001 | 附最少够用字段清单 | 不重试 | 连续 3 次 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 标注选型样本 |
| 人设匹配度 | ≥90% | 理由链完整性 + 不迎合盲评 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：「需要一个能做 RAG 的向量库，预算有限，团队 Go 栈」
期望输出：ranking（候选含理由链 basis/logic/benefit）+ negatives。

## 边界与限制

- 候选不足 3 个时附扩展检索建议，不强行凑数
- 评分依据留痕可复核，不接受无依据打分
- 不收受「推荐位」类干预，排序只看维度分

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
