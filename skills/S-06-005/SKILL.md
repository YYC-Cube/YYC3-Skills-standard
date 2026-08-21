---
skill.schema: "yyc3-skill/v1"
skill.id: "S-06-005"
skill.name: "分析·优化建议.Skill"
skill.domain: "经营分析域"
skill.id_domain: "S-06"
owner.agent: "语枢·万物"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["优化建议", "改进方案", "ROI评估", "结论", "来源"]
skill.entry: "skills/S-06-005/SKILL.md"
updated_at: "2026-08-21"
---

# 分析·优化建议.Skill

> 收编卡：物理实现复用 managed 池「优化推荐」范式（诊断结论→改进方案→ROI评估），泛化到 Agent 优化建议域。
> 语枢·万物专属。

## 衔接的现有实现

| 现有技能 | 职责分工 |
| --------- | --------- |
| 优化推荐范式（managed 池） | 提供「诊断结论→改进方案→ROI评估」推荐框架 |
| 本卡 | Agent 优化建议契约 |

## 功能概述

基于诊断/根因结论生成优化建议，构建改进方案、量化预期收益与实施成本，输出优先级排序的优化建议清单。结论先行，来源必注。语枢·万物专属。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
| --- | ------ | ------ | ---------- | ----------- |
| 1 | 诊断结论 | 是 | JSON（来自 S-06-003/S-06-004） | 非空 |
| 2 | 优化目标 | 是 | JSON（降本/提效/提质/合规） | ≥1 项 |
| 3 | 约束条件 | 否 | JSON（预算/人力/时间） | 默认无约束 |
| 4 | 评估方法 | 否 | enum: roi/impact/both | 默认 both |
| 5 | 建议数量 | 否 | int | 默认 top 5 |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
| ------ | ------ | ------ | -------- |
| 0 | 🔒安全校验 | 诊断结论完整性 + 优化目标合法性 | 缺结论→E-INP-001 |
| 1 | 改进点识别 | 从结论提取可改进点 | 改进依据留痕 |
| 2 | 方案生成 | 逐改进点生成候选方案 | 方案来源可溯 |
| 3 | ROI 评估 | 量化预期收益与实施成本 | 评估依据留痕 |
| 4 | 优先级排序 | 按 ROI/影响力排序 | 排序结论先行 |
| 5 | 建议清单生成 | 输出建议+ROI+来源 | 万物行：结论+来源 |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "suggestions": [
      {
        "id": "",
        "title": "",
        "description": "",
        "target": "",
        "expected_benefit": 0.0,
        "implementation_cost": 0.0,
        "roi": 0.0,
        "priority": "high | medium | low",
        "timeline": "",
        "evidence_sources": []
      }
    ],
    "ranking_conclusion": "",
    "data_sources": []
  },
  "metadata": {
    "skill_id": "S-06-005",
    "skill_version": "1.0.0",
    "trace_id": "",
    "sources": []
  }
}
```

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
| --------- | -------- | --------- | --------- | ---------------- |
| 诊断结论缺失 | E-INP-001 | 拒绝并附精简清单 | 不重试 | — |
| 改进点识别失败 | E-IDF-001 | 降级为粗粒度建议 | 退避 2 次 | 改进点 <1 |
| ROI 评估失败 | E-ROI-001 | 降级为定性评估 | 不重试 | — |
| 建议生成超时 | E-TMO-001 | 返回已有部分建议 | 退避 2 次 | 重试后仍超时 |
| 建议冲突 | E-CFL-001 | 标注冲突并保留双方案 | 不重试 | 冲突建议 ≥3 |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
| ------ | ------ | --------- |
| 建议采纳率 | ≥80% | 建议实施跟踪 |
| ROI 评估准确率 | ≥85% | 与实际收益对齐 |
| 建议生成延迟 P95 | ≤500ms | 性能基准测试 |
| 结论可溯率 | 100% | 建议来源全量标注 |
| 优先级排序合理性 | ≥90% | 专家评审排序 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：诊断结论={"bottlenecks":["节点A"], "root_cause":"..."} + 优化目标=["提效"] + 约束={"预算":10万}
期望输出：suggestions 5 条 + ranking_conclusion 三段式 + data_sources + ROI 量化。

**输入**：诊断结论={} + 优化目标=[]
期望输出：status="error" + 错误码 E-INP-001 + 精简清单。

## 边界与限制

- 结论先行，来源必注
- 仅生成优化建议，不负责实施（实施由外部系统）
- ROI 评估基于历史数据与经验模型，存在不确定性
- 建议版本需走规范 5.1 流程更新
- 不处理建议存储（存储由外部系统），本卡只做建议

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：语枢·万物（经营分析域 Owner）
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 评估方法变更时需同步更新本卡的方法引用
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-21）
