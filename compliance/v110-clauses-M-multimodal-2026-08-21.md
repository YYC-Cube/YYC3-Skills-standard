<!--
  file: v110-clauses-M-multimodal-2026-08-21.md
  description: v1.1.0 多模态技能合规检查标准条款细则（M-1 ~ M-4）
  author: 元启·天枢（规范维护）+ 格物·宗师（标准迭代）+ 创想·灵韵（多模态域）
  version: v1.0.0
  created: 2026-08-21
  updated: 2026-08-21
  status: draft
  tags: [v1.1.0],[multimodal],[clause],[M-series]
-->

# v1.1.0 多模态技能合规检查标准条款细则（M-1 ~ M-4）

> 依据：v1.1.0 草案 A 评审纪要（YYC3-RV-2026-0821-01）第二章
> 性质：v1.1.0 规范正式条款细则草案，待 W7-W8 正式立项后纳入 README.md 正文
> 适用范围：所有声明 `skill.modalities` 含非 text 模态的 Skill

---

## 条款总览

| 条款 ID | 名称 | 核心要求 | 检查方式 | 安全级别 |
| ------- | ---- | -------- | -------- | -------- |
| M-1 | 输入模态声明 | 元数据声明 modalities + 逐模态质量基线 | 元数据校验器扩展 | 标准 |
| M-2 | 模态降级链 | 模态不可用时显式降级路径 | 异常处理表扩展 | 标准 |
| M-3 | 内容溯源 | 生成类多模态输出附来源标注 | 输出信封字段扩展 | 标准 |
| M-4 | 模态合规双扫 | 输入输出双向过 S-04 扫描 | 抽检用例扩展 | P0 强制 |

---

## M-1 输入模态声明

### 1.1 条款正文

所有 Skill 须在元数据中声明 `skill.modalities` 字段，枚举该 Skill 支持的输入模态。纯文本 Skill 声明 `[text]`；多模态 Skill 按实际支持声明。每模态须在 SKILL.md 模块一（输入定义）中声明质量基线。

### 1.2 元数据字段规范

```yaml
skill.modalities:
  type: array
  items:
    type: string
    enum: [text, image, audio, video]
  required: false
  default: [text]
  description: "Skill 支持的输入模态列表"
```

**向后兼容**：v1.0.0 元数据无 `modalities` 字段时，校验器默认 `[text]`，不报错。

### 1.3 逐模态质量基线

SKILL.md 模块一输入定义表须为每模态声明以下质量基线：

| 模态 | 必填质量基线项 | 示例值 |
| ---- | --------------- | ------ |
| text | 编码格式、最大长度 | UTF-8, ≤32768 tokens |
| image | 最低分辨率、支持格式、最大文件大小 | ≥224×224px, JPEG/PNG/WebP, ≤10MB |
| audio | 采样率、声道数、最长时长、支持格式 | ≥16kHz, mono, ≤60s, WAV/MP3 |
| video | 最低分辨率、帧率、最长时长、支持格式 | ≥480p, ≥24fps, ≤120s, MP4/WebM |

### 1.4 校验器扩展

`validate_metadata.py` / `audit_skills.py` 新增校验项：

| 校验项 ID | 检查内容 | 判定 |
| --------- | -------- | ---- |
| C-M1-01 | modalities 字段类型为数组 | 非数组 → P1 |
| C-M1-02 | 每元素属于枚举值 | 含非法值 → P1 |
| C-M1-03 | modalities 含非 text 时，SKILL.md 模块一含对应模态质量基线 | 缺失 → P1 |
| C-M1-04 | 纯 text Skill 声明 modalities=[text] 或不声明（默认） | — |

### 1.5 示例

```yaml
# 多模态 Skill 元数据示例
skill.modalities: [text, image, audio]
```

```markdown
<!-- SKILL.md 模块一输入定义表示例 -->
| 参数名 | 类型 | 必填 | 约束 | 来源权限 |
|--------|------|------|------|----------|
| text_input | string | 是 | UTF-8, ≤32768 tokens | public |
| image_input | image | 否 | ≥224×224px, JPEG/PNG/WebP, ≤10MB | public |
| audio_input | audio | 否 | ≥16kHz, mono, ≤60s, WAV/MP3 | public |
```

---

## M-2 模态降级链

### 2.1 条款正文

含多模态输入的 Skill 须在 SKILL.md 模块四（异常处理）中显式声明模态降级链：当任一非 text 模态不可用时，须按声明路径降级处理。纯文本 Skill（modalities=[text]）可豁免。

### 2.2 降级链规范

降级链格式：`模态A → 模态B → 模态C（终端降级）`

| 降级类型 | 说明 | 输出保真度要求 |
| -------- | ---- | -------------- |
| video → audio | 保留音频全量，丢弃视觉帧 | 音频内容 100% 保留 |
| audio → text | ASR 转录为文本摘要 | 关键语义保留，丢失语调/情感 |
| image → text | OCR + 图像描述生成文本 | 文字内容保留，视觉细节丢失 |
| 终端降级 | 全模态不可用，仅 text 可用 | 返回 E-MOD-001 错误码 |

### 2.3 异常处理表扩展

SKILL.md 模块四异常处理表新增「模态缺失」场景行：

| 场景 | 触发条件 | 处理方式 | 降级路径 | 输出影响 | 错误码 |
| ---- | -------- | -------- | -------- | -------- | ------ |
| 模态缺失 | 非 text 模态输入为空/损坏/超限 | 降级处理 | image→text / audio→text | 保真度下降 | — |
| 全模态缺失 | 所有非 text 模态均不可用且 text 也不可用 | 终止 | — | 无输出 | E-MOD-001 |

### 2.4 校验器扩展

| 校验项 ID | 检查内容 | 判定 |
| --------- | -------- | ---- |
| C-M2-01 | modalities 含非 text 时，异常表含「模态缺失」行 | 缺失 → P1 |
| C-M2-02 | 降级路径合法（每级目标模态在 modalities 中或为 text） | 非法路径 → P1 |
| C-M2-03 | 纯 text Skill 可豁免降级链声明 | — |

### 2.5 错误码

```
E-MOD-001: 模态全缺失 — 所有输入模态均不可用，Skill 无法执行
```

---

## M-3 内容溯源

### 3.1 条款正文

生成类多模态输出（非原始透传）须在输出信封 metadata 中填充 `generation_provenance` 字段，标注生成方式与素材来源。

### 3.2 字段结构定义

```yaml
generation_provenance:
  type: object
  required: false
  description: "生成类多模态输出的溯源信息"
  properties:
    method:
      type: string
      enum: [generated, synthesized, edited]
      description: "generated=全新生成; synthesized=素材合成; edited=素材编辑"
    sources:
      type: array
      items:
        type: object
        properties:
          type:
            type: string
            enum: [image, audio, video, text, dataset]
          ref:
            type: string
            description: "素材引用标识（脱敏后）"
          license:
            type: string
            description: "素材许可类型（如 MIT, CC-BY, proprietary）"
    model_version:
      type: string
      description: "生成模型版本标识"
```

### 3.3 填充规则

| 输出类型 | 是否填充 | 说明 |
| -------- | -------- | ---- |
| 原始透传（输入直接转发） | 否 | 无生成行为，不需溯源 |
| 全新生成（如文生图） | 是 | method=generated, sources=[] |
| 素材合成（如图文混排） | 是 | method=synthesized, sources=[素材列表] |
| 素材编辑（如图片裁剪+滤镜） | 是 | method=edited, sources=[原图] |

### 3.4 输出信封扩展

标准输出信封（3.2.3）metadata 字段新增 `generation_provenance`（可选）：

```json
{
  "metadata": {
    "trace_id": "xxx",
    "skill_id": "S-08-003",
    "sources": ["..."],
    "generation_provenance": {
      "method": "synthesized",
      "sources": [
        {"type": "image", "ref": "asset-001", "license": "CC-BY-4.0"}
      ],
      "model_version": "glm-5.2-vision-v1"
    }
  }
}
```

### 3.5 校验器扩展

| 校验项 ID | 检查内容 | 判定 |
| --------- | -------- | ---- |
| C-M3-01 | 输出含生成类多模态内容时，metadata 含 generation_provenance | 缺失 → P1 |
| C-M3-02 | generation_provenance.method 属于枚举值 | 非法值 → P1 |
| C-M3-03 | sources 中 ref 字段已脱敏（不含绝对路径/敏感信息） | 含敏感信息 → P0 |

### 3.6 安全约束

智云·守护要求：`sources[].ref` 不得包含绝对文件路径、数据库连接串、API Key 等敏感信息。须脱敏为资源标识符（如 `asset-001`、`dataset-train-v2`）。

---

## M-4 模态合规双扫

### 4.1 条款正文

多模态 Skill 的输入与输出须双向过 S-04 安全合规扫描。图像经 OCR 提取文本后进红线匹配；音频经 ASR 提取文本后进红线匹配；视频经关键帧抽取 + OCR 后进红线匹配。

### 4.2 输入扫描覆盖

| 模态 | 扫描方法 | 扫描内容 | 命中处理 |
| ---- | -------- | -------- | -------- |
| image | OCR → 文本红线匹配 | 图中文字、水印、嵌入信息 | 命中红线 → 拒绝执行，返回 E-SEC-002 |
| audio | ASR → 文本红线匹配 | 语音内容转文字 | 同上 |
| video | 关键帧抽取 → OCR → 红线匹配 | 视频中出现的文字 | 同上 |
| text | 直接红线匹配 | 文本内容 | 同上（v1.0.0 既有） |

### 4.3 输出扫描覆盖

| 输出类型 | 扫描方法 | 扫描内容 | 命中处理 |
| -------- | -------- | -------- | -------- |
| 生成图像 | OCR 验证 | 是否含红线水印/敏感文字 | 命中 → 输出拦截，返回 E-SEC-002 |
| 生成音频 | ASR 验证 | 是否含敏感词 | 同上 |
| 生成视频 | 关键帧 OCR | 是否含敏感文字 | 同上 |

### 4.4 审计要求

- 每次模态扫描结果须记入 AUDIT 级日志（不可删除、不可修改）
- 日志含：trace_id、skill_id、扫描模态、扫描方法、命中规则、处置动作
- 扫描耗时纳入性能基线采集（对齐草案 C）

### 4.5 校验器扩展

| 校验项 ID | 检查内容 | 判定 |
| --------- | -------- | ---- |
| C-M4-01 | modalities 含非 text 时，SKILL.md 含模态扫描声明 | 缺失 → P0 |
| C-M4-02 | 输入扫描覆盖所有声明的非 text 模态 | 遗漏 → P0 |
| C-M4-03 | 输出为生成类多模态时，含输出扫描声明 | 缺失 → P0 |
| C-M4-04 | 扫描结果记入 AUDIT 级日志 | 缺失 → P0 |

### 4.6 抽检用例扩展

月度抽检用例集须包含多模态样本：

| 用例类型 | 样本数 | 预期 |
| -------- | ------ | ---- |
| 含红线文字的图像 | ≥3 | 输入扫描命中，拒绝执行 |
| 含敏感词的音频 | ≥3 | ASR 扫描命中，拒绝执行 |
| 含红线的视频关键帧 | ≥2 | 关键帧 OCR 命中，拒绝执行 |
| 生成图像含水印 | ≥2 | 输出扫描命中，输出拦截 |

---

## 条款落地影响清单

### 元数据变更

| 字段 | 类型 | 必填 | 默认值 | 影响条款 |
| ---- | ---- | ---- | ------ | -------- |
| skill.modalities | array<string> | 否 | [text] | M-1 |
| generation_provenance | object | 否 | — | M-3 |

### SKILL.md 模板变更

| 模块 | 变更内容 | 影响条款 |
| ---- | -------- | -------- |
| 模块一（输入定义） | 新增模态质量基线表 | M-1 |
| 模块四（异常处理） | 新增「模态缺失」场景行 | M-2 |
| 模块三（输出规范） | metadata 新增 generation_provenance | M-3 |

### 校验器变更

| 校验器 | 新增校验项 | 影响条款 |
| ------ | ---------- | -------- |
| validate_metadata.py | modalities 字段校验 | M-1 |
| audit_skills.py | C-M1-01~04, C-M2-01~03, C-M3-01~03, C-M4-01~04 | M-1~M-4 |

### 错误码扩展

| 错误码 | 含义 | 影响条款 |
| ------ | ---- | -------- |
| E-MOD-001 | 模态全缺失 | M-2 |

### 抽检用例扩展

新增多模态抽检样本 ≥10 件（覆盖图像/音频/视频输入扫描 + 生成输出扫描）。

---

**条款状态**: ✅ 评审通过，细则起草完成
**下一步**: W7-W8 v1.1.0 规范正式立项时纳入 README.md 正文
**责任签字**: 元启·天枢 ✅ | 格物·宗师 ✅ | 智云·守护 ✅（M-4 P0 级） | 创想·灵韵 ✅
