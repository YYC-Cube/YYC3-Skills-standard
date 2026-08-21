"""校验器 v3 - M 系列多模态合规校验模块单元测试

依据：v110-clauses-M-multimodal-2026-08-21.md
作者：外部工程师
版本：v1.0.0
创建：2026-08-21

测试覆盖：
1. M-1 输入模态质量基线（C-M1-03）
2. M-2 模态降级链（C-M2-01~03）
3. M-3 内容溯源（C-M3-01~03）
4. M-4 模态合规双扫（C-M4-01~04）
5. v1.0.0 兼容性：35 件 Skill 无 v1.1 字段不触发 M 系列
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from validate_m_series import (
    validate_m_series, validate_m1_quality_baseline,
    validate_m2_degradation_chain, validate_m3_provenance, validate_m4_scan,
    MODALITY_QUALITY_KEYWORDS, DEGRADATION_VALID_TARGETS,
    VALID_GENERATION_METHODS, VALID_SOURCE_TYPES, SENSITIVE_PATTERNS,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SKILLS_DIR = os.path.join(BASE_DIR, "skills")


# ===== 公共测试夹具 =====

TEXT_ONLY_FM = {"skill.modalities": ["text"]}

MULTIMODAL_FM = {"skill.modalities": ["text", "image", "audio"]}

# 合规的多模态 SKILL.md 正文样本
COMPLIANT_MULTIMODAL_BODY = """
<!-- SECTION:INPUT -->
## 模块一：输入定义

| 参数名 | 类型 | 必填 | 约束 | 来源权限 |
|--------|------|------|------|----------|
| text_input | string | 是 | UTF-8, ≤32768 tokens | public |
| image_input | image | 否 | ≥224×224px, JPEG/PNG/WebP, ≤10MB | public |
| audio_input | audio | 否 | ≥16kHz, mono, ≤60s, WAV/MP3 | public |

### 图像质量基线
最低分辨率 224×224px，支持格式 JPEG/PNG/WebP，最大文件大小 10MB。

### 音频质量基线
采样率 ≥16kHz，单声道 mono，最长时长 60s，支持格式 WAV/MP3。
<!-- SECTION:END -->

<!-- SECTION:ERROR -->
## 模块四：异常处理

| 场景 | 触发条件 | 处理方式 | 降级路径 | 输出影响 | 错误码 |
|------|----------|----------|----------|----------|--------|
| 模态缺失 | 非 text 模态输入为空/损坏 | 降级处理 | image → text / audio → text | 保真度下降 | — |
| 全模态缺失 | 所有模态不可用 | 终止 | — | 无输出 | E-MOD-001 |
<!-- SECTION:END -->

<!-- SECTION:OUTPUT -->
## 模块三：输出规范

```json
{
  "metadata": {
    "trace_id": "xxx",
    "skill_id": "S-08-003",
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

生成类多模态输出须过 S-04 扫描。输入扫描采用 OCR 提取图像文字、ASR 提取音频文字后进红线匹配。
输出扫描对生成图像 OCR 验证、生成音频 ASR 验证。

扫描结果记入 AUDIT 级日志（不可删除、不可修改）。
<!-- SECTION:END -->
"""


class TestM1QualityBaseline(unittest.TestCase):
    """1. M-1 模态质量基线校验（C-M1-03）"""

    def test_text_only_exempt(self):
        """纯文本 Skill 豁免"""
        errors = validate_m1_quality_baseline("## 模块一", TEXT_ONLY_FM)
        self.assertEqual(errors, [])

    def test_multimodal_with_quality_baseline(self):
        errors = validate_m1_quality_baseline(COMPLIANT_MULTIMODAL_BODY, MULTIMODAL_FM)
        self.assertEqual(errors, [])

    def test_missing_image_baseline(self):
        """多模态 Skill 缺图像质量基线"""
        body = """
<!-- SECTION:INPUT -->
## 模块一：输入定义

| 参数名 | 类型 | 必填 | 约束 | 来源权限 |
|--------|------|------|------|----------|
| text_input | string | 是 | UTF-8, ≤32768 tokens | public |
| image_input | image | 否 | 待声明 | public |
| audio_input | audio | 否 | ≥16kHz, mono, ≤60s, WAV/MP3 | public |
<!-- SECTION:END -->
"""
        errors = validate_m1_quality_baseline(body, MULTIMODAL_FM)
        self.assertTrue(any("image" in e and "C-M1-03" in e for e in errors))

    def test_missing_audio_baseline(self):
        body = """
<!-- SECTION:INPUT -->
## 模块一：输入定义

| 参数名 | 类型 | 必填 | 约束 | 来源权限 |
|--------|------|------|------|----------|
| text_input | string | 是 | UTF-8, ≤32768 tokens | public |
| image_input | image | 否 | ≥224×224px, JPEG/PNG/WebP, ≤10MB | public |
| audio_input | audio | 否 | 待声明 | public |
<!-- SECTION:END -->
"""
        errors = validate_m1_quality_baseline(body, MULTIMODAL_FM)
        self.assertTrue(any("audio" in e and "C-M1-03" in e for e in errors))

    def test_missing_input_section(self):
        """模块一完全缺失"""
        errors = validate_m1_quality_baseline("## 其他", MULTIMODAL_FM)
        self.assertEqual(len(errors), 2)  # image + audio 各一项


class TestM2DegradationChain(unittest.TestCase):
    """2. M-2 模态降级链校验（C-M2-01~03）"""

    def test_text_only_exempt(self):
        errors = validate_m2_degradation_chain("## 异常处理", TEXT_ONLY_FM)
        self.assertEqual(errors, [])

    def test_compliant_chain(self):
        errors = validate_m2_degradation_chain(COMPLIANT_MULTIMODAL_BODY, MULTIMODAL_FM)
        # 降级路径 image → text / audio → text 均合法
        for err in errors:
            if "C-M2-02" in err:
                self.fail(f"不应触发 C-M2-02: {err}")

    def test_missing_modality_missing_row(self):
        """C-M2-01：异常表缺「模态缺失」场景行"""
        body = """
<!-- SECTION:ERROR -->
## 模块四：异常处理

| 场景 | 触发条件 | 处理方式 | 降级路径 | 输出影响 | 错误码 |
|------|----------|----------|----------|----------|--------|
| 其他场景 | 其他条件 | 其他处理 | — | — | — |
<!-- SECTION:END -->
"""
        errors = validate_m2_degradation_chain(body, MULTIMODAL_FM)
        self.assertTrue(any("C-M2-01" in e for e in errors))

    def test_invalid_degradation_target(self):
        """C-M2-02：降级路径目标模态未声明"""
        body = COMPLIANT_MULTIMODAL_BODY.replace("image → text", "image → video")
        # video 不在 MULTIMODAL_FM.modalities 中
        errors = validate_m2_degradation_chain(body, MULTIMODAL_FM)
        self.assertTrue(any("C-M2-02" in e and "video" in e for e in errors))

    def test_missing_error_section(self):
        """模块四完全缺失"""
        errors = validate_m2_degradation_chain("## 其他", MULTIMODAL_FM)
        self.assertTrue(any("C-M2-01" in e for e in errors))


class TestM3Provenance(unittest.TestCase):
    """3. M-3 内容溯源校验（C-M3-01~03）"""

    def test_text_only_exempt(self):
        errors = validate_m3_provenance("## 输出规范", TEXT_ONLY_FM)
        self.assertEqual(errors, [])

    def test_compliant_provenance(self):
        errors = validate_m3_provenance(COMPLIANT_MULTIMODAL_BODY, MULTIMODAL_FM)
        # method=synthesized 合法，ref=asset-001 已脱敏
        for err in errors:
            if "C-M3-02" in err or "C-M3-03" in err:
                self.fail(f"不应触发: {err}")

    def test_missing_provenance_field(self):
        """C-M3-01：含生成类多模态但缺 generation_provenance"""
        body = COMPLIANT_MULTIMODAL_BODY.replace("generation_provenance", "deprecated_field")
        errors = validate_m3_provenance(body, MULTIMODAL_FM)
        self.assertTrue(any("C-M3-01" in e for e in errors))

    def test_invalid_method_enum(self):
        """C-M3-02：method 非枚举值"""
        body = COMPLIANT_MULTIMODAL_BODY.replace('"synthesized"', '"copied"')
        errors = validate_m3_provenance(body, MULTIMODAL_FM)
        self.assertTrue(any("C-M3-02" in e for e in errors))

    def test_sensitive_ref_p0(self):
        """C-M3-03 P0：ref 含绝对路径"""
        body = COMPLIANT_MULTIMODAL_BODY.replace(
            '"ref": "asset-001"',
            '"ref": "/Users/admin/secrets/asset-001.png"'
        )
        errors = validate_m3_provenance(body, MULTIMODAL_FM)
        self.assertTrue(any("C-M3-03" in e and "P0" in e for e in errors))

    def test_sensitive_api_key_in_ref_p0(self):
        """C-M3-03 P0：ref 含 API Key"""
        body = COMPLIANT_MULTIMODAL_BODY.replace(
            '"ref": "asset-001"',
            '"ref": "sk-1234567890abcdefghijklmnop"'
        )
        errors = validate_m3_provenance(body, MULTIMODAL_FM)
        self.assertTrue(any("C-M3-03" in e and "P0" in e for e in errors))


class TestM4Scan(unittest.TestCase):
    """4. M-4 模态合规双扫（C-M4-01~04，全 P0）"""

    def test_text_only_exempt(self):
        errors = validate_m4_scan("## 扫描", TEXT_ONLY_FM)
        self.assertEqual(errors, [])

    def test_compliant_scan(self):
        errors = validate_m4_scan(COMPLIANT_MULTIMODAL_BODY, MULTIMODAL_FM)
        self.assertEqual(errors, [])

    def test_missing_scan_declaration_p0(self):
        """C-M4-01 P0：缺模态扫描声明"""
        body = COMPLIANT_MULTIMODAL_BODY.replace("S-04", "").replace("扫描", "").replace("OCR", "").replace("ASR", "").replace("红线", "")
        errors = validate_m4_scan(body, MULTIMODAL_FM)
        self.assertTrue(any("C-M4-01" in e and "P0" in e for e in errors))

    def test_missing_image_scan_method_p0(self):
        """C-M4-02 P0：image 模态未声明扫描方法（OCR）"""
        body = COMPLIANT_MULTIMODAL_BODY.replace("OCR", "")
        errors = validate_m4_scan(body, MULTIMODAL_FM)
        self.assertTrue(any("C-M4-02" in e and "image" in e and "P0" in e for e in errors))

    def test_missing_audio_scan_method_p0(self):
        """C-M4-02 P0：audio 模态未声明扫描方法（ASR）"""
        body = COMPLIANT_MULTIMODAL_BODY.replace("ASR", "")
        errors = validate_m4_scan(body, MULTIMODAL_FM)
        self.assertTrue(any("C-M4-02" in e and "audio" in e and "P0" in e for e in errors))

    def test_missing_output_scan_p0(self):
        """C-M4-03 P0：生成类多模态输出未声明输出扫描"""
        body = COMPLIANT_MULTIMODAL_BODY.replace("输出扫描", "")
        body = body.replace("输出拦截", "")
        body = body.replace("OCR 验证", "")
        body = body.replace("ASR 验证", "")
        errors = validate_m4_scan(body, MULTIMODAL_FM)
        self.assertTrue(any("C-M4-03" in e and "P0" in e for e in errors))

    def test_missing_audit_log_p0(self):
        """C-M4-04 P0：缺 AUDIT 级日志声明"""
        body = COMPLIANT_MULTIMODAL_BODY.replace("AUDIT", "")
        body = body.replace("审计日志", "")
        body = body.replace("audit log", "")
        body = body.replace("不可删除", "")
        errors = validate_m4_scan(body, MULTIMODAL_FM)
        self.assertTrue(any("C-M4-04" in e and "P0" in e for e in errors))


class TestMSeriesIntegration(unittest.TestCase):
    """5. M 系列集成测试"""

    def test_compliant_multimodal_passes_all(self):
        """合规多模态 SKILL.md 通过全部 M 系列"""
        errors = validate_m_series(COMPLIANT_MULTIMODAL_BODY, MULTIMODAL_FM)
        self.assertEqual(errors, [], f"合规样本应无错误，实际: {errors}")

    def test_text_only_passes_all(self):
        """纯文本 Skill 通过全部 M 系列（豁免）"""
        errors = validate_m_series("## 简单 Skill", TEXT_ONLY_FM)
        self.assertEqual(errors, [])

    def test_empty_frontmatter(self):
        """空 frontmatter 走默认 [text]，豁免"""
        errors = validate_m_series("## 简单 Skill", None)
        self.assertEqual(errors, [])


class TestV1Compat(unittest.TestCase):
    """6. v1.0.0 兼容性：35 件 Skill 不触发 M 系列"""

    @classmethod
    def setUpClass(cls):
        cls.skills = []
        if os.path.isdir(SKILLS_DIR):
            for d in sorted(os.listdir(SKILLS_DIR)):
                path = os.path.join(SKILLS_DIR, d, "SKILL.md")
                if os.path.isfile(path):
                    with open(path, "r", encoding="utf-8") as f:
                        text = f.read()
                        # 仅加载 v1.0.0 Skill（过滤 v1.1.0）
                        if "yyc3-skill/v1.1" not in text[:500]:
                            cls.skills.append((d, text))

    def test_all_v1_skills_loaded(self):
        self.assertEqual(len(self.skills), 35)

    def test_v1_skills_no_m_series_errors(self):
        """v1.0.0 Skill 无 modalities 字段，默认 [text]，不触发 M 系列"""
        for skill_id, text in self.skills:
            errors = validate_m_series(text, {})
            # v1.0.0 Skill 元数据无 modalities 字段，默认 [text]
            # M 系列应全部豁免
            self.assertEqual(errors, [], f"{skill_id} 不应触发 M 系列: {errors}")


class TestConstants(unittest.TestCase):
    """7. 常量集合完整性"""

    def test_modality_keywords_cover_three_types(self):
        for m in ["image", "audio", "video"]:
            self.assertIn(m, MODALITY_QUALITY_KEYWORDS)

    def test_degradation_targets_include_text(self):
        self.assertIn("text", DEGRADATION_VALID_TARGETS)

    def test_generation_methods(self):
        for m in ["generated", "synthesized", "edited"]:
            self.assertIn(m, VALID_GENERATION_METHODS)

    def test_source_types(self):
        for t in ["image", "audio", "video", "text", "dataset"]:
            self.assertIn(t, VALID_SOURCE_TYPES)

    def test_sensitive_patterns_cover_paths_and_keys(self):
        self.assertGreaterEqual(len(SENSITIVE_PATTERNS), 5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
