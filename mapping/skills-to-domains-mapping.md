# 87 个 managed 技能 → YYC³ 九域映射总表

> 拟定日期：2026-08-20 | 对照《YYC³ Skills 标准设计规范》v1.0.0 九大职能域
> 判定规则：按技能核心职责匹配域能力方向；辅助性/元技能按主要服务对象归类

## S-00 通用基础域（22 个）

| 现有技能 | 衔接判断 |
|---------|---------|
| pdf / pdf-text-extractor / pdf-creator / autoclaw-pdf-ocr | 文档解析与格式转换（L1） |
| wps | 文档创建编辑转换（L1） |
| autoglm-file-upload | 文件上传原子能力（L1） |
| memory | 跨会话记忆存取（L1） |
| feishu-doc / feishu-chat-history | 飞书内容读取（L1，向 S-06 提供数据源） |
| alipay-authenticate-wallet / alipay-payment-skill | 支付原子操作（L1，官方技能原样封装） |
| autoglm-open-link | 网页正文读取原子能力（L1） |
| autoglm-browser-agent-mac | 浏览器操作原子能力（L1） |
| delivery-artifact | 单文件 HTML 交付物生成（L1） |
| infinite-canvas-output | 画布输出原子能力（L1） |
| user-skill-1786344809440 / user-skill-1786345433616 | godot 插件 Skill 清单查看（L1 实验件） |
| find-skills / skill-router | 技能发现与路由（L1，服务技能资产库本身） |
| skill-creator / write-skill | 技能创建指导（L1，元技能） |
| skill-vetter | 技能安全审查（L1 承载，本质归 S-04 职责，实现归 S-00） |

## S-01 决策统筹域（2 个）

| 现有技能 | 衔接判断 |
|---------|---------|
| antigravity-workflows | SaaS MVP 多技能编排（对应卡片 S-01-002 跨 Agent 任务编排） |
| osterwalder-canvas-architect | 商业模式画布多块协同评估（对应 S-01-001 多方案决策评估） |

## S-02 意图路由域（1 个）

| 现有技能 | 衔接判断 |
|---------|---------|
| skill-router | 用户 unsure 时访谈推荐技能（对应卡片 S-02-003 Agent 智能路由的实现雏形） |

## S-03 质量管控域（2 个）

| 现有技能 | 衔接判断 |
|---------|------|
| indexing-issue-auditor | 站点架构与技术 SEO 审计→「问题→位置→修复建议」三元组输出（对应 S-03-001 评测范式） |
| hermes-evolution | 偏好沉淀与提案审查，本质是规则质量门禁（对应 S-03-002 回归验收思路） |

## S-04 安全合规域（2 个）

| 现有技能 | 衔接判断 |
|---------|---------|
| skill-vetter | 技能安装前安全审查（红线清单式扫描，天然 S-04） |
| odoo-security-rules | Odoo 访问控制与权限规则（领域内安全，L2） |

## S-05 推荐匹配域（1 个）

| 现有技能 | 衔接判断 |
|---------|---------|
| find-skills | 按需发现安装技能（画像→匹配→推荐的技能库应用，对应 S-05-002 工具选型推荐的特例） |

## S-06 经营分析域（12 个）

| 现有技能 | 衔接判断 |
|---------|---------|
| a-stock-analysis / autoglm-stock-analysis | A股/证券行情分析（结论先行+来源标注） |
| financial-suite / gildata-finance-data | 金融资本市场统一入口/数据源 |
| kotler-macro-analyzer | PESTEL/SWOT 宏观分析 |
| odoo-accounting-setup / odoo-inventory-optimizer / odoo-project-timesheet / odoo-purchase-workflow / odoo-sales-crm-expert | Odoo 经营模块（财务/库存/工时/采购/销售） |
| linkedin-profile-optimizer | LinkedIn 个人品牌分析（经营分析的个人版） |
| diary | 多项目开发日志（经营复盘的数据底座） |

## S-07 预测预警域（1 个）

| 现有技能 | 补充判断：a-stock-analysis 内含趋势预测成分；独立预测技能暂缺，域内待建 |

| 现有技能 | 衔接判断 |
|---------|---------|
| (a-stock-analysis 的预测部分) | 行情趋势预测成分归 S-07；建议后续拆分独立预测技能 |

## S-08 创意生成域（23 个）

| 现有技能 | 衔接判断 |
|---------|---------|
| autoclaw-design-capability / autoclaw-design-capability_noqa / ui-ux-pro-max / frontend-page-design / stitch-ui-design / radix-ui-design-system / aesthetic-preset-library | UI/UX 设计（L2，奢侈极简审美约束直接适用） |
| frontend-slides / python-pptx-generator | 演示文稿生成 |
| website-builder | 建站生成 |
| autoglm-generate-image-seedream / autoglm-image-edit / autoglm-remove-bg / autoglm-search-image / autoglm-image-recognition | 图像生成/编辑/识别（视觉创意工具链） |
| social-post-writer-seo | 社媒内容创作 |
| write-skill 的创作面 / deep-research 的成文面 | 研究成文（弱映射，主归属见各自域） |

## 领域专精簇（未入九域，标注为「S-00 承载的开发工具库」）

| 现有技能 | 衔接判断 |
|---------|---------|
| angular ×4 / dotnet-backend / grpc-golang / temporal-golang-pro / unreal-engine-cpp-pro / mise-configurator / domain-driven-design ×4 (ddd-*) / odoo 开发侧 ×8 (module-developer / orm-expert / qweb / xml-views / rpc-api / docker-deployment / migration-helper / upgrade-advisor / automated-tests / performance-tuner / backup-strategy) | 开发工具技能：按规范 2.3 层级判定属 L1/L2 工具，建议在九域之外设「开发工具库」扩展域 S-D（draft），待 v1.1 规范修订时正式化 |

## 计费与平台元技能（4 个）

| 现有技能 | 衔接判断 |
|---------|---------|
| autoclaw-billing / autoclaw-im-cron / hermes-evolution / feishu-cron-reminder | 平台运行时技能，保持原样，不入九域资产库（平台层，非家族资产） |
