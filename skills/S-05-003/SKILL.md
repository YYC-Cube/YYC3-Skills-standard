---
skill.schema: "yyc3-skill/v1"
skill.id: "S-05-003"
skill.name: "匹配·用户画像构建.Skill"
skill.domain: "推荐匹配域"
skill.id_domain: "S-05"
owner.agent: "千里·伯乐"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["画像构建", "特征抽取", "理由链", "画像", "维度"]
skill.entry: "skills/S-05-003/SKILL.md"
updated_at: "2026-08-21"
---

# 匹配·用户画像构建.Skill

> 收编卡：物理实现复用 managed 池「特征抽取」范式（多源数据→特征维度→画像向量），泛化到 Agent 用户画像构建域。
> 千里·伯乐专属。

## 衔接的现有实现

| 现有技能 | 职责分工 |
| --------- | --------- |
| 特征抽取范式（managed 池） | 提供「多源数据→特征维度→画像向量」抽取框架 |
| 本卡 | Agent 用户画像构建契约 |

## 功能概述

对多源用户数据（行为日志、偏好声明、历史交互、上下文环境）执行特征抽取与画像构建，输出结构化画像向量与维度权重理由链。画像构建遵循最少够用原则，禁止超采。千里·伯乐专属。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 |
| --- | ------ | ------ | ---------- | ----------- |
| 1 | 用户标识 | 是 | string（User ID / Agent ID） | 非空 |
| 2 | 多源数据集 | 是 | JSON（行为/偏好/交互/上下文） | ≥2 源 |
| 3 | 画像维度配置 | 否 | JSON | 默认 5 维（基础/偏好/能力/行为/上下文） |
| 4 | 抽取深度 | 否 | enum: shallow/standard/deep | 默认 standard |
| 5 | 隐私等级 | 否 | enum: public/internal/confidential | 默认 internal |

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 |
| ------ | ------ | ------ | -------- |
| 0 | 🔒安全校验 | 数据源合法性 + 隐私等级校验 | 超采→E-INP-001 附精简清单 |
| 1 | 多源数据解析 | 行为/偏好/交互/上下文结构化 | 缺失字段→标注 |
| 2 | 特征抽取 | 逐维度抽取特征向量 | 抽取依据留痕 |
| 3 | 画像向量构建 | 加权聚合生成画像向量 | 权重理由链三段式 |
| 4 | 维度校验 | 校验画像完整性与一致性 | 缺失维度→E-OUT-001 |
| 5 | 理由链生成 | 画像依据→抽取逻辑→画像结论 | 伯乐行三段式强制 |
| 6 | 隐私脱敏 | 敏感字段标记与脱敏 | 符合隐私等级 |

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "user_id": "",
    "profile_vector": {
      "basic": {},
      "preference": {},
      "capability": {},
      "behavior": {},
      "context": {}
    },
    "dimension_weights": [],
    "reasoning_chain": "",
    "completeness": 0.0,
    "privacy_level": "internal"
  },
  "metadata": {
    "skill_id": "S-05-003",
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
| 数据源非法 | E-INP-001 | 拒绝并附精简清单 | 不重试 | — |
| 特征抽取失败 | E-EXT-001 | 降级为粗粒度画像 | 退避 2 次 | 画像完整度 <60% |
| 维度冲突 | E-CFL-001 | 标注冲突并保留双值 | 不重试 | 冲突维度 ≥3 |
| 画像构建超时 | E-TMO-001 | 返回已有部分画像 | 退避 2 次 | 重试后仍超时 |
| 隐私等级越权 | E-SEC-001 | 拒绝并告警 | 不重试 | — |

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
| ------ | ------ | --------- |
| 画像完整度 | ≥95% | 100 标注样本维度覆盖率 |
| 特征抽取准确率 | ≥90% | 抽取特征与标注对齐 |
| 画像构建延迟 P95 | ≤500ms | 性能基准测试 |
| 隐私合规率 | 100% | 敏感字段全量脱敏 |
| 维度合理性 | ≥85% | 专家评审 5 维权重 |

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：User ID="user-001" + 数据集={"behavior": [...], "preference": [...]} + 深度="standard" + 隐私="internal"
期望输出：profile_vector 五维完整 + completeness=0.96 + reasoning_chain 三段式 + privacy_level="internal"。

**输入**：User ID="user-002" + 数据集={"behavior": [...]} + 深度="shallow"
期望输出：profile_vector 部分维度（基础+行为）+ completeness=0.40 + 降级告警。

## 边界与限制

- 遵循最少够用原则，禁止超采字段
- 画像构建仅用于推荐匹配，不用于画像交易
- 敏感字段必须脱敏后输出
- 画像版本需走规范 5.1 流程更新
- 不处理画像存储（存储由外部系统），本卡只做构建

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任人：千里·伯乐（推荐匹配域 Owner）
- 版本迭代走规范 5.1 流程并在 INDEX.md 登记
- 画像维度配置变更时需同步更新本卡的维度引用
- 变更记录写入 CHANGELOG（首次入库 v1.0.0，2026-08-21）
