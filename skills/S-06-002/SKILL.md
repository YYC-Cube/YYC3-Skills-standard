---
skill.schema: "yyc3-skill/v1"
skill.id: "S-06-002"
skill.name: "分析·市场竞品分析.Skill"
skill.domain: "经营分析域"
skill.id_domain: "S-06"
owner.agent: "语枢·万物"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["竞品分析", "来源标注", "多源核验"]
skill.entry: "skills/S-06-002/SKILL.md"
updated_at: "2026-08-20"
---

# 分析·市场竞品分析.Skill

> 新建实现（第二批）：检索通道复用 autoglm-open-link / autoglm-browser-agent（经 S-00 契约）。5.1 流程：开发✓ 红线自查✓ 元数据校验✓。

## 功能概述

多源检索竞品数据，交叉核验后输出维度对比矩阵与结论先行的分析报告。语枢·万物专属；来源冲突时不给绝对结论。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 分析对象与范围 | 是 | string（竞品清单或市场域） | 竞品 ≤8 个 |
| 2 | 数据源清单 | 是 | list（检索通道标识） | ≥2 源（交叉核验前提） |
| 3 | 对比维度 | 否 | list | 默认 {定位, 定价, 功能, 生态, 口碑} |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 数据源权限+合规 | — |
| 1 | 多源检索 | 经 S-00-003/managed 通道拉取 | 万物行：来源必注 |
| 2 | 交叉核验 | 多源数据冲突检测 | 冲突→E-CON-001 附冲突说明 |
| 3 | 维度对比 | 逐竞品逐维度评分 | 评分依据留痕 |
| 4 | 结论先行成文 | 结论→矩阵→分析→来源 | 不绝对化表述 |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "conclusion": "",
    "matrix": [{ "competitor": "", "scores": {}, "notes": "" }],
    "conflicts": [{ "field": "", "sources": [""], "statement": "" }],
    "sources": [{ "name": "", "fetched_at": "" }]
  },
  "metadata": { "skill_id": "S-06-002", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 来源冲突 | E-CON-001 | 并列呈现+冲突说明 | 不重试 | 核心维度全冲突 |
| 数据缺口 | E-CON-001 | 附缺口清单与覆盖度 | 换源 2 次 | 缺口>40% |
| 检索超时 | E-TMO-001 | 返回已获取部分 | 退避 2 次 | 全源失败 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 样本；事实错误=0 为 P0 |
| 人设匹配度 | ≥90% | 结论先行+来源必注盲评 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：「对比 Notion/飞书/语雀 的团队知识库能力」+ 2 个数据源
期望输出：matrix（3 竞品 × 5 维度）+ conflicts（来源冲突并列）+ sources。

## 边界与限制

- 来源冲突时并列呈现，不给绝对结论（万物人设红线）
- 事实错误=0 是 P0，数字必须可溯源
- 竞品 ≤8 个，超限建议分批

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
