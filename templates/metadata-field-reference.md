# yyc3-skill/v1 元数据字段校验说明

> 配套文件：`yyc3-skill-v1.metadata.template.yaml`（空白模板）· `yyc3-skill-v1.example.yaml`（填写示例）
> 校验器：`walkthrough/validate_metadata.py`（Python 3，无第三方依赖，含内置规则）

## 1. 字段总表

| 字段 | 必填 | 类型 | 取值域 / 格式约束 | 校验失败示例 |
|------|------|------|------------------|-------------|
| skill.schema | 是 | string | 恒为 `yyc3-skill/v1` | 写成 v2、拼写错误 |
| skill.id | 是 | string | 正则 `^S-\d{2}-\d{3}$`；域号必须等于 skill.id_domain 的数字 | `S-3-01`（位数错）、`S-04-001` 配 `id_domain: S-03`（域号不一致） |
| skill.name | 是 | string | 非空；建议格式「领域简称·能力描述.Skill」 | 空串、纯空格 |
| skill.domain | 是 | string | 九个法定域名之一（见下表） | 「质量域」（缩写不合法） |
| skill.id_domain | 是 | string | S-00 ~ S-08 | `S-09`（超界） |
| owner.agent | 是 | string | 八位家族成员全名或「全族共享」（见下表） | 「宗师」（须全名「格物·宗师」） |
| skill.version | 是 | string | 正则 `^\d+\.\d+\.\d+$` | `1.0`、`v1.0.0`、`1.0.0-beta`（本版不含预发布段） |
| skill.level | 是 | string | `L1` / `L2` / `L3` | `l2`（小写）、`L4` |
| skill.granularity | 是 | string | `原子 Skill` / `组合 Skill` / `场景 Skill`；L3 必须为「场景 Skill」 | `组合`（缺后缀）、L3 配「组合 Skill」 |
| skill.tags | 是 | list[str] | 1~6 个非空字符串 | 空数组、7 个标签、含空串 |
| skill.entry | 是 | string | 非空相对路径，建议 `skills/<skill.id>/SKILL.md` | 绝对路径、空串 |
| updated_at | 是 | date | `YYYY-MM-DD`（ISO 8601） | `2026/08/20`、`08-20-2026` |

## 2. 法定取值域

### 2.1 域编号 ↔ 域名 ↔ Owner Agent 映射表

| id_domain | domain | owner.agent |
|-----------|--------|-------------|
| S-00 | 通用基础域 | 全族共享 |
| S-01 | 决策统筹域 | 元启·天枢 |
| S-02 | 意图路由域 | 言启·千行 |
| S-03 | 质量管控域 | 格物·宗师 |
| S-04 | 安全合规域 | 智云·守护 |
| S-05 | 推荐匹配域 | 千里·伯乐 |
| S-06 | 经营分析域 | 语枢·万物 |
| S-07 | 预测预警域 | 预见·先知 |
| S-08 | 创意生成域 | 创想·灵韵 |

三字段一致性规则：`skill.id` 的域号 == `skill.id_domain` == 映射表中 `domain` 对应编号；`owner.agent` 必须等于映射表中该域的 Owner（S-00 恒为「全族共享」）。三者任一不一致即校验失败。

### 2.2 层级与粒度组合约束

| level | 合法 granularity |
|-------|-----------------|
| L1 | 原子 Skill（仅） |
| L2 | 原子 Skill / 组合 Skill |
| L3 | 场景 Skill（仅） |

### 2.3 版本号规则（与规范 3.3 对齐）

- 主版本：输入输出结构变更，不兼容旧版调用
- 次版本：新增能力、优化逻辑，向下兼容
- 修订号：bug 修复、规则微调
- 本版 schema 不支持预发布后缀（`-beta` 等）；需要时升 v2 schema

## 3. 校验器使用方法

```bash
python3 walkthrough/validate_metadata.py templates/yyc3-skill-v1.example.yaml
# 输出：PASS / FAIL + 逐条错误清单（字段名 + 失败原因）
```

校验器内置规则（与本文档第 1、2 节一一对应）：12 个必填字段存在性、类型正则、取值域枚举、三字段一致性、层级-粒度组合合法性。

## 4. 常见填写错误 Top 5

1. `owner.agent` 写简称（须八位成员全名）
2. `skill.id` 域号与 `skill.id_domain` 不一致
3. L3 Skill 的 granularity 误写「组合 Skill」
4. `updated_at` 用了斜杠日期格式
5. tags 为空数组（至少 1 个标签）
