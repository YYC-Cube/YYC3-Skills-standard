---
skill.schema: "yyc3-skill/v1"
skill.id: "S-06-001"
skill.name: "分析·证券行情分析.Skill"
skill.domain: "经营分析域"
skill.id_domain: "S-06"
owner.agent: "语枢·万物"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["证券分析", "结论先行", "来源标注"]
skill.entry: "skills/S-06-001/SKILL.md"
updated_at: "2026-08-20"
---

# 分析·证券行情分析.Skill

> 收编卡：物理实现为 managed 池 `a-stock-analysis` + `autoglm-stock-analysis` + `financial-suite` + `gildata-finance-data`，本卡统一为标准契约。

## 衔接的现有实现

| 现有技能 | 职责分工 |
|---------|---------|
| `a-stock-analysis` / `autoglm-stock-analysis` | A股实时行情与分时量能 |
| `financial-suite` | 金融与资本市场统一入口 |
| `gildata-finance-data` | 金融数据源 |

## 功能概述

证券/基金行情的数据洞察分析：结论先行、数字必核、来源必注。语枢·万物专属。（趋势预测成分归 S-07-001，不在本卡范围。）

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
|---|------|------|----------|-----------|
| 1 | 标的 | 是 | 股票/基金代码或名称 | ≤10 个标的 |
| 2 | 分析周期 | 否 | 枚举：日内/周/月 | 默认日内 |
| 3 | 数据源 | 否 | 枚举 | 默认 financial-suite 路由 |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
|------|------|------|--------|
| 0 | 🔒安全校验 | 数据源权限 + 合规声明（非投资建议） | 万物行：不绝对化 |
| 1 | 数据获取 | 行情拉取（实时/延迟标注） | 数据缺口>30%→E-CON-001 |
| 2 | 数字核验 | 关键指标交叉核对 | 万物行：数字必核 |
| 3 | 结论先行组织 | 结论→指标→分析→来源 | 来源必注强制 |
| 4 | 输出 | 附风险提示与免责声明 | — |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "conclusion": "结论先行摘要",
    "indicators": [{ "name": "", "value": 0, "delta": 0 }],
    "analysis": "",
    "sources": [{ "name": "", "fetched_at": "", "latency": "realtime|delayed" }],
    "disclaimer": "不构成投资建议"
  },
  "metadata": { "skill_id": "S-06-001", "skill_version": "1.0.0", "trace_id": "", "audit_ref": "", "sources": [] }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
|---------|--------|---------|---------|----------------|
| 数据缺口 | E-CON-001 | 附缺口清单与覆盖度声明 | 换源重试 2 次 | 缺口>50% |
| 行情源不可用 | E-SYS-001 | 标注数据时效降级 | 退避 2 次 | 全源不可用 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
|------|------|---------|
| 核心场景准确率 | ≥95% | 50 样本；数字零差错为 P0 一票否决 |
| 人设匹配度 | ≥90% | 结论先行+来源必注盲评 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：标的 600519，周期=月
期望输出：conclusion（结论先行）+ indicators[] + sources[]（含时效标注）+ 免责声明。

## 边界与限制

- 不构成投资建议（强制免责声明）
- 数据缺口 >30% 必须显式声明覆盖度，不静默降级
- 预测成分归 S-07-001，本技能只做现状分析

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：对应 Owner Agent
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-20）
