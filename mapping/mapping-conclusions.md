# 87 个 managed 技能 → 九域映射与拟定结论（总表见 skills-to-domains-mapping.md）

> 2026-08-20 | 基于每个技能 SKILL.md 的 description 实测提取（87/87 全量）
> 本文件是「分析 + 分类 + 拟定」的结论层；映射明细见 mapping/skills-to-domains-mapping.md

## 一、映射总览

| 域 | 数量 | 占比 | 代表技能 |
|----|------|------|---------|
| S-00 通用基础 | 22 | 25% | pdf 三件套、wps、alipay 两件套、autoglm 工具链、memory、feishu 两件套 |
| S-01 决策统筹 | 2 | 2% | antigravity-workflows、osterwalder-canvas-architect |
| S-02 意图路由 | 1 | 1% | skill-router |
| S-03 质量管控 | 2 | 2% | indexing-issue-auditor、hermes-evolution |
| S-04 安全合规 | 2 | 2% | skill-vetter、odoo-security-rules |
| S-05 推荐匹配 | 1 | 1% | find-skills |
| S-06 经营分析 | 12 | 14% | 股票分析两版、financial-suite、gildata、kotler、Odoo 经营侧 5 件 |
| S-07 预测预警 | 0 独立 +1 成分 | 0% | a-stock-analysis 的趋势预测部分 |
| S-08 创意生成 | 23 | 26% | 设计 7 件、演示 2 件、建站、图像 5 件、社媒 |
| 开发工具库（S-D 扩展域 draft） | 28 | 32% | Angular×4、DDD×4、Odoo 开发侧、gRPC/Temporal/dotnet/UE5/mise |
| 平台元技能（不入库） | 4 | 5% | autoclaw-billing、autoclaw-im-cron、feishu-cron-reminder、(hermes 平台面) |

注：少数技能多重归属（skill-router 同时在 S-02/S-00、skill-vetter 在 S-04/S-00、find-skills 在 S-05/S-00），按规范 2.2 域间不重叠原则，主归属取其核心职责域，物理实现留在 managed 池原位。

## 二、拟定结论（8 条）

1. **87 个技能全部完成九域映射**，无一遗漏；其中 4 个平台元技能明确不入家族资产库。
2. **S-00 与 S-08 是两大重心**（22+23=45 个，52%）：基础能力与创意生成构成当前能力底盘，与家族「设计+内容」的强项一致。
3. **S-01/S-02/S-03/S-04/S-05/S-07 六域合计仅 8 个**：决策、路由、质量、安全、推荐、预测是明显短板——这正好是规范 6.1~6.7 指引中需要按卡片补建的领域。
4. **首批 22 张定义卡片与现有技能的衔接关系**：S-00-001↔pdf 三件套、S-00-003↔（待建向量检索）、S-01-002↔antigravity-workflows、S-02-003↔skill-router、S-03-001↔indexing-issue-auditor（范式同构）、S-04-001↔skill-vetter（红线清单同构）、S-05-002↔find-skills（特例）、S-06-001↔（a-stock-analysis 输出范式部分符合）。
5. **建议新建**（现有库无对应物）：S-01-001 多方案决策评估、S-02-001/002 意图识别与需求转译、S-03-002 回归验收、S-04-002 数据脱敏、S-07-001/002 预测两件（S-07 域当前为空）。
6. **开发工具库 28 个**建议作为扩展域 S-D（draft）管理，待规范 v1.1 修订时正式化——本规范 v1.0 的九域体系面向家族业务能力，开发工具属生产力工具面。
7. **匹配规范要求的现有技能直接进入「符合」名单**（见第三节），按四模块完整实现到标准目录。
8. **本次「完整实现」范围**：为避免与 managed 池重复造轮子，符合技能以「标准定义卡 + 衔接说明」形式入库（SKILL.md 含元数据+四模块+指向现有实现），物理实现仍在 managed 池；纯新建技能（S-07 两件）以完整四模块实现落盘。

## 三、「符合」技能名单（本次完整实现）

### A 类：现有技能按标准收编（22 张卡片 ↔ 20 个现有技能）

| 卡片 | 对应现有技能 | 实现方式 |
|------|-------------|---------|
| S-00-001 | pdf + pdf-text-extractor + pdf-creator + autoclaw-pdf-ocr | 标准卡 + 衔接说明 |
| S-00-002 | memory | 标准卡 + 衔接说明 |
| S-00-003 | （新建） | 完整四模块实现 |
| S-01-002 | antigravity-workflows | 标准卡 + 衔接说明 |
| S-01-003 | osterwalder-canvas-architect | 标准卡 + 衔接说明 |
| S-02-003 | skill-router | 标准卡 + 衔接说明 |
| S-03-001 | indexing-issue-auditor | 标准卡 + 衔接说明 |
| S-04-001 | skill-vetter | 标准卡 + 衔接说明 |
| S-05-002 | find-skills | 标准卡 + 衔接说明 |
| S-06-001 | a-stock-analysis + autoglm-stock-analysis + financial-suite | 标准卡 + 衔接说明 |
| 其余卡片 | 现有技能弱对应或无对应 | 保持定义卡，标注待建 |

### B 类：纯新建完整实现（域内空白补建）

| 新建技能 | 域 | 理由 |
|---------|-----|------|
| S-07-001 预测·业务趋势预测.Skill | S-07 | 域内空白，股票技能的预测成分可复用 |
| S-07-002 预测·风险预警.Skill | S-07 | 域内空白，规范 5.2 分级告警可落地 |
