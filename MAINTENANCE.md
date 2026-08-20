# 使用与维护指南

> 面向后续维护者：如何理解结构、执行校验、新增/修改技能。读完本文件即可独立接手。

## 1. 目录结构（是什么）

```
yyc3-skills-standard/
├── yyc3-skills-spec-v1.0.md        # 规范正文（六章+四附录，只读依据，不改动）
├── templates/                       # 模板三件套：元数据、字段说明、四模块设计模板
├── governance/                      # 治理：评测门禁、发布流程、台账模板、命名速查
├── cards/                           # 22 张定义卡片（设计蓝图）
├── skills/                          # ★ 技能库本体：22 个技能单元 + INDEX.md 总索引
├── walkthrough/                     # 校验器 + 演练记录（含反向用例）
├── compliance/                      # ★ 合规体系：审计器、台账、抽检、闭环记录
└── mapping/                         # 87 个存量技能的九域映射（收编依据）
```

每个技能单元的标准结构（以 `skills/S-01-001/` 为例）：

```
SKILL.md
 ├─ frontmatter（12 字段元数据，yyc3-skill/v1）
 ├─ 功能概述
 ├─ 模块一：输入定义（参数表 + 来源/权限/质量基线）
 ├─ 模块二：处理逻辑（步骤表，🔒首节点安全校验 + 风格约束行）
 ├─ 模块三：输出规范（标准信封 JSON）
 ├─ 模块四：异常处理（三类场景表）
 ├─ 评测指标（对齐 4.5 门禁）
 ├─ 使用示例（真实输入 + 期望输出）
 ├─ 边界与限制（红线式边界）
 └─ 维护说明（责任人 + 迭代入口）
```

## 2. 日常校验（怎么查）

```bash
cd ~/Documents/AutoClaw/yyc3-skills-standard

# 全库条款级审计（9 条款 × 全部技能，更新 compliance/ 台账）
python3 compliance/audit_skills.py
# 期望输出：all_pass: true, failed: 0；exit=0

# 单件元数据校验（新增/修改后必跑）
python3 walkthrough/validate_metadata.py <某个yaml或frontmatter文件>

# 抽检重跑（可选，验证核心逻辑）
python3 compliance/sampling_test.py
```

台账文件（audit-result.json / compliance-ledger.md）每次运行自动覆盖更新——这就是「可复核」的机制：任何人任何时候重跑都得到同一结论。

## 3. 新增技能（怎么加）

1. **定坐标**：按规范 2.2/2.3 确定域（S-XX）、层级（L1-L3）、粒度；沿用 ID 编号规则 `S-XX-NNN`（同域递增，ID 永不复用）。
2. **抄模板**：复制 `templates/yyc3-skill-v1.metadata.template.yaml` + `templates/skill-design-template.md` 到 `skills/S-XX-NNN/SKILL.md`。
3. **填四模块**：按模板逐节填写；首节点安全校验与风格约束行（查模板附录对照表）不可省。
4. **补三节**：使用示例、边界与限制、维护说明（3.4 六要素硬要求）。
5. **过校验**：跑第 2 节两条命令，直到全 PASS。
6. **登记**：INDEX.md 加一行 + 版本记录加一条；走规范 5.1 流程（安全审计→质量评测→灰度→正式）。

## 4. 修改技能（怎么改）

### 4.1 前置门禁（强制，v2 起）

**所有新增/修改技能必须先跑校验再提交**，未过校验的变更不得写入 skills/ 目录：

```bash
# 步骤 1：修改前备份
cp skills/S-XX-NNN/SKILL.md /tmp/

# 步骤 2：完成你的修改（编辑 SKILL.md）

# 步骤 3：跑校验（必须 exit=0 才可提交）
python3 compliance/audit_skills.py
# 拦截时按 failing_skills 提示修复；实测样例见 compliance/gate-drill-record.json

# 步骤 4：通过后提交，并在 INDEX.md 版本记录登记
```

门禁规则（audit_skills.py v2，11 条款）：v1.0.0 验收中暴露的四类共性问题已前置为自动检查——
C3.4a 使用示例、C3.4b 边界与限制（≥3 条）、C3.4c 维护说明、C3.2.4 异常三场景显式分类；另含命名正则 v2 与风格关键词检查。回放验证：已知问题 5/5 命中、存量 22 件零误伤（audit-v2-replay.json）。

### 4.2 版本与台账

- 任何改动先看 `skill.version`：结构变更升主版本、行为变化升次版本、修复升修订号（判定决策树见 governance/naming-version-cheatsheet.md）。
- 改完必须：重跑 audit → 更新 INDEX.md 版本记录 → 在 compliance/ 台账留痕。
- 收编型技能（11 件）改动契约时：只改标准卡，managed 池物理实现不动；契约不兼容即升主版本并通知所有消费方。

## 5. 状态一览（现状）

- 22 件技能：198/198 条款检查 PASS（2026-08-20 终审）
- 抽检：5/22（23%）真实调用全 PASS，留档 compliance/sampling-records.json
- 缺口与扩展位：S-08 域另有 21 个存量创意技能可按需收编；mapping/ 里有完整映射底账

## 6. 常见问题

**Q：audit 报 C6 风格缺关键词？** 
A：对应技能的正文（frontmatter 之后）没有 Owner Agent 的风格产出物关键词。查 `compliance/audit_skills.py` 的 STYLE_KEYS 表，在边界/处理逻辑节自然补入（参考 S-07-002 的修复样例）。

**Q：想改规范条款本身？** 
A：不行——规范是既定标准（out-of-scope）。规范修订需走它自己 5.1 的流程，技能库只做落地。

**Q：收编件和 managed 池什么关系？** 
A：标准卡=契约与治理登记，managed 池=物理实现。收编不改实现，只统一契约；见 mapping/ 目录。
