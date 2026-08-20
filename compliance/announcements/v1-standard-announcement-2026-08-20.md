# v1.0 正式标准发布公告

> 公告编号：YYC3-AN-2026-0820-01 | 发布：元启·天枢（规范登记方）| 生效：即时（2026-08-20）

**致：全体技能维护人员**

（按规范 2.2 Owner 映射：言启·千行、格物·宗师、智云·守护、千里·伯乐、语枢·万物、预见·先知、创想·灵韵，及 S-00 代管方）

《YYC³ Skills 标准设计规范》v1.0.0 已完成真实达标验收并正式关闭（结项报告 YYC3-VA-2026-0820-01）。现发布如下强制规则：

## 一、校验前置规则（强制，即日生效）

**所有技能的新增与修改，必须先通过 `audit_skills.py` 校验（exit=0），再提交。** 未通过校验的变更不得写入 skills/ 目录；绕过校验直接提交的变更视为合规违规，将开立修复单（流程见《月度抽检闭环规则 v1.0》）。

## 二、校验调用方式

```bash
cd /Users/yanyu/Documents/AutoClaw/yyc3-skills-standard
python3 compliance/audit_skills.py
# exit=0 且 all_pass=true → 可提交
# exit=1 → 按 failing_skills 中「技能×条款」提示修复后重跑
```

校验器为 v2（11 条款/技能）：元数据 12 字段、四模块结构、首节点安全校验、输出信封、异常三场景显式分类、命名规范、使用示例/边界与限制(≥3条)/维护说明三节、量化门禁、Owner 风格关键词。

## 三、提交操作步骤（五步）

1. 备份：`cp skills/S-XX-NNN/SKILL.md /tmp/`
2. 修改你的技能（四模块+三节齐备）
3. 跑校验（见上），直到 exit=0
4. 登记：INDEX.md 版本记录加一行（版本号按语义化规则：结构变更升主/行为变化升次/修复升修订）
5. 台账留痕：compliance/compliance-master-ledger.json 追加变更条目

## 四、配套生效文件

- 基线快照（只读）：compliance/archive-v1.0.0/（12 文件，SHA-256 清单在 manifest-sha256.txt）
- 性能基线：compliance/perf/perf-baseline-report-v1.0.md（后续迭代对比锚点）
- 月度闭环规则：compliance/monthly-loop-rules-v1.0.md（不合格 24h 开单/48h 修复/复检/台账四步）
- 维护指南：MAINTENANCE.md（含完整门禁流程）

**本公告归档于 compliance/announcements/，送达记录见 delivery-log.md。疑问找格物·宗师（校验规则）或元启·天枢（流程裁定）。**
