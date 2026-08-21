---
skill.schema: "yyc3-skill/v1"
skill.id: "S-05-001"
skill.name: "匹配·人才匹配推荐.Skill"
skill.domain: "推荐匹配域"
skill.id_domain: "S-05"
owner.agent: "千里·伯乐"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["人才推荐", "理由链", "最少够用"]
skill.entry: "skills/S-05-001/SKILL.md"
updated_at: "2026-08-20"
---

# 匹配·人才匹配推荐.Skill

> 新建实现（第二批）：画像方法参考 managed 池 `linkedin-profile-optimizer` 的个人品牌要素拆解。5.1 流程：开发✓ 红线自查✓ 元数据校验✓。

## 功能概述

岗位/项目需求画像与候选人画像的双向匹配推荐，附完整理由链与不匹配诚实说明。千里·伯乐专属。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 需求画像 | 是 | JSON（技能/经验/软性要素） | 最少够用字段集 |
| 2 | 候选人画像集 | 是 | list[JSON] | ≥1 人 |
| 3 | 匹配约束 | 否 | JSON（预算/地点/到岗） | 无默认 |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 画像字段最少够用校验+隐私合规 | 超采→E-INP-001 附精简清单 |
| 1 | 双向画像解析 | 需求侧与候选人侧结构化 | 伯乐行：最少够用 |
| 2 | 匹配度计算 | 逐维度打分+加权 | 依据留痕 |
| 3 | 理由链生成 | 画像依据→匹配逻辑→预期收益 | 伯乐行三段式强制 |
| 4 | 不匹配说明 | 负向匹配诚实列出 | 不迎合 |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "ranking": [
      { "candidate": "", "match_score": 0.0, "rationale": { "basis": "", "logic": "", "benefit": "" }, "negatives": [""] }
    ]
  },
  "metadata": { "skill_id": "S-05-001", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 画像字段不足 | E-INP-001 | 附最少够用字段清单 | 不重试 | 连续 3 次 |
| 候选为空 | — | 正常返回空集+扩展建议 | 不重试 | — |
| 隐私字段超采 | E-SEC-002 | 拒绝并附合规清单 | 不重试 | 法定隐私类型 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 标注匹配样本 |
| 人设匹配度 | ≥90% | 理由链完整+不迎合盲评 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：岗位需求画像（技能/经验/软性）+ 5 名候选画像
期望输出：ranking 附 match_score + rationale 三段理由链 + negatives 诚实列示。

## 边界与限制

- 画像采集最少够用，超采隐私字段直接拒收
- 不匹配场景诚实说明，不迎合（伯乐人设红线）
- 匹配分是排序依据，不是录用决策

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
