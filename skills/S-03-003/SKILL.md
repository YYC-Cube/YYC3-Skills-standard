---
skill.schema: "yyc3-skill/v1"
skill.id: "S-03-003"
skill.name: "质量·标准合规检查.Skill"
skill.domain: "质量管控域"
skill.id_domain: "S-03"
owner.agent: "格物·宗师"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["合规检查", "规则引擎", "标准比对", "门禁", "三元组", "checklist"]
skill.entry: "skills/S-03-003/SKILL.md"
updated_at: "2026-08-21"
---

# 质量·标准合规检查.Skill

> 收编卡：物理实现复用 managed 池「规则引擎扫描」范式（规则加载→逐条比对→违规清单→整改建议），泛化到标准合规检查域。
> 格物·宗师专属。

## 衔接的现有实现

| 现有技能 | 职责分工 |
| --------- | --------- |
| 规则引擎扫描范式（managed 池） | 提供「规则加载→逐条比对→违规清单→整改建议」四步执行框架 |
| 本卡 | 标准合规检查域的规则化门禁契约 |

## 功能概述

对交付物执行标准合规检查，加载标准规则集，逐条比对，输出「违规条目→位置→整改建议」三元组清单与合规 checklist 门禁结论。格物·宗师专属。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
| --- | ------ | ------ | ---------- | ----------- |
| 1 | 待检查交付物 | 是 | markdown/code/json/文件路径 | ≤10MB |
| 2 | 标准规则集编号 | 否 | string | 默认最新版标准 |
| 3 | 检查维度 | 否 | enum: 全量/安全/性能/规范 | 默认全量 |
| 4 | 严格度 | 否 | enum: strict/normal/lenient | 默认 normal |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
| ------ | ------ | ------ | -------- |
| 0 | 🔒安全校验 | 交付物来源权限 + 敏感扫描 | 不通过→E-SEC-* |
| 1 | 规则加载 | 拉取标准规则集（按维度过滤） | 规则版本有效性 |
| 2 | 规则编译 | 将规则编译为可执行检查项 | 编译成功率 100% |
| 3 | 逐条比对 | 规则集逐条与交付物比对 | 每条命中/未命中留痕 |
| 4 | 违规聚合 | 汇总违规清单 + 严重度分级 | P0/P1/P2 分级准确 |
| 5 | 整改建议 | 为每条违规生成可执行整改建议 | 建议可操作性校验 |
| 6 | 门禁判定 | 对照严格度阈值输出 PASS/FAIL | — |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "compliance_score": 0.0,
    "violations": [
      {
        "id": "",
        "rule_id": "",
        "level": "P0|P1|P2",
        "description": "",
        "location": "",
        "suggestion": ""
      }
    ],
    "checked_rules": 0,
    "passed_rules": 0,
    "gate": "PASS | FAIL"
  },
  "metadata": {
    "skill_id": "S-03-003",
    "skill_version": "1.0.0",
    "trace_id": "",
    "standard_version": "",
    "sources": []
  }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
| --------- | -------- | --------- | --------- | ---------------- |
| 规则集不存在 | E-INP-001 | 返回默认规则集 | 不重试 | — |
| 交付物不可解析 | E-INP-002 | 拒收附原因 | 不重试 | — |
| 检查超时 | E-TMO-001 | 分维度降级检查 | 退避 2 次 | 重试后仍超时 |
| 规则编译失败 | E-EXE-001 | 跳过失败规则并告警 | 不重试 | 失败率 >10% |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
| ------ | ------ | --------- |
| 规则覆盖率 | ≥95% | 标准规则集全量比对 |
| 违规检出准确率 | ≥92% | 50 标注样本（含正负样本） |
| 整改建议可执行率 | ≥85% | 人工评审可操作性 |
| 门禁判定一致性 | ≥98% | 与人工判定对比 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：一份 API 设计文档 + YYC3 规范 v1.1.0 规则集 + 全量维度 + strict 严格度
期望输出：compliance_score + violations[] 清单（P0/P1/P2 分级）+ gate 结论。

**输入**：一段 Python 代码 + 安全维度规则集 + normal 严格度
期望输出：安全合规分 + 安全违规清单 + 整改建议 + gate 结论。

## 边界与限制

- 只检查标准合规性，不做质量评分（质量评分用 S-03-001）
- 规则集未覆盖的条目标注「范围外」而非忽略
- gate=FAIL 时必须附可执行整改建议，不做空批评
- strict 严格度下 P0 违规即 FAIL；normal 下 P0 违规 ≥2 条才 FAIL

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：格物·宗师（质量管控域 Owner）
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 规则集更新时需同步更新本卡的规则集编号引用
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-21）
