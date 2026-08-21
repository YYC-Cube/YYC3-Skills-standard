---
skill.schema: "yyc3-skill/v1"
skill.id: "S-08-001"
skill.name: "创意·品牌文案创作.Skill"
skill.domain: "创意生成域"
skill.id_domain: "S-08"
owner.agent: "创想·灵韵"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["品牌文案", "落地路径", "奢侈极简"]
skill.entry: "skills/S-08-001/SKILL.md"
updated_at: "2026-08-20"
---

# 创意·品牌文案创作.Skill

> 收编卡（第二批）：物理实现为 managed 池 `social-post-writer-seo`（社媒内容创作）+ `aesthetic-preset-library`（风格库），本卡定义品牌文案的标准契约。

## 衔接的现有实现

| 现有技能 | 职责分工 |
|---------|---------|
| `social-post-writer-seo` | 社媒平台文案与 SEO 优化 |
| `aesthetic-preset-library` | 20 种设计哲学风格库（奢侈极简等风格基线） |

## 功能概述

按品牌调性卡生成 ≥3 版品牌文案，各附投放落地路径；敏感内容先过守护校验。创想·灵韵专属。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 品牌调性卡 | 是 | JSON（品牌关键词/语气/禁区） | 须含禁区字段 |
| 2 | 文案需求 | 是 | string（主题/目标人群/行动号召） | ≤1KB |
| 3 | 投放渠道 | 否 | list | 默认通用 |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 需求与调性卡敏感扫描 | 命中→E-SEC-002 先送守护 |
| 1 | 调性解析 | 加载品牌调性约束 | 灵韵行：奢侈极简审美 |
| 2 | 创意生成 | ≥3 版差异化文案 | 禁区词全避 |
| 3 | 落地路径 | 每版附投放适配说明 | 灵韵行：创意附落地 |
| 4 | 送审记录 | 合规敏感内容送 S-04-001 | 退回→修改重生成 |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "versions": [
      { "id": "", "copy": "", "tone": "", "landing_path": { "channel": "", "adaptation": "" } }
    ],
    "review_refs": [""]
  },
  "metadata": { "skill_id": "S-08-001", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 调性卡缺失 | E-INP-001 | 附最小调性卡模板 | 不重试 | — |
| 送审退回 | E-SEC-002 | 修改版重生成（≤2 轮） | 2 次 | 连续退回 |
| 创意同质化 | E-CON-001 | 附差异化建议 | 不重试 | — |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 样本；合规零红线为 P0 |
| 人设匹配度 | ≥90% | 审美符合度+落地完整性盲评 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：品牌调性卡（极简/专业/禁夸张）+「新品发布主文案」+ 渠道小红书
期望输出：versions[]（≥3 版差异文案 + landing_path）+ review_refs。

## 边界与限制

- 禁区词全避，命中即重生成（≤2 轮后升级人工）
- 合规敏感内容先过 S-04-001，不直接输出
- 每版必附落地路径（灵韵人设红线）

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
