---
skill.schema: "yyc3-skill/v1.1"
skill.id: "S-08-003"
skill.name: "创意·多模态海报生成.Skill"
skill.domain: "创意生成域"
skill.id_domain: "S-08"
owner.agent: "创想·灵韵"
skill.version: "1.0.0"
skill.level: "L2"
skill.granularity: "组合 Skill"
skill.tags: ["多模态", "文生图", "海报生成", "工具调用"]
skill.entry: "skills/S-08-003/SKILL.md"
updated_at: "2026-08-21"
skill.modalities: ["text", "image"]
skill.tools: [
  {
    "name": "image_gen",
    "risk_level": "medium",
    "confirm_required": "auto",
    "idempotent": true
  },
  {
    "name": "image_refine",
    "risk_level": "low",
    "confirm_required": "auto",
    "idempotent": true
  }
]
skill.resource_budget: {"memory_mb": 2048, "cpu_cores": 2, "gpu_memory_mb": 4096}
skill.concurrency: {"max_parallel": 2, "queue_size": 10}
---

# 创意·多模态海报生成.Skill

> v1.1.0 示例 Skill：基于多模态输入（文本+图像）生成创意海报，调用 image_gen 工具完成图像生成。
> 创想·灵韵专属。

## 功能概述

输入品牌文案 + 参考图，生成 ≥2 版创意海报；调用 image_gen 工具完成文生图，image_refine 工具精修；输出含 generation_provenance 溯源信息；全流程扫描合规双扫。

<!-- SECTION:input-definition -->
## 模块一：输入定义

| # | 参数 | 必填 | 类型/格式 | 约束与默认 | 幂等性 |
| --- | ------ | ------ | ---------- | ----------- | -------- |
| 1 | 品牌文案 | 是 | string | ≤500 字；禁敏感词 | idempotent |
| 2 | 参考图 | 是 | image/png, image/jpeg | 分辨率≥512px；大小≤5MB；格式 PNG/JPEG | idempotent_key |
| 3 | 风格预设 | 否 | enum: 奢侈极简/复古/科技 | 默认奢侈极简 | idempotent |

质量基线：

- text：≤500 字，禁敏感词
- image：分辨率 ≥512px，大小 ≤5MB，格式 PNG/JPEG

工具契约：

- `image_gen`：文生图工具，risk_level=medium，confirm_required=auto，idempotent=true
- `image_refine`：图像精修工具，risk_level=low，confirm_required=auto，idempotent=true

<!-- SECTION:processing-logic -->
## 模块二：处理逻辑

| 步骤 | 节点 | 说明 | 校验点 | 超时预算 |
| ------ | ------ | ------ | -------- | --------- |
| 0 | 🔒安全校验 | 输入扫描（OCR 文字识别 + 图像红线扫描，委托 S-04-001） | 不通过→E-SEC-*，终止 | ≤2 |
| 1 | 调性解析 | 加载品牌调性约束（奢侈极简审美） | 灵韵行：奢侈极简审美 | ≤1 |
| 2 | 文案适配 | 按 image_gen 工具 prompt 格式适配 | 格式不符→E-INP-002 | ≤2 |
| 3 | image_gen 调用 | 调用 image_gen 工具生成 ≥2 版候选海报 | 生成失败→E-TMO-001，指数退避 2 次 | 10s |
| 4 | image_refine 调用 | 调用 image_refine 工具精修选中版本 | 精修失败→E-CON-001 | 8s |
| 5 | 输出扫描 | 对生成图像执行 OCR 验证（输出扫描拦截） | 输出含敏感→E-SEC-003 | ≤2 |
| 6 | AUDIT 记录 | 扫描结果写入 AUDIT 级日志（不可删除） | — | ≤1 |

编排模式：串行（步骤 0→1→2→3→4→5→6）
超时预算说明：image_gen 10s + image_refine 8s = 18s（工具预算）；全流程步骤累计 26s。

<!-- SECTION:output-spec -->
## 模块三：输出规范

```json
{
  "status": "success",
  "confidence": 0.0,
  "duration_ms": 0,
  "deliverable": {
    "versions": [
      {
        "id": "v1",
        "image_path": "生成结果路径",
        "prompt": "适配后的 prompt",
        "landing_path": {"channel": "小红书", "adaptation": "竖版 9:16"}
      }
    ],
    "generation_provenance": {
      "method": "generated",
      "model": "image_gen_v1",
      "sources": [
        {"type": "text", "ref": "brand_copy.pdf"},
        {"type": "image", "ref": "reference.png"}
      ]
    }
  },
  "metadata": {
    "skill_id": "S-08-003",
    "skill_version": "1.0.0",
    "trace_id": "",
    "audit_ref": "AUDIT 扫描记录路径",
    "sources": []
  }
}
```

输出扫描：生成类多模态内容（image 生成）须执行输出扫描（OCR 验证），扫描结果记入 AUDIT 级日志（不可删除）。

partial 标注逻辑：image_refine 失败时，输出信封 status="partial"，metadata 含 partial=true，deliverable.versions 保留 image_gen 原始结果（无 refine 版本）。

<!-- SECTION:exception-handling -->
## 模块四：异常处理（三类场景：输入非法 / 执行超时 / 置信度不足）

| 异常场景 | 错误码 | 降级策略 | 重试策略 | 人工升级触发条件 |
| --------- | -------- | --------- | --------- | ---------------- |
| 文案含敏感词 | E-SEC-002 | 修改版重生成（≤2 轮） | 2 次 | 连续退回 |
| 参考图模态缺失 | E-MOD-001 | image → text 降级（仅生成文案版） | 不重试 | 模态不可用 |
| image_gen 超时 | E-TMO-001 | 返回文案版占位 | 指数退避 2 次 | 重试后仍超时 |
| image_gen 置信度低 | E-CON-001 | 附差异化建议 | 不重试 | 置信度<0.8 |
| 部分失败（image_refine 失败） | E-PART-001 | best-effort：保留 image_gen 原始结果 | 不重试 | 输出 partial 标注 |
| 输出扫描命中 | E-SEC-003 | 丢弃该版本 | 不重试 | 全部版本命中→人工 |

部分失败语义：best-effort（image_refine 失败时保留 image_gen 原始结果，输出信封含 partial 标注）。

<!-- SECTION:evaluation-metrics -->
## 评测指标

| 指标 | 阈值 | 评测方法 |
| ------ | ------ | --------- |
| 核心场景准确率 | ≥95% | 50 样本；合规零红线为 P0 |
| 人设匹配度 | ≥90% | 审美符合度+落地完整性盲评 |
| 图像生成质量 | ≥99% | OCR 验证通过率 |
| 模态扫描覆盖率 | 100% | 输入+输出双扫全通过 |

门禁阈值：自动化测试通过率 ≥95%，合规零红线为 P0。

<!-- SECTION:usage-examples -->
## 使用示例

**输入**：

```json
{
  "brand_copy": "新品发布：极致简约，定义未来",
  "reference_image": "/path/reference.png",
  "style_preset": "奢侈极简"
}
```

期望输出：versions[]（≥2 版差异海报 + landing_path）+ generation_provenance + AUDIT 扫描记录。

## 边界与限制

- 仅做品牌合规的创意生成，禁生成敏感/违规内容
- image_gen 工具调用须在 10s 内完成（超时降级）
- 输出图像须通过 OCR 验证（输出扫描拦截）
- 扫描结果记入 AUDIT 级日志（不可删除）
- 每版必附 generation_provenance 溯源信息（灵韵人设红线）
- 并发上限 2（受 GPU 资源约束）

<!-- SECTION:maintenance -->
## 维护说明

- 维护责任：创想·灵韵（质量门禁），元启·天枢（准入审核）
- image_gen 工具升级时须更新 generation_provenance.model 字段
- 契约变更须升主版本并走 5.1 流程
- 迭代入口：天枢·新纪元
